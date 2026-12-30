import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import updater


def plugin_zip(version="1.2.0", extra=None, package_version=None, flags=None):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("Friend Activity/main.py", "class Plugin:\n    pass\n")
        archive.writestr("Friend Activity/updater.py", "# updater\n")
        archive.writestr(
            "Friend Activity/plugin.json",
            json.dumps({"name": "Friend Activity", "flags": flags or []}),
        )
        archive.writestr(
            "Friend Activity/package.json",
            json.dumps(
                {
                    "name": "friend-activity-decky",
                    "version": package_version or version,
                }
            ),
        )
        archive.writestr("Friend Activity/dist/index.js", "export default {};\n")
        archive.writestr("Friend Activity/LICENSE", "GPL\n")
        archive.writestr("Friend Activity/README.md", "Friend Activity\n")
        for name, data in extra or []:
            archive.writestr(name, data)
    return output.getvalue()


def release(version, payload=None, digest=None):
    payload = payload if payload is not None else plugin_zip(version)
    return {
        "id": 1,
        "tag_name": f"v{version}",
        "draft": False,
        "prerelease": False,
        "published_at": "2026-12-30T00:00:00Z",
        "name": "Friend Activity v" + version,
        "body": (
            "## What's changed\n"
            "- Favorite items now render.\n"
            "- <script>alert(1)</script> Safe **plain text** "
            "[details](https://example.com) ![shot](https://example.com/a.png)\n"
            "Full Changelog: https://example.com/compare"
        ),
        "html_url": (
            "https://github.com/destradess/friend-activity-decky/"
            f"releases/tag/v{version}"
        ),
        "assets": [
            {
                "name": updater.asset_name(version),
                "size": len(payload),
                "digest": digest
                or "sha256:" + hashlib.sha256(payload).hexdigest(),
                "browser_download_url": updater.expected_download_url(version),
            }
        ],
    }


class FakeResponse(io.BytesIO):
    def __init__(self, payload, url):
        super().__init__(payload)
        self.url = url
        self.headers = {"Content-Length": str(len(payload))}

    def geturl(self):
        return self.url

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class UpdaterTests(unittest.TestCase):
    def make_updater(self, root, current="1.1.99", latest="1.2.0", now=1000):
        payloads = {
            updater.expected_download_url(latest): plugin_zip(latest),
            updater.expected_download_url(current): plugin_zip(current),
        }
        releases = {
            updater.LATEST_RELEASE_URL: release(latest, payloads[updater.expected_download_url(latest)]),
            f"{updater.API_ROOT}/releases/tags/v{current}": release(
                current, payloads[updater.expected_download_url(current)]
            ),
        }
        calls = []

        def fetch(url, current_version, etag=""):
            calls.append(url)
            return {
                "release": updater.select_release_asset(releases[url]),
                "etag": "etag-1",
                "notModified": False,
            }

        def opener(request, timeout=60):
            url = request.full_url
            return FakeResponse(payloads[url], url)

        root = Path(root)
        plugin = root / "plugin"
        settings = root / "settings"
        runtime = root / "runtime"
        plugin.mkdir(exist_ok=True)
        settings.mkdir(exist_ok=True)
        (settings / "settings.json").write_text(
            json.dumps(
                {"language": "id", "qamTab": True, "qamPosition": "second"}
            ),
            encoding="utf-8",
        )
        instance = updater.Updater(
            current,
            plugin,
            settings,
            runtime,
            now=lambda: now,
            fetch=fetch,
            download_opener=opener,
        )
        return instance, calls, payloads

    def test_semver_and_asset_selection(self):
        self.assertEqual(updater.compare_versions("1.2.0", "1.1.99"), 1)
        self.assertEqual(updater.compare_versions("v1.2.0", "1.2.0"), 0)
        self.assertEqual(updater.compare_versions("1.1.98", "1.1.99"), -1)
        selected = updater.select_release_asset(release("1.2.0"))
        self.assertEqual(selected["assetName"], "Friend-Activity-v1.2.0.zip")
        self.assertEqual(
            selected["releaseNotes"],
            [
                "• Favorite items now render.",
                "• alert(1) Safe plain text details shot",
            ],
        )
        self.assertNotIn("<script>", " ".join(selected["releaseNotes"]))
        with self.assertRaises(updater.UpdateError):
            updater.select_release_asset(release("1.2.0", digest="sha256:bad"))

    def test_check_cache_same_and_older(self):
        with tempfile.TemporaryDirectory() as root:
            instance, calls, _ = self.make_updater(root)
            status = instance.check()
            self.assertTrue(status["updateAvailable"])
            self.assertEqual(status["latestVersion"], "1.2.0")
            self.assertEqual(len(status["releaseNotes"]), 2)
            instance.check()
            self.assertEqual(len(calls), 1)
            instance.check(force=True)
            self.assertEqual(len(calls), 2)
        with tempfile.TemporaryDirectory() as root:
            instance, _, _ = self.make_updater(
                root, current="1.2.0", latest="1.2.0"
            )
            same = instance.check()
            self.assertFalse(same["updateAvailable"])
            self.assertEqual(same["releaseNotes"], [])
        with tempfile.TemporaryDirectory() as root:
            instance, _, _ = self.make_updater(
                root, current="1.2.0", latest="1.1.99"
            )
            older = instance.check()
            self.assertFalse(older["updateAvailable"])
            self.assertEqual(older["releaseNotes"], [])

    def test_prepare_backup_rollback_and_restore(self):
        with tempfile.TemporaryDirectory() as root:
            instance, _, _ = self.make_updater(root)
            prepared = instance.prepare("1.2.0")
            self.assertTrue(prepared["ok"])
            self.assertTrue(prepared["rollbackAvailable"])
            self.assertTrue(prepared["artifact"].startswith("file://"))
            self.assertNotIn("%20", prepared["artifact"])
            journal = updater.read_json(instance.journal_path)
            self.assertTrue(Path(journal["installerArtifact"]).exists())
            self.assertEqual(journal["fromVersion"], "1.1.99")
            self.assertEqual(journal["toVersion"], "1.2.0")
            self.assertTrue(Path(journal["rollbackZip"]).exists())
            self.assertTrue(Path(journal["settingsBackup"]["path"]).exists())

            new_instance, _, _ = self.make_updater(
                root, current="1.2.0", latest="1.2.0"
            )
            settings_path = new_instance.settings_dir / "settings.json"
            settings_path.write_text("{ rusak", encoding="utf-8")
            self.assertTrue(new_instance.restore_settings_if_needed())
            restored = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(restored["language"], "id")
            self.assertTrue(new_instance.mark_boot_ok("1.2.0")["ok"])

    def test_hash_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            instance, _, payloads = self.make_updater(root)
            selected = updater.select_release_asset(release("1.2.0"))
            selected["sha256"] = "0" * 64
            with self.assertRaises(updater.UpdateError):
                instance._download(selected)

    def test_malicious_zips_rejected(self):
        cases = [
            plugin_zip(extra=[("Friend Activity/../evil.py", "x")]),
            plugin_zip(extra=[("/tmp/evil.py", "x")]),
            plugin_zip(package_version="9.9.9"),
            plugin_zip(flags=["root"]),
            plugin_zip(extra=[("Friend Activity/settings.json", "{}")]),
        ]
        duplicate = io.BytesIO()
        with zipfile.ZipFile(duplicate, "w") as archive:
            archive.writestr("Friend Activity/main.py", "x")
            archive.writestr("Friend Activity/main.py", "y")
        cases.append(duplicate.getvalue())

        symlink = io.BytesIO()
        with zipfile.ZipFile(symlink, "w") as archive:
            info = zipfile.ZipInfo("Friend Activity/link")
            info.create_system = 3
            info.external_attr = 0o120777 << 16
            archive.writestr(info, "/tmp/evil")
        cases.append(symlink.getvalue())

        with tempfile.TemporaryDirectory() as root:
            for index, payload in enumerate(cases):
                path = Path(root) / f"case-{index}.zip"
                path.write_bytes(payload)
                with self.assertRaises(updater.UpdateError):
                    updater.inspect_plugin_zip(path, "1.2.0")

    def test_valid_zip_accepted(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "valid.zip"
            path.write_bytes(plugin_zip())
            self.assertTrue(updater.inspect_plugin_zip(path, "1.2.0"))


if __name__ == "__main__":
    unittest.main()
