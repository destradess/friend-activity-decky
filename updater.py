"""Updater Friend Activity yang hanya percaya release GitHub repo resmi.

Modul ini tidak mengganti folder plugin sendiri. Ia memeriksa release,
mengunduh dan memverifikasi zip, membuat backup, lalu frontend menyerahkan
zip lokal ke installer bawaan Decky Loader sesudah pengguna menekan tombol
update dan mengonfirmasi dialog Decky.
"""

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
import stat
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import quote, urlparse

REPO = "destradess/friend-activity-decky"
API_ROOT = f"https://api.github.com/repos/{REPO}"
LATEST_RELEASE_URL = f"{API_ROOT}/releases/latest"
PLUGIN_NAME = "Friend Activity"
PACKAGE_NAME = "friend-activity-decky"
MAX_ASSET_BYTES = 20 * 1024 * 1024
MAX_EXTRACTED_BYTES = 50 * 1024 * 1024
MAX_ZIP_ENTRIES = 512
CACHE_TTL_SECONDS = 6 * 60 * 60
PREPARE_FRESH_SECONDS = 15 * 60
RATE_LIMIT_COOLDOWN_SECONDS = 15 * 60
BACKUP_RETENTION_SECONDS = 7 * 24 * 60 * 60
VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
DIGEST_RE = re.compile(r"^sha256:([0-9a-f]{64})$")
DOWNLOAD_HOSTS = {
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
}


class UpdateError(RuntimeError):
    """Kegagalan updater yang aman ditampilkan sebagai status gagal."""


def parse_version(value):
    match = VERSION_RE.fullmatch(str(value or "").strip())
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def version_text(value):
    parsed = parse_version(value)
    if parsed is None:
        raise UpdateError("versi tidak valid")
    return ".".join(str(part) for part in parsed)


def compare_versions(left, right):
    a = parse_version(left)
    b = parse_version(right)
    if a is None or b is None:
        raise UpdateError("versi tidak valid")
    return (a > b) - (a < b)


def sanitize_release_notes(body):
    """Ubah catatan release Markdown menjadi teks biasa ringkas dan aman."""
    if not isinstance(body, str):
        return []
    text = body[:20000].replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    lines = []
    seen = set()
    total = 0
    generic = {
        "what's changed",
        "whats changed",
        "what’s changed",
        "release notes",
        "changelog",
        "changes",
        "isi perubahan",
        "catatan rilis",
    }
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        is_bullet = bool(re.match(r"^[-*+]\s+", line))
        line = re.sub(r"^#{1,6}\s+", "", line)
        line = re.sub(r"^[-*+]\s+", "", line)
        line = re.sub(r"^\d+[.)]\s+", "", line)
        line = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"<[^>]+>", " ", line)
        line = html.unescape(line)
        line = line.replace("`", "")
        line = re.sub(r"(\*\*|__)(.*?)\1", r"\2", line)
        line = re.sub(r"(\*|_)(.*?)\1", r"\2", line)
        line = re.sub(r"https?://\S+", "", line)
        line = re.sub(r"\s+", " ", line).strip(" -|")
        if not line:
            continue
        lowered = line.lower().rstrip(":")
        if lowered in generic or lowered.startswith("full changelog"):
            continue
        if len(line) > 180:
            line = line[:177].rstrip() + "..."
        rendered = f"• {line}" if is_bullet else line
        key = rendered.lower()
        if key in seen:
            continue
        if total + len(rendered) > 900:
            break
        seen.add(key)
        lines.append(rendered)
        total += len(rendered)
        if len(lines) >= 6:
            break
    return lines


def sanitize_release_name(name):
    if not isinstance(name, str):
        return ""
    text = re.sub(r"<[^>]+>", " ", name)
    text = html.unescape(text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:120]


def asset_name(version):
    return f"Friend-Activity-v{version_text(version)}.zip"


def expected_download_url(version):
    version = version_text(version)
    return (
        f"https://github.com/{REPO}/releases/download/v{version}/"
        f"{asset_name(version)}"
    )


def select_release_asset(release):
    if not isinstance(release, dict):
        raise UpdateError("metadata release tidak valid")
    if release.get("draft") or release.get("prerelease"):
        raise UpdateError("release bukan versi stabil")
    tag = str(release.get("tag_name") or "")
    parsed = parse_version(tag)
    if parsed is None or not tag.startswith("v"):
        raise UpdateError("tag release tidak valid")
    version = version_text(tag)
    wanted = asset_name(version)
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise UpdateError("asset release tidak valid")
    matches = [
        asset
        for asset in assets
        if isinstance(asset, dict) and asset.get("name") == wanted
    ]
    if len(matches) != 1:
        raise UpdateError("asset update tidak ditemukan atau dobel")
    asset = matches[0]
    size = asset.get("size")
    if not isinstance(size, int) or size <= 0 or size > MAX_ASSET_BYTES:
        raise UpdateError("ukuran asset update tidak valid")
    digest = str(asset.get("digest") or "").lower()
    digest_match = DIGEST_RE.fullmatch(digest)
    if not digest_match:
        raise UpdateError("digest SHA-256 asset tidak tersedia")
    download_url = str(asset.get("browser_download_url") or "")
    if download_url != expected_download_url(version):
        raise UpdateError("URL asset update tidak sesuai repo resmi")
    html_url = str(release.get("html_url") or "")
    expected_html = f"https://github.com/{REPO}/releases/tag/v{version}"
    if html_url != expected_html:
        raise UpdateError("URL halaman release tidak sesuai repo resmi")
    return {
        "version": version,
        "tag": f"v{version}",
        "releaseId": release.get("id"),
        "publishedAt": str(release.get("published_at") or ""),
        "releaseName": sanitize_release_name(release.get("name")),
        "releaseNotes": sanitize_release_notes(release.get("body")),
        "htmlUrl": html_url,
        "assetName": wanted,
        "assetSize": size,
        "sha256": digest_match.group(1),
        "downloadUrl": download_url,
    }


def _fsync_dir(path):
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def write_json_atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.part")
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)
    _fsync_dir(path.parent)


def read_json(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _request(url, current_version, etag=""):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": f"Friend-Activity/{version_text(current_version)}",
    }
    if etag:
        headers["If-None-Match"] = etag
    return urllib.request.Request(url, headers=headers)


def fetch_release(url, current_version, etag="", opener=None):
    """Ambil satu release. Balasan 304 dikembalikan sebagai penanda khusus."""
    opener = opener or urllib.request.urlopen
    try:
        with opener(_request(url, current_version, etag), timeout=20) as response:
            final = urlparse(response.geturl())
            if final.scheme != "https" or final.hostname != "api.github.com":
                raise UpdateError("URL API GitHub berubah ke host tidak dikenal")
            raw = response.read(1024 * 1024 + 1)
            if len(raw) > 1024 * 1024:
                raise UpdateError("metadata release terlalu besar")
            release = json.loads(raw.decode("utf-8"))
            return {
                "release": select_release_asset(release),
                "etag": response.headers.get("ETag", ""),
                "notModified": False,
            }
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return {"release": None, "etag": etag, "notModified": True}
        if exc.code in (403, 429):
            reset = exc.headers.get("X-RateLimit-Reset", "") if exc.headers else ""
            retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
            raise UpdateError(
                f"GitHub membatasi pemeriksaan update reset={reset} retry={retry_after}"
            ) from exc
        raise UpdateError(f"GitHub membalas HTTP {exc.code}") from exc
    except UpdateError:
        raise
    except Exception:
        return _curl_fetch_release(url, current_version, etag)


def _curl_fetch_release(url, current_version, etag=""):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "api.github.com":
        raise UpdateError("URL API GitHub tidak valid")
    command = [
        "curl",
        "--silent",
        "--show-error",
        "--location",
        "--proto",
        "=https",
        "--proto-redir",
        "=https",
        "--tlsv1.2",
        "--max-time",
        "20",
        "--max-filesize",
        str(1024 * 1024),
        "--dump-header",
        "-",
        "--header",
        "Accept: application/vnd.github+json",
        "--header",
        "X-GitHub-Api-Version: 2022-11-28",
        "--user-agent",
        f"Friend-Activity/{version_text(current_version)}",
    ]
    if etag:
        command += ["--header", f"If-None-Match: {etag}"]
    command.append(url)
    try:
        proc = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=25,
            check=False,
        )
    except Exception as exc:
        raise UpdateError(f"pemeriksaan update gagal {type(exc).__name__}") from exc
    if proc.returncode != 0:
        raise UpdateError(f"pemeriksaan update gagal curl {proc.returncode}")
    raw = proc.stdout
    header_blob, separator, body = raw.rpartition(b"\r\n\r\n")
    if not separator:
        header_blob, separator, body = raw.rpartition(b"\n\n")
    if not separator:
        raise UpdateError("balasan GitHub tidak valid")
    header_lines = header_blob.decode("iso-8859-1", errors="replace").splitlines()
    status_lines = [line for line in header_lines if line.startswith("HTTP/")]
    if not status_lines:
        raise UpdateError("balasan GitHub tidak valid")
    try:
        status = int(status_lines[-1].split()[1])
    except Exception as exc:
        raise UpdateError("balasan GitHub tidak valid") from exc
    headers = {}
    for line in header_lines:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    if status == 304:
        return {"release": None, "etag": etag, "notModified": True}
    if status in (403, 429):
        raise UpdateError(
            "GitHub membatasi pemeriksaan update "
            f"reset={headers.get('x-ratelimit-reset', '')} "
            f"retry={headers.get('retry-after', '')}"
        )
    if status != 200:
        raise UpdateError(f"GitHub membalas HTTP {status}")
    if len(body) > 1024 * 1024:
        raise UpdateError("metadata release terlalu besar")
    try:
        release = json.loads(body.decode("utf-8"))
    except Exception as exc:
        raise UpdateError("metadata release tidak valid") from exc
    return {
        "release": select_release_asset(release),
        "etag": headers.get("etag", ""),
        "notModified": False,
    }


class Updater:
    def __init__(
        self,
        current_version,
        plugin_dir,
        settings_dir,
        runtime_dir,
        logger=None,
        now=None,
        fetch=None,
        download_opener=None,
    ):
        self.current_version = version_text(current_version)
        self.plugin_dir = Path(plugin_dir)
        self.settings_dir = Path(settings_dir)
        self.runtime_dir = Path(runtime_dir)
        self.logger = logger
        self.now = now or time.time
        self.fetch = fetch or fetch_release
        self.download_opener = download_opener or urllib.request.urlopen
        self.cache_path = self.runtime_dir / "update-cache.json"
        self.journal_path = self.runtime_dir / "update-journal.json"
        self.stage_dir = self.runtime_dir / "update-stage"
        self.backup_dir = self.runtime_dir / "update-backups"

    def _log(self, message, *args):
        if self.logger:
            self.logger.info(message, *args)

    def _status(self, release, checked_at, stale=False, error=""):
        latest = release["version"] if release else ""
        available = bool(
            release and compare_versions(latest, self.current_version) > 0
        )
        return {
            "ok": not error,
            "currentVersion": self.current_version,
            "latestVersion": latest,
            "updateAvailable": available,
            "checkedAt": int(checked_at or 0),
            "stale": bool(stale),
            "error": error,
            "releaseUrl": release.get("htmlUrl", "") if release else "",
            "assetName": release.get("assetName", "") if release else "",
            "assetSize": release.get("assetSize", 0) if release else 0,
            "releaseName": (
                release.get("releaseName", "") if available else ""
            ),
            "releaseNotes": (
                list(release.get("releaseNotes") or []) if available else []
            ),
        }

    def check(self, force=False):
        now = self.now()
        cache = read_json(self.cache_path) or {}
        cached_release = cache.get("release")
        checked_at = float(cache.get("checkedAt") or 0)
        cooldown_until = float(cache.get("cooldownUntil") or 0)
        if not force and cached_release and now - checked_at < CACHE_TTL_SECONDS:
            return self._status(cached_release, checked_at)
        if now < cooldown_until and cached_release:
            return self._status(cached_release, checked_at, stale=True)
        try:
            result = self.fetch(
                LATEST_RELEASE_URL,
                self.current_version,
                str(cache.get("etag") or ""),
            )
            if result.get("notModified"):
                if not cached_release:
                    raise UpdateError("cache update kosong sesudah balasan 304")
                release = cached_release
                etag = result.get("etag") or cache.get("etag") or ""
            else:
                release = result["release"]
                etag = result.get("etag") or ""
            write_json_atomic(
                self.cache_path,
                {
                    "checkedAt": now,
                    "etag": etag,
                    "release": release,
                    "cooldownUntil": 0,
                },
            )
            return self._status(release, now)
        except Exception as exc:
            message = str(exc)[:300]
            if "membatasi pemeriksaan" in message:
                cache["cooldownUntil"] = now + RATE_LIMIT_COOLDOWN_SECONDS
                if cached_release:
                    write_json_atomic(self.cache_path, cache)
            if cached_release:
                return self._status(
                    cached_release, checked_at, stale=True, error=message
                )
            return self._status(None, checked_at, error=message)

    def _fresh_latest(self):
        cache = read_json(self.cache_path) or {}
        checked_at = float(cache.get("checkedAt") or 0)
        if (
            cache.get("release")
            and self.now() - checked_at <= PREPARE_FRESH_SECONDS
        ):
            return cache["release"]
        status = self.check(force=True)
        if not status["ok"] or status["stale"]:
            raise UpdateError(status["error"] or "metadata update sudah basi")
        cache = read_json(self.cache_path) or {}
        if not cache.get("release"):
            raise UpdateError("metadata update tidak tersedia")
        return cache["release"]

    def _download(self, release):
        self.stage_dir.mkdir(parents=True, exist_ok=True)
        final = self.stage_dir / (
            f"{release['assetName'][:-4]}-{release['sha256'][:16]}.zip"
        )
        if final.exists():
            if self._file_sha256(final) == release["sha256"]:
                inspect_plugin_zip(final, release["version"])
                return final
            final.unlink()
        temporary = final.with_suffix(".part")
        request = urllib.request.Request(
            release["downloadUrl"],
            headers={
                "Accept": "application/octet-stream",
                "User-Agent": f"Friend-Activity/{self.current_version}",
            },
        )
        digest = hashlib.sha256()
        total = 0
        try:
            with self.download_opener(request, timeout=60) as response:
                final_url = urlparse(response.geturl())
                if (
                    final_url.scheme != "https"
                    or final_url.hostname not in DOWNLOAD_HOSTS
                ):
                    raise UpdateError("unduhan update berubah ke host tidak dikenal")
                length = response.headers.get("Content-Length")
                if length and int(length) != release["assetSize"]:
                    raise UpdateError("ukuran unduhan update tidak cocok")
                with open(temporary, "wb") as handle:
                    while True:
                        chunk = response.read(128 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > MAX_ASSET_BYTES or total > release["assetSize"]:
                            raise UpdateError("unduhan update melebihi batas ukuran")
                        digest.update(chunk)
                        handle.write(chunk)
                    handle.flush()
                    os.fsync(handle.fileno())
            if total != release["assetSize"]:
                raise UpdateError("unduhan update tidak lengkap")
            if digest.hexdigest() != release["sha256"]:
                raise UpdateError("SHA-256 update tidak cocok")
            os.chmod(temporary, 0o600)
            os.replace(temporary, final)
            _fsync_dir(final.parent)
            inspect_plugin_zip(final, release["version"])
            return final
        except (urllib.error.URLError, OSError):
            try:
                temporary.unlink()
            except OSError:
                pass
            try:
                return self._download_with_curl(release, temporary, final)
            except Exception:
                try:
                    temporary.unlink()
                except OSError:
                    pass
                raise
        except Exception:
            try:
                temporary.unlink()
            except OSError:
                pass
            raise


    def _download_with_curl(self, release, temporary, final):
        command = [
            "curl",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--tlsv1.2",
            "--max-time",
            "60",
            "--max-filesize",
            str(MAX_ASSET_BYTES),
            "--user-agent",
            f"Friend-Activity/{self.current_version}",
            "--output",
            str(temporary),
            "--write-out",
            "%{url_effective}",
            release["downloadUrl"],
        ]
        proc = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=70,
            check=False,
        )
        if proc.returncode != 0:
            raise UpdateError(f"unduhan update gagal curl {proc.returncode}")
        effective = urlparse(proc.stdout.decode("utf-8", errors="replace").strip())
        if effective.scheme != "https" or effective.hostname not in DOWNLOAD_HOSTS:
            raise UpdateError("unduhan update berubah ke host tidak dikenal")
        if temporary.stat().st_size != release["assetSize"]:
            raise UpdateError("unduhan update tidak lengkap")
        if self._file_sha256(temporary) != release["sha256"]:
            raise UpdateError("SHA-256 update tidak cocok")
        os.chmod(temporary, 0o600)
        os.replace(temporary, final)
        _fsync_dir(final.parent)
        inspect_plugin_zip(final, release["version"])
        return final

    @staticmethod
    def _file_sha256(path):
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(128 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _backup_settings(self, target_version):
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        source = self.settings_dir / "settings.json"
        stamp = int(self.now())
        backup = self.backup_dir / (
            f"settings-v{self.current_version}-to-v{target_version}-{stamp}.json"
        )
        existed = source.exists()
        raw = None
        if existed:
            raw = read_json(source)
            if raw is None:
                raise UpdateError("settings lama tidak valid")
            write_json_atomic(backup, raw)
        return {
            "existed": existed,
            "path": str(backup) if existed else "",
            "sha256": self._file_sha256(backup) if existed else "",
            "settings": raw,
        }

    def _installer_artifact(self, update_zip, release):
        """Salin zip terverifikasi ke path tanpa spasi untuk installer Decky.

        Decky Loader v4.0.0 tersangkut pada status Opening zip file bila URI
        file berasal dari runtime Friend Activity yang namanya mengandung
        spasi. Folder sementara privat ini menghindari path tersebut tanpa
        mengubah zip, SHA, journal, backup, atau rollback.
        """
        folder = Path(tempfile.mkdtemp(prefix="friend-activity-update-"))
        artifact = folder / release["assetName"]
        try:
            shutil.copyfile(update_zip, artifact)
            os.chmod(folder, 0o700)
            os.chmod(artifact, 0o600)
            if self._file_sha256(artifact) != release["sha256"]:
                raise UpdateError("SHA-256 artifact installer tidak cocok")
            inspect_plugin_zip(artifact, release["version"])
        except Exception:
            shutil.rmtree(folder, ignore_errors=True)
            raise
        return artifact

    def prepare(self, expected_version):
        expected = version_text(expected_version)
        release = self._fresh_latest()
        if release["version"] != expected:
            raise UpdateError("versi update berubah, periksa lagi")
        if compare_versions(expected, self.current_version) <= 0:
            raise UpdateError("versi tujuan bukan update")
        update_zip = self._download(release)
        rollback_release = None
        rollback_zip = ""
        rollback_error = ""
        try:
            tag = quote(f"v{self.current_version}", safe="")
            result = self.fetch(
                f"{API_ROOT}/releases/tags/{tag}", self.current_version
            )
            rollback_release = result["release"]
            if rollback_release["version"] != self.current_version:
                raise UpdateError("release rollback versi tidak cocok")
            rollback_zip = str(self._download(rollback_release))
        except Exception as exc:
            rollback_error = str(exc)[:300]
        backup = self._backup_settings(expected)
        installer_artifact = self._installer_artifact(update_zip, release)
        journal = {
            "state": "prepared",
            "fromVersion": self.current_version,
            "toVersion": expected,
            "preparedAt": int(self.now()),
            "updateZip": str(update_zip),
            "updateSha256": release["sha256"],
            "installerArtifact": str(installer_artifact),
            "rollbackZip": rollback_zip,
            "rollbackSha256": (
                rollback_release["sha256"] if rollback_release else ""
            ),
            "rollbackError": rollback_error,
            "settingsBackup": backup,
        }
        write_json_atomic(self.journal_path, journal)
        self._prune_old_backups()
        self._log(
            "Friend Activity update v%s siap, rollback=%s",
            expected,
            bool(rollback_zip),
        )
        return {
            "ok": True,
            "version": expected,
            "artifact": installer_artifact.as_uri(),
            "sha256": release["sha256"],
            "rollbackAvailable": bool(rollback_zip),
            "rollbackError": rollback_error,
        }

    def discard(self):
        journal = read_json(self.journal_path) or {}
        for key in ("updateZip", "installerArtifact"):
            value = journal.get(key)
            if value:
                path = Path(value)
                try:
                    path.unlink()
                except OSError:
                    pass
                if key == "installerArtifact":
                    try:
                        path.parent.rmdir()
                    except OSError:
                        pass
        if journal:
            journal["state"] = "discarded"
            journal["discardedAt"] = int(self.now())
            write_json_atomic(self.journal_path, journal)
        return {"ok": True}

    def restore_settings_if_needed(self):
        journal = read_json(self.journal_path) or {}
        if journal.get("state") != "prepared":
            return False
        if journal.get("toVersion") != self.current_version:
            return False
        backup = journal.get("settingsBackup") or {}
        settings_path = self.settings_dir / "settings.json"
        current = read_json(settings_path)
        if backup.get("existed"):
            saved = backup.get("settings")
            if isinstance(saved, dict) and current != saved:
                write_json_atomic(settings_path, saved)
                self._log("Friend Activity settings dipulihkan sesudah update")
                return True
        elif settings_path.exists() and current is None:
            settings_path.unlink()
            return True
        return False

    def mark_boot_ok(self, version):
        if version_text(version) != self.current_version:
            return {"ok": False}
        journal = read_json(self.journal_path) or {}
        if journal.get("toVersion") == self.current_version:
            journal["state"] = "boot-ok"
            journal["bootOkAt"] = int(self.now())
            write_json_atomic(self.journal_path, journal)
        self._prune_old_backups()
        return {"ok": True, "version": self.current_version}

    def _prune_old_backups(self):
        cutoff = self.now() - BACKUP_RETENTION_SECONDS
        for folder in (self.stage_dir, self.backup_dir):
            if not folder.exists():
                continue
            for path in folder.iterdir():
                try:
                    if path.is_file() and path.stat().st_mtime < cutoff:
                        path.unlink()
                except OSError:
                    pass


def inspect_plugin_zip(path, expected_version):
    expected = version_text(expected_version)
    path = Path(path)
    if path.stat().st_size > MAX_ASSET_BYTES:
        raise UpdateError("zip update melebihi batas ukuran")
    try:
        archive = zipfile.ZipFile(path)
    except Exception as exc:
        raise UpdateError("zip update tidak valid") from exc
    with archive:
        infos = archive.infolist()
        if not infos or len(infos) > MAX_ZIP_ENTRIES:
            raise UpdateError("jumlah file zip update tidak valid")
        names = []
        total = 0
        for info in infos:
            name = info.filename
            if (
                not name
                or "\\" in name
                or "\x00" in name
                or name.startswith("/")
                or re.match(r"^[A-Za-z]:", name)
            ):
                raise UpdateError("path zip update tidak aman")
            parts = [part for part in name.split("/") if part]
            if not parts or any(part in (".", "..") for part in parts):
                raise UpdateError("path zip update tidak aman")
            if name in names:
                raise UpdateError("zip update berisi nama dobel")
            names.append(name)
            mode = (info.external_attr >> 16) & 0xFFFF
            kind = stat.S_IFMT(mode)
            if kind and kind not in (stat.S_IFREG, stat.S_IFDIR):
                raise UpdateError("zip update berisi symlink atau file khusus")
            if info.flag_bits & 0x1:
                raise UpdateError("zip update terenkripsi")
            if info.file_size > MAX_ASSET_BYTES:
                raise UpdateError("file zip update melebihi batas ukuran")
            total += info.file_size
            if total > MAX_EXTRACTED_BYTES:
                raise UpdateError("isi zip update melebihi batas ukuran")
            if info.compress_size and info.file_size / info.compress_size > 200:
                raise UpdateError("rasio kompresi zip update tidak wajar")
        roots = {name.split("/", 1)[0] for name in names}
        if roots != {PLUGIN_NAME}:
            raise UpdateError("folder atas zip update salah")
        required = {
            f"{PLUGIN_NAME}/main.py",
            f"{PLUGIN_NAME}/plugin.json",
            f"{PLUGIN_NAME}/package.json",
            f"{PLUGIN_NAME}/dist/index.js",
        }
        if not required.issubset(set(names)):
            raise UpdateError("zip update tidak lengkap")
        forbidden = {
            f"{PLUGIN_NAME}/settings.json",
            f"{PLUGIN_NAME}/remote_binary",
        }
        if forbidden.intersection(names):
            raise UpdateError("zip update berisi file terlarang")
        try:
            plugin = json.loads(
                archive.read(f"{PLUGIN_NAME}/plugin.json").decode("utf-8")
            )
            package = json.loads(
                archive.read(f"{PLUGIN_NAME}/package.json").decode("utf-8")
            )
            main_source = archive.read(f"{PLUGIN_NAME}/main.py").decode("utf-8")
            frontend = archive.read(f"{PLUGIN_NAME}/dist/index.js")
        except Exception as exc:
            raise UpdateError("metadata zip update tidak valid") from exc
        if plugin.get("name") != PLUGIN_NAME:
            raise UpdateError("nama plugin zip update salah")
        flags = plugin.get("flags") or []
        if not isinstance(flags, list) or any(
            str(flag).lower() in ("root", "_root") for flag in flags
        ):
            raise UpdateError("zip update meminta hak root")
        if package.get("name") != PACKAGE_NAME:
            raise UpdateError("nama paket zip update salah")
        if version_text(package.get("version")) != expected:
            raise UpdateError("versi zip update tidak cocok")
        if package.get("remote_binary"):
            raise UpdateError("zip update memakai remote binary")
        if not frontend:
            raise UpdateError("frontend zip update kosong")
        try:
            compile(main_source, "main.py", "exec")
        except SyntaxError as exc:
            raise UpdateError("backend zip update tidak valid") from exc
    return True
