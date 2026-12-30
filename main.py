import asyncio
import glob
import time
import base64
import html as html_lib
import importlib.util
import json
import os
import re
import socket
import struct
import subprocess
import urllib.request
from urllib.parse import parse_qs, urlencode, urljoin, urlparse

import decky

PLUGIN_VERSION = "1.2.8"


def _load_updater_module():
    candidates = []
    try:
        candidates.append(os.path.join(os.path.dirname(__file__), "updater.py"))
    except NameError:
        pass
    plugin_dir = getattr(decky, "DECKY_PLUGIN_DIR", "")
    if plugin_dir:
        candidates.append(os.path.join(plugin_dir, "updater.py"))
    for path in candidates:
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location(
                "friend_activity_updater", path
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise RuntimeError("modul updater tidak ditemukan")


updater = _load_updater_module()

CDP_HOST = "127.0.0.1"
CDP_PORT = 8080
ALLOWED_IMAGE_HOSTS = (
    "steamstatic.com",
    "steamusercontent.com",
    "steamcommunity.com",
    "akamaihd.net",
)


def clean_space(value, limit=None):
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return text[:limit] if limit is not None else text


def curl_bytes(url, limit, referer=""):
    command = [
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--max-time", "10", "--max-filesize", str(limit),
        "--proto", "=https", "--tlsv1.2", "--user-agent", "Mozilla/5.0",
    ]
    if referer:
        command += ["--referer", referer]
    return subprocess.run(
        command + [url], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=15, check=False,
    )


def fetch_bytes(url, limit, headers, log_message, raise_on_curl=False):
    try:
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.read(limit + 1)
    except Exception as exc:
        decky.logger.warning(log_message, type(exc).__name__)
    try:
        proc = curl_bytes(url, limit)
    except Exception:
        if raise_on_curl:
            raise
        return b""
    if proc.returncode == 0:
        return proc.stdout
    if raise_on_curl:
        raise RuntimeError(f"curl pencarian Steam kode {proc.returncode}")
    return b""


class CDP:
    """Minimal CDP websocket client, stdlib only, loopback only."""

    def __init__(self, ws_url):
        parsed = urlparse(ws_url)
        if parsed.hostname not in ("127.0.0.1", "localhost"):
            raise RuntimeError("CDP bukan loopback")
        path = parsed.path + (("?" + parsed.query) if parsed.query else "")
        self.sock = socket.create_connection((CDP_HOST, CDP_PORT), timeout=15)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall(
            (
                f"GET {path} HTTP/1.1\r\nHost: {CDP_HOST}:{CDP_PORT}\r\n"
                "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
            ).encode()
        )
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("handshake CDP tertutup")
            buf += chunk
        if b"101" not in buf.split(b"\r\n")[0]:
            raise ConnectionError("handshake CDP gagal")
        self._id = 0

    def _send(self, text):
        data = text.encode()
        mask = os.urandom(4)
        header = bytearray([0x81])
        if len(data) < 126:
            header.append(0x80 | len(data))
        elif len(data) < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", len(data))
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", len(data))
        header += mask
        self.sock.sendall(
            bytes(header) + bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        )

    def _recv_exact(self, n):
        data = b""
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise ConnectionError("CDP tertutup")
            data += chunk
        return data

    def _recv(self):
        payload = b""
        while True:
            b1, b2 = self._recv_exact(2)
            fin = b1 & 0x80
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._recv_exact(8))[0]
            if b2 & 0x80:
                mask = self._recv_exact(4)
                data = bytes(
                    c ^ mask[i % 4] for i, c in enumerate(self._recv_exact(length))
                )
            else:
                data = self._recv_exact(length)
            if opcode == 9:
                continue
            payload += data
            if fin:
                return payload.decode()

    def call(self, method, params=None, timeout=30):
        self._id += 1
        mid = self._id
        self.sock.settimeout(timeout)
        self._send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(str(msg["error"])[:300])
                return msg.get("result", {})

    def evaluate(self, expr, timeout=30):
        result = self.call(
            "Runtime.evaluate",
            {"expression": expr, "awaitPromise": True, "returnByValue": True},
            timeout=timeout,
        )
        if result.get("exceptionDetails"):
            raise RuntimeError("evaluasi di view Community gagal")
        return result.get("result", {}).get("value")

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def find_community_target():
    with urllib.request.urlopen(
        f"http://{CDP_HOST}:{CDP_PORT}/json/list", timeout=5
    ) as resp:
        targets = json.load(resp)
    for target in targets:
        url = target.get("url", "")
        if url.startswith("https://steamcommunity.com/") and "/home" in url:
            return target
    for target in targets:
        if target.get("url", "").startswith("https://steamcommunity.com/"):
            return target
    return None


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []
        self.parent = parent

    def classes(self):
        return self.attrs.get("class", "").split()

    def has_class(self, name):
        return name in self.classes()


class DOMParser:
    """Tokenizer HTML kecil karena Python Decky tidak membawa html.parser."""

    VOID = {"img", "br", "input", "hr", "meta", "link", "source"}
    TAG_RE = re.compile(
        r"<!--.*?-->|<!\[CDATA\[.*?\]\]>|<\?.*?\?>|<![^>]*>|"
        r"</\s*([A-Za-z][\w:-]*)\s*>|"
        r"<([A-Za-z][\w:-]*)((?:\s+[^\s=/>]+(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+))?)*)\s*(/?)>",
        re.S,
    )
    ATTR_RE = re.compile(
        r"([^\s=/>]+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+)))?"
    )

    def __init__(self):
        self.root = Node("root", [])
        self.cur = self.root

    def feed(self, markup):
        pos = 0
        raw_tag = None
        for match in self.TAG_RE.finditer(markup or ""):
            text = markup[pos : match.start()]
            if text and raw_tag is None:
                self.cur.children.append(html_lib.unescape(text))
            pos = match.end()
            end_tag = match.group(1)
            start_tag = match.group(2)
            if raw_tag is not None:
                if end_tag and end_tag.lower() == raw_tag:
                    self._end(raw_tag)
                    raw_tag = None
                continue
            if end_tag:
                self._end(end_tag.lower())
                continue
            if not start_tag:
                continue
            tag = start_tag.lower()
            attrs = []
            for attr in self.ATTR_RE.finditer(match.group(3) or ""):
                value = attr.group(2)
                if value is None:
                    value = attr.group(3)
                if value is None:
                    value = attr.group(4)
                attrs.append(
                    (attr.group(1).lower(), html_lib.unescape(value or ""))
                )
            node = Node(tag, attrs, self.cur)
            self.cur.children.append(node)
            if tag not in self.VOID and match.group(4) != "/":
                self.cur = node
                if tag in ("script", "style"):
                    raw_tag = tag
        tail = markup[pos:] if markup else ""
        if tail and raw_tag is None:
            self.cur.children.append(html_lib.unescape(tail))

    def _end(self, tag):
        cur = self.cur
        while cur.parent is not None and cur.tag != tag:
            cur = cur.parent
        if cur.parent is not None:
            self.cur = cur.parent


def iter_nodes(node):
    yield node
    for child in node.children:
        if isinstance(child, Node):
            yield from iter_nodes(child)


def find_all(node, pred):
    return [n for n in iter_nodes(node) if pred(n)]


def find_first(node, pred):
    for n in iter_nodes(node):
        if pred(n):
            return n
    return None


def by_class(name):
    return lambda node: node.has_class(name)


def by_tag(name):
    return lambda node: node.tag == name


def has_ancestor_class(node, names):
    cur = node
    while cur is not None:
        if any(cur.has_class(name) for name in names):
            return True
        cur = cur.parent
    return False


EMOTICON_ALT_RE = re.compile(r"^:([A-Za-z0-9_]{1,64}):$")
EMOTICON_HOSTS = ("steamstatic.com", "akamaihd.net")


def safe_emoticon(node):
    """Ambil emoticon Steam resmi saja, bukan gambar HTML umum."""
    if node is None or node.tag != "img" or not node.has_class("emoticon"):
        return None
    alt = clean_space(node.attrs.get("alt", ""), 80)
    title = clean_space(node.attrs.get("title", ""), 120)
    match = EMOTICON_ALT_RE.fullmatch(alt)
    if not match:
        return None
    name = match.group(1)
    src = html_lib.unescape(node.attrs.get("src", "")).strip()
    if src.startswith("//"):
        src = "https:" + src
    elif src.startswith("http://"):
        src = "https://" + src[len("http://"):]
    if not src or len(src) > 512 or re.search(r"[\s\x00-\x1f\x7f]", src):
        return None
    parsed = urlparse(src)
    host = parsed.hostname or ""
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or not any(host == item or host.endswith("." + item) for item in EMOTICON_HOSTS)
        or parsed.path.rstrip("/") != f"/economy/emoticon/{name}"
    ):
        return None
    return {
        "alt": alt,
        "title": title or alt,
        "src": parsed._replace(fragment="").geturl(),
    }


def normalize_text_lines(text, preserve_blank_lines=False):
    lines = [
        re.sub(r"[ \t]+", " ", line).strip()
        for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    ]
    if not preserve_blank_lines:
        return "\n".join(line for line in lines if line).strip()
    output = []
    blank_pending = False
    for line in lines:
        if line:
            if output and blank_pending:
                output.append("")
            output.append(line)
            blank_pending = False
        elif output:
            blank_pending = True
    return "\n".join(output).strip()


def node_text(node, skip_classes=(), preserve_blank_lines=False, emoticons=None):
    if node is None:
        return ""
    parts = []

    def rec(n):
        if isinstance(n, str):
            parts.append(n)
            return
        if n.tag in ("script", "style"):
            return
        if any(c in skip_classes for c in n.classes()):
            return
        if n.tag == "br":
            parts.append("\n")
            return
        if n.tag == "img" and n.has_class("emoticon"):
            emoticon = safe_emoticon(n)
            alt = clean_space(n.attrs.get("alt", ""), 80)
            if emoticon:
                parts.append(emoticon["alt"])
                if emoticons is not None and emoticon not in emoticons:
                    emoticons.append(emoticon)
            elif EMOTICON_ALT_RE.fullmatch(alt):
                parts.append(alt)
            return
        for child in n.children:
            rec(child)
        if n.tag == "p" and preserve_blank_lines:
            parts.append("\n\n")
        elif n.tag in ("div", "p", "li"):
            parts.append("\n")

    rec(node)
    text = "".join(parts)
    text = html_lib.unescape(text).replace("\xa0", " ")
    return normalize_text_lines(text, preserve_blank_lines)


def safe_image(url):
    if not url:
        return ""
    url = html_lib.unescape(url).strip()
    if url.startswith("//"):
        url = "https:" + url
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return ""
    host = parsed.hostname or ""
    if not any(host == h or host.endswith("." + h) for h in ALLOWED_IMAGE_HOSTS):
        return ""
    return url


def srcset_candidate(node):
    srcset = node.attrs.get("srcset", "").strip()
    first = srcset.split(",", 1)[0].strip().split() if srcset else []
    return safe_image(first[0]) if first else ""


def img_candidate(img):
    return srcset_candidate(img) or safe_image(img.attrs.get("src", ""))


def inside_avatar_frame(node):
    return has_ancestor_class(node, ("profile_avatar_frame",))


def img_src(node):
    if node is None:
        return ""
    images = [node] if node.tag == "img" else find_all(node, by_tag("img"))
    for img in images:
        if inside_avatar_frame(img):
            continue
        candidate = img_candidate(img)
        if candidate:
            return candidate
    return ""


APP_LINK_RE = re.compile(
    r"(?:store\.steampowered\.com|steamcommunity\.com)/app/(\d+)(?:[/?#]|$)",
    re.I,
)
APP_IMAGE_RE = re.compile(r"/(?:steam/)?apps/(\d+)/", re.I)


def appid_from_href(href):
    match = APP_LINK_RE.search(html_lib.unescape(href or ""))
    return match.group(1) if match else ""


def appid_from_image(src):
    match = APP_IMAGE_RE.search(html_lib.unescape(src or ""))
    return match.group(1) if match else ""


def parsed_community_url(href, limit):
    value = html_lib.unescape(href or "").strip()
    if not value or len(value) > limit or re.search(r"[\s\x00-\x1f\x7f]", value):
        return "", None
    if value.startswith("//"):
        value = "https:" + value
    value = urljoin("https://steamcommunity.com/", value)
    return value, urlparse(value)


def safe_body_link(href):
    """Terima hanya alamat web http atau https tanpa kredensial tertanam."""
    value, parsed = parsed_community_url(href, 2048)
    if parsed is None:
        return ""
    if (
        parsed.hostname == "steamcommunity.com"
        and parsed.path.rstrip("/") == "/linkfilter"
    ):
        query = parse_qs(parsed.query)
        target = (query.get("u") or query.get("url") or [""])[0]
        return safe_body_link(target) if target and target != value else ""
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        return ""
    return parsed.geturl()


PROFILE_PATH_RE = re.compile(
    r"^/(?:profiles/\d+|id/[^/]+|groups/[^/]+|gid/\d+)/?$",
    re.I,
)


def safe_profile_url(href):
    """Terima hanya profil akun atau grup resmi Steam Community."""
    _value, parsed = parsed_community_url(href, 512)
    if parsed is None:
        return ""
    if (
        parsed.scheme != "https"
        or parsed.hostname != "steamcommunity.com"
        or parsed.username
        or parsed.password
        or not PROFILE_PATH_RE.fullmatch(parsed.path or "")
    ):
        return ""
    return f"https://steamcommunity.com{parsed.path.rstrip('/')}/"


def find_profile_url(node, preferred_text=""):
    """Cari tautan profil pada potongan header, avatar, atau komentar."""
    if node is None:
        return ""
    candidates = []
    nodes = [node] if getattr(node, "tag", "") == "a" else []
    nodes.extend(find_all(node, by_tag("a")))
    for link in nodes:
        url = safe_profile_url(link.attrs.get("href", ""))
        if url:
            candidates.append((clean_space(node_text(link)), url))
    preferred = clean_space(preferred_text).lower()
    if preferred:
        for text, url in candidates:
            if text.lower() == preferred:
                return url
    return candidates[0][1] if candidates else ""


BODY_LINK_EXCLUSIONS = (
    "commentthread_comment", "commentthread_entry",
    "blotter_voters_names", "found_helpful",
)
GAME_REF_EXCLUSIONS = (
    "commentthread_comment", "commentthread_entry", "blotter_daily_rollup",
)


def parse_body_links(body_nodes):
    """Ambil label dan tujuan link asli dari caption status atau pengumuman."""
    links = []
    seen = set()
    for holder in body_nodes:
        for link in find_all(holder, by_tag("a")):
            if has_ancestor_class(link, BODY_LINK_EXCLUSIONS):
                continue
            text = node_text(link, preserve_blank_lines=True)[:500]
            url = safe_body_link(link.attrs.get("href", ""))
            if not text or not url:
                continue
            key = (text, url)
            if key in seen:
                continue
            seen.add(key)
            links.append({"text": text, "url": url})
            if len(links) >= 20:
                return links
    return links


def parse_game_refs(block):
    """Ambil referensi game yang benar benar membawa appid Steam."""
    refs = {}
    order = []

    def add(appid, name=""):
        if not appid or not appid.isdigit():
            return
        clean_name = clean_space(name, 160)
        if appid not in refs:
            refs[appid] = {"appid": appid, "name": clean_name}
            order.append(appid)
        elif clean_name and not refs[appid]["name"]:
            refs[appid]["name"] = clean_name

    for link in find_all(block, by_tag("a")):
        if has_ancestor_class(link, GAME_REF_EXCLUSIONS):
            continue
        appid = appid_from_href(link.attrs.get("href", ""))
        if appid:
            add(appid, node_text(link))

    for img in find_all(block, by_tag("img")):
        if has_ancestor_class(img, GAME_REF_EXCLUSIONS):
            continue
        src = img_candidate(img)
        if "capsule" in src:
            add(appid_from_image(src), img.attrs.get("alt", ""))

    return [refs[appid] for appid in order[:12]]


PROFILE_ITEM_PATH_RE = re.compile(
    r"^/(?:community_assets/images/items|steamcommunity/public/images/items)"
    r"/\d+/[0-9a-f]{32,64}\.(png|gif|jpg|jpeg|webp)$",
    re.I,
)
PROFILE_ITEM_HOSTS = ("steamstatic.com", "akamaihd.net")


def safe_profile_item_image(url, extensions):
    """Terima hanya aset item profil resmi Steam dengan pola ketat."""
    value = html_lib.unescape(str(url or "")).strip()
    if value.startswith("//"):
        value = "https:" + value
    elif value.startswith("http://"):
        value = "https://" + value[len("http://"):]
    if not value or len(value) > 512 or re.search(r"[\s\x00-\x1f\x7f]", value):
        return ""
    parsed = urlparse(value)
    host = parsed.hostname or ""
    match = PROFILE_ITEM_PATH_RE.fullmatch(parsed.path or "")
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or parsed.query
        or not any(host == item or host.endswith("." + item) for item in PROFILE_ITEM_HOSTS)
        or not match
        or match.group(1).lower() not in extensions
    ):
        return ""
    return parsed._replace(fragment="").geturl()


def srcset_candidates(node):
    values = []
    for part in node.attrs.get("srcset", "").split(","):
        bits = part.strip().split()
        if bits:
            values.append(bits[0])
    return values


def picture_candidates(node, frame):
    reduced = []
    normal = []
    if node is None:
        return reduced, normal
    for source in find_all(node, by_tag("source")):
        if inside_avatar_frame(source) != frame:
            continue
        target = (
            reduced
            if "prefers-reduced-motion" in source.attrs.get("media", "")
            else normal
        )
        target.extend(srcset_candidates(source))
    return reduced, normal


def first_safe_profile_item(values, extensions):
    for value in values:
        candidate = safe_profile_item_image(value, extensions)
        if candidate:
            return candidate
    return ""


def avatar_assets(node):
    """Pisahkan avatar statis, avatar animasi, dan frame Steam.

    Markup Steam memakai picture dengan sumber reduced motion untuk
    gambar diam. Avatar animasi berada pada img picture di luar frame,
    sedangkan frame berada di profile_avatar_frame sebagai overlay.
    """
    assets = {"avatar": ""}
    if node is None:
        return assets

    frame_node = find_first(node, by_class("profile_avatar_frame"))
    if frame_node is not None:
        reduced, normal = picture_candidates(frame_node, True)
        frame_values = list(normal)
        for img in find_all(frame_node, by_tag("img")):
            frame_values.extend(srcset_candidates(img))
            if img.attrs.get("src"):
                frame_values.append(img.attrs["src"])
        frame = first_safe_profile_item(frame_values, ("png", "gif", "webp"))
        frame_static = first_safe_profile_item(
            reduced, ("png", "gif", "jpg", "jpeg", "webp")
        )
        if frame:
            assets["avatarFrame"] = frame
        if frame_static and frame_static != frame:
            assets["avatarFrameStatic"] = frame_static

    reduced, normal = picture_candidates(node, False)
    static = ""
    for value in reduced:
        candidate = safe_image(value)
        if candidate:
            static = candidate
            break
    animated_values = list(normal)
    plain_values = []
    for img in find_all(node, by_tag("img")):
        if inside_avatar_frame(img):
            continue
        values = srcset_candidates(img)
        if img.attrs.get("src"):
            values.append(img.attrs["src"])
        animated_values.extend(values)
        plain_values.extend(values)
    animated = first_safe_profile_item(animated_values, ("gif", "png", "webp"))
    if not static:
        plain_candidates = [
            candidate
            for value in plain_values
            if (candidate := safe_image(value)) and candidate != animated
        ]
        static = next(
            (candidate for candidate in plain_candidates if "_medium." in candidate),
            plain_candidates[0] if plain_candidates else "",
        )
    if not static:
        static = img_src(node)
    assets["avatar"] = static
    if animated and animated != static:
        assets["avatarAnimated"] = animated
    return assets


def avatar_src(node):
    return avatar_assets(node)["avatar"]


def rich_segments(node):
    """Ambil potongan teks rollup, tautan nama dan game ditandai kuat."""
    raw = []

    def rec(current, strong=False, appid="", profile_url=""):
        if isinstance(current, str):
            raw.append((current, strong, appid, profile_url))
            return
        if current.tag in ("script", "style", "img"):
            return
        if current.has_class("blotter_rollup_avatar"):
            return
        next_strong = strong or current.tag == "a"
        next_appid = appid
        next_profile_url = profile_url
        if current.tag == "a":
            next_appid = appid_from_href(current.attrs.get("href", "")) or appid
            next_profile_url = (
                safe_profile_url(current.attrs.get("href", "")) or profile_url
            )
        if current.tag == "br":
            raw.append((" ", strong, appid, profile_url))
            return
        for child in current.children:
            rec(child, next_strong, next_appid, next_profile_url)

    rec(node)

    def make_segment(text, strong, appid="", profile_url=""):
        segment = {"text": text, "strong": strong}
        if appid:
            segment["appid"] = appid
        if profile_url:
            segment["profileUrl"] = profile_url
        return segment

    segments = []
    for text, strong, appid, profile_url in raw:
        text = re.sub(r"\s+", " ", html_lib.unescape(text).replace("\xa0", " "))
        if not text:
            continue
        if (
            segments
            and segments[-1]["strong"] == strong
            and segments[-1].get("appid", "") == appid
            and segments[-1].get("profileUrl", "") == profile_url
        ):
            segments[-1]["text"] += text
        else:
            segments.append(make_segment(text, strong, appid, profile_url))

    cleaned = []
    for segment in segments:
        text = segment["text"]
        if not cleaned:
            text = text.lstrip()
        elif cleaned[-1]["text"].endswith(" ") and text.startswith(" "):
            text = text.lstrip()
        elif (
            cleaned[-1]["text"]
            and not cleaned[-1]["text"].endswith((" ", "(", "[", "“"))
            and text
            and not text.startswith((" ", ".", ",", ":", ";", "!", "?", ")", "]"))
        ):
            text = " " + text
        if text:
            cleaned.append(make_segment(
                text, segment["strong"],
                segment.get("appid", ""), segment.get("profileUrl", ""),
            ))
    if cleaned:
        cleaned[-1]["text"] = cleaned[-1]["text"].rstrip()
        cleaned = [segment for segment in cleaned if segment["text"]]
    return cleaned


def safe_published_item_url(href):
    value, parsed = parsed_community_url(href, 1024)
    if parsed is None:
        return ""
    if (
        parsed.scheme != "https"
        or parsed.hostname != "steamcommunity.com"
        or parsed.username
        or parsed.password
    ):
        return ""
    path = parsed.path.rstrip("/")
    if re.fullmatch(r"/sharedfiles/filedetails", path, re.I):
        item_id = (parse_qs(parsed.query).get("id") or [""])[0]
        if item_id.isdigit():
            return f"https://steamcommunity.com/sharedfiles/filedetails/?id={item_id}"
        return ""
    if re.fullmatch(r"/app/\d+/filedetails", path, re.I):
        item_id = (parse_qs(parsed.query).get("id") or [""])[0]
        if item_id.isdigit():
            return f"https://steamcommunity.com{path}/?id={item_id}"
        return ""
    if re.fullmatch(r"/(?:profiles/\d+|id/[^/]+)/recommended/\d+", path, re.I):
        return f"https://steamcommunity.com{path}/"
    return ""


def published_item_kind(type_text, classes):
    text = clean_space(type_text).lower()
    class_text = " ".join(classes).lower()
    patterns = (
        ("screenshot", r"screenshot|tangkapan layar"),
        ("artwork", r"artwork|karya seni"),
        ("guide", r"\bguide\b|panduan"),
        ("review", r"\breview\b|ulasan"),
        ("collection", r"collection|koleksi"),
        ("video", r"\bvideo\b"),
        ("workshop", r"workshop|mod\b|map\b|peta"),
    )
    for kind, pattern in patterns:
        if re.search(pattern, text):
            return kind
    for kind, pattern in patterns:
        if kind in class_text:
            return kind
    return "published"


def published_game_name(type_text):
    text = clean_space(type_text, 300)
    match = re.search(
        r"(?:screenshot|artwork|guide|review|collection|video|workshop item|item|"
        r"tangkapan layar|karya seni|panduan|ulasan|koleksi)"
        r"(?:\s+of|\s+for|\s+dari|\s+untuk)\s+(.+)$",
        text,
        re.I,
    )
    return clean_space(match.group(1), 160) if match else ""


def larger_ugc_image(src):
    src = safe_image(src)
    if not src:
        return ""
    parsed = urlparse(src)
    if "steamusercontent.com" not in (parsed.hostname or ""):
        return src
    query = parse_qs(parsed.query)
    if "imw" in query:
        query["imw"] = ["640"]
    if "imh" in query:
        query["imh"] = ["360"]
    if "ima" in query:
        query["ima"] = ["fit"]
    query.pop("letterbox", None)
    query.pop("imcolor", None)
    return parsed._replace(query=urlencode(query, doseq=True)).geturl()


def parse_published_item(block, headline):
    box = find_first(block, by_class("dynamiclink_box"))
    if box is None:
        return None
    url = safe_published_item_url(box.attrs.get("href", ""))
    title_node = find_first(box, by_class("dynamiclink_name"))
    type_node = find_first(box, by_class("dynamiclink_type"))
    author_node = find_first(box, by_class("dynamiclink_author"))
    author_name_node = find_first(box, by_class("dynamiclink_authorname"))
    description_node = find_first(box, by_class("dynamiclink_description"))
    preview_node = find_first(box, by_class("dynamiclink_preview"))
    title = clean_space(node_text(title_node), 600) if title_node else ""
    type_text = clean_space(node_text(type_node), 300) if type_node else ""
    creator = ""
    if author_name_node is not None:
        creator = clean_space(node_text(author_name_node), 160)
    elif author_node is not None:
        creator = re.sub(
            r"^(?:by|oleh)\s*:\s*",
            "",
            clean_space(node_text(author_node), 200),
            flags=re.I,
        )
    creator_url = find_profile_url(author_node, creator) if author_node else ""
    description_emoticons = []
    description = (
        node_text(
            description_node,
            preserve_blank_lines=True,
            emoticons=description_emoticons,
        )[:3000]
        if description_node
        else ""
    )
    appid = str(box.attrs.get("data-appid") or "")
    if not appid.isdigit():
        entry = find_first(block, by_class("blotter_entry"))
        appid = str(entry.attrs.get("data-appid") or "") if entry else ""
    if not appid.isdigit():
        appid = ""
    published_file_id = str(box.attrs.get("data-publishedfileid") or "")
    if not published_file_id.isdigit():
        match = re.search(r"[?&]id=(\d+)", url)
        published_file_id = match.group(1) if match else ""
    classes = []
    current = box
    while current is not None:
        classes.extend(current.classes())
        if current.has_class("blotter_block"):
            break
        current = current.parent
    kind = published_item_kind(type_text, classes)
    favorite = bool(
        re.search(
            r"added an item to their favorites|menambahkan item ke favorit|"
            r"menambahkan .* ke daftar favorit",
            headline or "",
            re.I,
        )
    )
    thumbnail = larger_ugc_image(img_src(preview_node)) if preview_node else ""
    return {
        "kind": kind,
        "favorite": favorite,
        "title": title,
        "description": description,
        "emoticons": description_emoticons,
        "typeText": type_text,
        "creator": creator,
        "creatorUrl": creator_url,
        "gameName": published_game_name(type_text),
        "gameAppid": appid,
        "url": url,
        "thumbnail": thumbnail,
        "publishedFileId": published_file_id,
    }


def parse_daily_rollup(block):
    rollup = find_first(block, by_class("blotter_daily_rollup"))
    if rollup is None:
        return []
    entries = []
    for line in find_all(
        rollup, by_class("blotter_daily_rollup_line")
    ):
        avatar_holder = find_first(
            line, by_class("blotter_rollup_avatar")
        )
        avatar_data = avatar_assets(avatar_holder)
        avatar = avatar_data["avatar"]
        status = "offline"
        status_node = find_first(
            line, by_class("blotter_playerAvatarSmall")
        )
        if status_node is not None:
            for candidate in ("in-game", "online", "offline"):
                if status_node.has_class(candidate):
                    status = candidate
                    break

        text_node = None
        for child in line.children:
            if isinstance(child, Node) and child.tag == "span":
                text_node = child
                break
        if text_node is None:
            text_node = line
        segments = rich_segments(text_node)
        if not segments:
            continue
        author = next(
            (segment["text"].strip() for segment in segments if segment["strong"]),
            "Teman Steam",
        )

        achievements = []
        for img in find_all(line, by_tag("img")):
            if avatar_holder is not None and img in list(iter_nodes(avatar_holder)):
                continue
            if inside_avatar_frame(img):
                continue
            src = img_candidate(img)
            if not src or src in avatar_data.values():
                continue
            title = clean_space(img.attrs.get("title", ""))
            achievements.append({"src": src, "title": title[:240]})
        profile_url = find_profile_url(avatar_holder, author) or next(
            (
                segment.get("profileUrl", "")
                for segment in segments
                if segment.get("profileUrl")
            ),
            "",
        )
        entries.append(
            {
                "author": author[:120],
                **avatar_data,
                "profileUrl": profile_url,
                "status": status,
                "segments": segments,
                "achievements": achievements[:12],
            }
        )
    return entries[:40]


def parse_comments(block):
    comments = []
    for comment in find_all(block, by_class("commentthread_comment")):
        author_node = find_first(
            comment, by_class("commentthread_author_link")
        )
        text_node = find_first(
            comment, by_class("commentthread_comment_text")
        )
        time_nodes = find_all(
            comment, by_class("commentthread_comment_timestamp")
        )
        time_text = ""
        for tn in time_nodes:
            t = node_text(tn)
            if t:
                time_text = t
        avatar_node = find_first(
            comment, by_class("commentthread_comment_avatar")
        )
        comment_author = node_text(author_node) if author_node else ""
        comment_id = ""
        id_match = re.fullmatch(r"comment_(\d+)", comment.attrs.get("id", ""))
        if id_match:
            comment_id = id_match.group(1)
        delete_comment = None
        for node in find_all(comment, by_tag("a")):
            target = " ".join(
                str(node.attrs.get(name, "")) for name in ("href", "onclick")
            )
            delete_match = re.search(
                r"CCommentThread\.DeleteComment\(\s*'([A-Za-z0-9_]+)'\s*,\s*'(\d+)'\s*\)",
                target,
            )
            if delete_match:
                delete_comment = {
                    "thread": delete_match.group(1),
                    "id": delete_match.group(2),
                }
                comment_id = comment_id or delete_match.group(2)
                break
        comment_emoticons = []
        comment_text = (
            node_text(
                text_node,
                preserve_blank_lines=True,
                emoticons=comment_emoticons,
            )[:1000]
            if text_node
            else ""
        )
        comments.append(
            {
                "id": comment_id,
                "author": comment_author,
                **avatar_assets(avatar_node),
                "profileUrl": find_profile_url(author_node, comment_author)
                or find_profile_url(avatar_node, comment_author),
                "time": time_text,
                "text": comment_text,
                "emoticons": comment_emoticons,
                "deleteComment": delete_comment,
            }
        )
    return comments[:10]


def parse_vote_count(text):
    """Ambil angka voters dari teks Steam Indonesia atau Inggris."""
    value = clean_space(text)
    if not value:
        return None
    lowered = value.lower()
    if lowered.startswith(("belum ada", "no one", "nobody")):
        return 0
    match = re.match(r"([0-9][0-9.,]*)", value)
    if not match:
        return None
    digits = re.sub(r"[^0-9]", "", match.group(1))
    return int(digits) if digits else None


GENERIC_VOTERS_RE = re.compile(
    r"^(?:"
    r"[0-9][0-9.,]*\s+(?:orang\s+lainnya|orang)\s+menyukai\s+ini"
    r"|[0-9][0-9.,]*\s+orang\s+memberi\s+rate\s+up"
    r"|[0-9][0-9.,]*\s+(?:other\s+people|people|others)\s+"
    r"(?:rated\s+this\s+up|like\s+this)"
    r"|[0-9][0-9.,]*\s+(?:suka|like|likes)"
    r")\.?$",
    re.I,
)


def is_generic_voters_text(text):
    value = clean_space(text)
    return bool(GENERIC_VOTERS_RE.fullmatch(value))


def clean_group_announcement_body(body):
    """Buang ekor widget Rate up Steam tanpa meratakan paragraf caption."""
    lines = [line.strip() for line in (body or "").splitlines()]

    def trim_blank_tail():
        while lines and not lines[-1]:
            lines.pop()

    def previous_nonblank(index):
        index -= 1
        while index >= 0 and not lines[index]:
            index -= 1
        return index

    trim_blank_tail()
    while lines:
        last = lines[-1]
        if is_generic_voters_text(last):
            lines.pop()
            trim_blank_tail()
            continue
        if re.fullmatch(r"(?:rate\s+up|suka|like|likes)\.?", last, re.I):
            previous = previous_nonblank(len(lines) - 1)
            if previous >= 0 and re.fullmatch(r"[0-9][0-9.,]*", lines[previous]):
                del lines[previous:]
                trim_blank_tail()
                continue
        break
    return normalize_text_lines("\n".join(lines), preserve_blank_lines=True)


def announcement_voters_text(body):
    """Ambil teks kecil voters dari ekor widget announcement."""
    for line in reversed((body or "").splitlines()):
        value = line.strip()
        if value and is_generic_voters_text(value):
            return value
        if value and not re.fullmatch(
            r"(?:[0-9][0-9.,]*|rate\s+up|suka|like|likes)\.?",
            value,
            re.I,
        ):
            break
    return ""


def parse_block(block, index):
    author_block = find_first(block, by_class("blotter_author_block"))
    author = ""
    avatar = ""
    avatar_data = {"avatar": ""}
    profile_url = ""
    headline = ""
    is_group_announcement = False
    daily = parse_daily_rollup(block)
    if author_block is not None:
        avatar_holder = find_first(
            author_block, by_class("blotter_avatar_holder")
        )
        avatar_data = avatar_assets(avatar_holder)
        avatar = avatar_data["avatar"]
        headline = node_text(author_block)
        links = find_all(author_block, lambda n: n.tag == "a" and node_text(n))
        if links:
            author = node_text(links[0])
        profile_url = find_profile_url(avatar_holder, author) or find_profile_url(
            author_block, author
        )
    if not headline:
        group_header = find_first(
            block, by_class("blotter_group_announcement_header_text")
        )
        if group_header is not None:
            is_group_announcement = True
            headline = node_text(group_header)
            author = headline.split("\n")[0][:120]
            # Avatar grup hanya boleh diambil dari header pengumuman.
            # Memindai seluruh blok akan menemukan avatar akun sendiri
            # pada kotak komentar lebih dulu lewat source reduced motion.
            group_avatar_holder = find_first(
                block, by_class("blotter_group_container")
            )
            avatar_data = avatar_assets(group_avatar_holder)
            avatar = avatar_data["avatar"]
            if not avatar and group_header.parent is not None:
                avatar_data = avatar_assets(group_header.parent)
                avatar = avatar_data["avatar"]
            profile_url = (
                find_profile_url(group_avatar_holder, author)
                or find_profile_url(group_header, author)
                or find_profile_url(group_header.parent, author)
            )
    if daily and not headline:
        headline = "Aktivitas harian"
        author = "Aktivitas harian"
        avatar_data = {
            key: daily[0][key]
            for key in ("avatar", "avatarAnimated", "avatarFrame", "avatarFrameStatic")
            if daily[0].get(key)
        }
        avatar = avatar_data.get("avatar", "")

    workshop_item = find_first(
        block, by_class("blotter_workshopitem")
    )
    published_item = parse_published_item(block, headline)
    is_artwork = bool(
        (published_item and published_item["kind"] == "artwork")
        or (
            not published_item
            and workshop_item is not None
            and workshop_item.has_class("artwork")
        )
    )
    title_node = find_first(
        block, by_class("blotter_workshopitem_title")
    )
    description_node = find_first(
        block, by_class("blotter_workshopitem_description")
    )
    item_title = node_text(title_node)[:600] if title_node else ""
    description_emoticons = []
    item_description = (
        node_text(
            description_node,
            preserve_blank_lines=True,
            emoticons=description_emoticons,
        )[:3000]
        if description_node
        else ""
    )
    if published_item:
        item_title = published_item["title"] or item_title
        item_description = published_item["description"] or item_description

    image_entries = []

    def holder_appid(holder, src):
        cur = holder
        while cur is not None:
            if cur.tag == "a":
                appid = appid_from_href(cur.attrs.get("href", ""))
                if appid:
                    return appid
            cur = cur.parent
        link = find_first(holder, by_tag("a"))
        if link is not None:
            appid = appid_from_href(link.attrs.get("href", ""))
            if appid:
                return appid
        return appid_from_image(src)

    if published_item and published_item["thumbnail"]:
        image_entries.append(
            (
                published_item["thumbnail"],
                published_item["kind"],
                published_item["gameAppid"],
            )
        )
    for cls, kind in (
        ("blotter_workshopitem_preview", "artwork" if is_artwork else "workshop"),
        ("blotter_gamepurchase_logo", "game"),
        ("blotter_screenshot_image", "screenshot"),
        ("blotter_group_container", "group"),
    ):
        for holder in find_all(block, lambda n, c=cls: n.has_class(c)):
            src = img_src(holder)
            if src and src not in avatar_data.values() and src not in [e[0] for e in image_entries]:
                image_entries.append((src, kind, holder_appid(holder, src)))
    if not image_entries:
        for img in find_all(block, by_tag("img")):
            if inside_avatar_frame(img):
                continue
            src = img_candidate(img)
            if src and "capsule" in src and src not in [e[0] for e in image_entries]:
                image_entries.append((src, "game", holder_appid(img, src)))

    body_parts = []
    body_nodes = []
    body_emoticons = []
    for cls in (
        "blotter_gamepurchase_details",
        "blotter_gamepurchase_text",
        "blotter_screenshot_title",
        "apphub_CardTextContent",
        "blotter_statuspost_text",
        "blotter_group_announcement_content",
        "responsive_body_text",
    ):
        for node in find_all(block, lambda n, c=cls: n.has_class(c)):
            if find_first(node, by_class("commentthread_comment")):
                continue
            text = node_text(
                node,
                skip_classes=("blotter_voters_names", "found_helpful"),
                preserve_blank_lines=True,
                emoticons=body_emoticons,
            )
            if text and text not in body_parts and text != headline:
                body_parts.append(text)
                body_nodes.append(node)
    body = "\n".join(body_parts)[:3000]
    announcement_voters = ""
    if is_group_announcement:
        announcement_voters = announcement_voters_text(body)
        body = clean_group_announcement_body(body)
    if workshop_item is not None or published_item:
        # Judul artwork dirender terpisah dan tebal di frontend.
        # Badan kartu cukup deskripsinya supaya judul tidak tampil dua kali.
        body = item_description
        body_nodes = [description_node] if description_node is not None else []
        body_emoticons = list(
            (published_item or {}).get("emoticons") or description_emoticons
        )
    body_links = parse_body_links(body_nodes)

    voters_node = find_first(block, by_class("blotter_voters_names"))
    voters = node_text(voters_node) if voters_node else ""
    helpful_node = find_first(block, by_class("found_helpful"))
    helpful_text = node_text(helpful_node) if helpful_node else ""
    if not voters and helpful_text:
        voters = helpful_text
    if not voters and announcement_voters:
        voters = announcement_voters

    vote_action = None
    for node in find_all(block, lambda n: "onclick" in n.attrs):
        onclick = node.attrs.get("onclick", "")
        voted = node.has_class("active") or node.has_class("btn_active")
        m = re.search(r"VoteUpCommentThread\('([A-Za-z0-9_]+)'\)", onclick)
        if m:
            vote_action = {"kind": "thread", "id": m.group(1), "voted": voted}
            break
        m = re.search(r"VoteUp\((\d+)\)", onclick)
        if m:
            vote_action = {
                "kind": "publishedfile",
                "id": m.group(1),
                "voted": voted,
            }
            break
        m = re.search(
            r"RateAnnouncement\(\s*'([^']+)',\s*'(\d+)',\s*true,\s*(\d+)\s*\)", onclick
        )
        if m and urlparse(m.group(1)).hostname == "steamcommunity.com":
            vote_action = {
                "kind": "announcement",
                "url": m.group(1),
                "id": m.group(2),
                "clan": m.group(3),
                "voted": voted,
            }
            break
        m = re.search(r"UserReviewVoteUp\(\s*\d+,\s*'[^']*',\s*'(\d+)'\s*\)", onclick)
        if m:
            vote_action = {"kind": "review", "id": m.group(1), "voted": voted}
            break

    delete_status = None
    for node in find_all(block, lambda n: "onclick" in n.attrs):
        onclick = node.attrs.get("onclick", "")
        m = re.search(
            r"Blotter_DeletePostedStatus\(\s*'(\d+)'\s*,\s*'[^']+'\s*,\s*'([^']+)'\s*\)",
            onclick,
        )
        if not m:
            continue
        parsed_url = urlparse(m.group(2))
        if (
            parsed_url.scheme == "https"
            and parsed_url.hostname == "steamcommunity.com"
            and re.fullmatch(
                r"/(id/[^/]+|profiles/\d+)/ajaxdeleteuserstatus/",
                parsed_url.path,
            )
        ):
            delete_status = {"postid": m.group(1), "url": m.group(2)}
        break

    vote_count = None
    announcement_count = find_first(
        block,
        lambda n: n.attrs.get("id", "").startswith("VotesUpCount_")
        and not n.attrs.get("id", "").startswith("VotesUpCountContainer_"),
    )
    if announcement_count is not None:
        vote_count = parse_vote_count(node_text(announcement_count))
    if vote_count is None:
        vote_count = parse_vote_count(voters)
    if vote_count is None and vote_action:
        vote_count = 0
    # Blok besar Rate up dibuang dari caption. Teks kecil voters tetap
    # dirender frontend tepat di atas tombol Rate kecil.
    thread = None
    for node in find_all(block, lambda n: n.attrs.get("id", "").endswith("_area")):
        tid = node.attrs["id"]
        m = re.match(r"commentthread_(.+)_area$", tid)
        if m:
            thread = m.group(1)
            break

    comment_count = 0
    count_node = find_first(
        block, lambda n: n.attrs.get("id", "").endswith("_totalcount")
    )
    if count_node is not None:
        try:
            comment_count = int(node_text(count_node) or 0)
        except ValueError:
            comment_count = 0

    games = [] if daily else parse_game_refs(block)
    if published_item and published_item["gameAppid"]:
        known = {game["appid"] for game in games}
        if published_item["gameAppid"] not in known:
            games.append(
                {
                    "appid": published_item["gameAppid"],
                    "name": published_item["gameName"],
                }
            )
        elif published_item["gameName"]:
            for game in games:
                if game["appid"] == published_item["gameAppid"] and not game["name"]:
                    game["name"] = published_item["gameName"]
    images = [entry[0] for entry in image_entries]
    image_kinds = [entry[1] for entry in image_entries]
    image_appids = [entry[2] for entry in image_entries]
    return {
        "key": f"{index}-{thread or (vote_action or {}).get('id', '')}-{headline[:40]}",
        "author": author[:120],
        **avatar_data,
        "profileUrl": profile_url,
        "headline": headline[:600],
        "title": item_title,
        "artwork": is_artwork,
        "screenshot": "screenshot" in image_kinds,
        "favorite": bool(published_item and published_item["favorite"]),
        "publishedItem": published_item,
        "body": body,
        "links": body_links,
        "emoticons": body_emoticons[:40],
        "images": images[:4],
        "imageKinds": image_kinds[:4],
        "imageAppids": image_appids[:4],
        "games": games,
        "voters": voters[:300],
        "voteCount": vote_count,
        "vote": vote_action,
        "deleteStatus": delete_status,
        "thread": thread,
        "commentCount": comment_count,
        "comments": parse_comments(block),
        "daily": daily,
    }


def parse_blotter(blotter_html):
    parser = DOMParser()
    parser.feed(blotter_html or "")
    blocks = find_all(parser.root, by_class("blotter_block"))
    items = []
    for i, block in enumerate(blocks):
        item = parse_block(block, i)
        if item["headline"] or item["body"] or item["title"] or item["publishedItem"]:
            items.append(item)
    return items


FEED_JS = """
(async () => {
  const start = %START%;
  const lang = %LANG%;
  let url = '/my/ajaxgetusernews/?l=' + encodeURIComponent(lang);
  if (start) url += '&start=' + encodeURIComponent(start);
  const r = await fetch(url, {credentials:'include', headers:{'X-Requested-With':'XMLHttpRequest'}});
  const t = await r.text();
  let j = null;
  try { j = JSON.parse(t); } catch (e) {}
  if (!j || !j.success) return JSON.stringify({ok:false, status:r.status, href:location.href});
  let next = null;
  if (j.next_request) {
    const m = String(j.next_request).match(/[?&]start=(\\d+)/);
    if (m) next = m[1];
  }
  const apps = [];
  document.querySelectorAll('[id^="blotter_appselect_app_option_"]').forEach(el => {
    const appid = el.id.replace('blotter_appselect_app_option_','');
    const name = (el.textContent || '').trim();
    if (appid && name) apps.push({appid, name});
  });
  const profileBlock = document.querySelector('.profile_link_block');
  const ownerHolder = (profileBlock && profileBlock.querySelector('.blotter_avatar_holder')) ||
    document.querySelector('.blotter_poststatus_avatar') || profileBlock;
  const firstSrcset = value => String(value || '').split(',')[0].trim().split(/\\s+/)[0] || '';
  const pictureValues = frame => {
    const reduced = [];
    const normal = [];
    if (!ownerHolder) return {reduced, normal};
    ownerHolder.querySelectorAll('source').forEach(source => {
      if (!!source.closest('.profile_avatar_frame') !== frame) return;
      const value = firstSrcset(source.getAttribute('srcset'));
      if (!value) return;
      if ((source.media || '').includes('prefers-reduced-motion')) reduced.push(value);
      else normal.push(value);
    });
    return {reduced, normal};
  };
  const avatarPictures = pictureValues(false);
  const framePictures = pictureValues(true);
  const avatarImgs = ownerHolder ? [...ownerHolder.querySelectorAll('img')].filter(img => !img.closest('.profile_avatar_frame')) : [];
  const frameImgs = ownerHolder ? [...ownerHolder.querySelectorAll('.profile_avatar_frame img')] : [];
  const imgValues = imgs => imgs.flatMap(img => [firstSrcset(img.getAttribute('srcset')), img.getAttribute('src') || '']).filter(Boolean);
  const ownerAvatar = avatarPictures.reduced[0] || imgValues(avatarImgs).find(value => /\\.(jpg|jpeg)(?:[?#]|$)/i.test(value)) || imgValues(avatarImgs)[0] || '';
  const ownerAvatarAnimated = [...avatarPictures.normal, ...imgValues(avatarImgs)].find(value => value !== ownerAvatar && /\\.(gif|png|webp)(?:[?#]|$)/i.test(value)) || '';
  const ownerAvatarFrame = framePictures.normal[0] || imgValues(frameImgs)[0] || '';
  const ownerAvatarFrameStatic = framePictures.reduced.find(value => value !== ownerAvatarFrame) || '';
  const ownerName = profileBlock ? (profileBlock.innerText || '').trim().split(String.fromCharCode(10))[0].trim() : '';
  const ownerProfileLink = profileBlock ? profileBlock.querySelector('a[href]') : (avatarImgs[0] ? avatarImgs[0].closest('a[href]') : null);
  const ownerProfileUrl = ownerProfileLink ? ownerProfileLink.href : '';
  return JSON.stringify({ok:true, html:j.blotter_html || '', next, apps:apps.slice(0,60), ownerAvatar, ownerAvatarAnimated, ownerAvatarFrame, ownerAvatarFrameStatic, ownerName, ownerProfileUrl});
})()
"""

ACTION_JS = """
(async () => {
  const action = %ACTION%;
  const sid = (typeof g_sessionID !== 'undefined') ? g_sessionID : '';
  const post = async (url, params) => {
    const r = await fetch(url, {method:'POST', credentials:'include',
      headers:{'X-Requested-With':'XMLHttpRequest','Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'},
      body:new URLSearchParams(params).toString()});
    const t = await r.text();
    let j = null;
    try { j = JSON.parse(t); } catch (e) {}
    return {status:r.status, json:j, text:t.slice(0,300)};
  };
  const code = res => res.json && Object.prototype.hasOwnProperty.call(res.json, 'success')
    ? res.json.success : null;
  const strictOk = res => res.status === 200 && (code(res) === true || code(res) === 1);
  const message = res => res.json && (res.json.message || res.json.error)
    ? String(res.json.message || res.json.error).slice(0,300) : '';
  const total = res => res.json && typeof res.json.total_count === 'number'
    ? res.json.total_count : null;
  const threadPath = (value, verb) => {
    const parts = value.split('_');
    return '/comment/' + parts[0] + '/' + verb + '/' + parts[1] + '/' +
      parts.slice(2).join('_') + '/';
  };
  const voteResult = (res, ok, extra = {}) => JSON.stringify(
    {ok, status:res.status, voted:action.voted, ...extra});
  const actionResult = (res, extra = {}) => JSON.stringify(
    {ok:strictOk(res), status:res.status, successCode:code(res),
     message:message(res), ...extra});
  try {
    if (action.kind === 'vote_thread') {
      const res = await post(threadPath(action.id, 'voteup'),
        {sessionid:sid, vote:action.voted ? '1' : '0', count:'6', newestfirstpagination:'true'});
      return voteResult(res, res.status === 200 && !!(res.json && res.json.success), {
        upvotes:res.json && typeof res.json.upvotes === 'number' ? res.json.upvotes : null,
        voters:res.json && typeof res.json.votetext === 'string' ? res.json.votetext : null,
      });
    }
    if (action.kind === 'vote_publishedfile') {
      const res = await post(action.voted ? '/sharedfiles/voteup' : '/sharedfiles/votedown',
        {sessionid:sid, id:action.id});
      return voteResult(res, strictOk(res));
    }
    if (action.kind === 'vote_announcement') {
      const res = await post(action.url + action.id,
        {sessionid:sid, voteup:String(action.voted), clanid:action.clan});
      return voteResult(res, res.status === 200 &&
        (!res.json || code(res) === 1 || code(res) === true));
    }
    if (action.kind === 'vote_review') {
      const res = await post('/userreviews/rate/' + action.id,
        {sessionid:sid, rateup:String(action.voted)});
      return voteResult(res, strictOk(res));
    }
    if (action.kind === 'comment') {
      const res = await post(threadPath(action.thread, 'post'),
        {sessionid:sid, comment:action.text, count:'6', newestfirstpagination:'true', feature2:'-1'});
      return actionResult(res, {
        html:strictOk(res) && res.json ? String(res.json.comments_html || '').slice(0, 500000) : '',
        totalCount:total(res),
      });
    }
    if (action.kind === 'delete_comment') {
      const res = await post(threadPath(action.thread, 'delete'),
        {sessionid:sid, gidcomment:String(action.id), start:'0', count:'6',
         newestfirstpagination:'true', feature2:'-1'});
      return actionResult(res, {totalCount:total(res)});
    }
    if (action.kind === 'delete_status') {
      const res = await post(action.url, {sessionid:sid, postid:String(action.postid)});
      return actionResult(res);
    }
    if (action.kind === 'status') {
      const candidates = [];
      const profileBlock = document.querySelector('.profile_link_block');
      if (profileBlock) {
        profileBlock.querySelectorAll('a[href]').forEach(link => candidates.push(link.href));
      }
      document.querySelectorAll('.blotter_poststatus_avatar a[href]')
        .forEach(link => candidates.push(link.href));
      candidates.push(location.href);
      let endpoint = '';
      for (const candidate of candidates) {
        try {
          const url = new URL(candidate, location.href);
          if (url.origin !== 'https://steamcommunity.com') continue;
          const match = url.pathname.match(/^\\/(id\\/[^/]+|profiles\\/\\d+)(?:\\/home)?\\/?$/);
          if (match) {
            endpoint = '/' + match[1] + '/ajaxpostuserstatus/';
            break;
          }
        } catch (e) {}
      }
      if (!endpoint) {
        return JSON.stringify({ok:false, status:0, successCode:null,
          message:'Profil Steam untuk post status belum ditemukan'});
      }
      const res = await post(endpoint,
        {sessionid:sid, status_text:action.text, appid:String(action.appid || 0)});
      const html = res.json
        ? String(res.json.blotter_html || res.json.html || res.json.status_html || res.json.post_html || '')
        : '';
      return actionResult(res, {html:strictOk(res) ? html.slice(0, 500000) : ''});
    }
    return JSON.stringify({ok:false, message:'aksi tidak dikenal'});
  } catch (e) {
    return JSON.stringify({ok:false, message:String(e).slice(0,200)});
  }
})()
"""


_AVATAR_CACHE = {}


def curl_avatar_data_uri(url):
    """Fallback curl sistem bila Python Decky gagal SSL atau DNS."""
    if not safe_image(url):
        return url
    try:
        proc = curl_bytes(url, 262144, "https://steamcommunity.com/")
        data = proc.stdout
        if proc.returncode != 0 or not 0 < len(data) <= 262144:
            decky.logger.warning(
                "Avatar curl gagal untuk %s, kode %s",
                urlparse(url).hostname,
                proc.returncode,
            )
            return url
        if data.startswith(b"\xff\xd8\xff"):
            content_type = "image/jpeg"
        elif data.startswith(b"\x89PNG\r\n\x1a\n"):
            content_type = "image/png"
        elif data.startswith((b"GIF87a", b"GIF89a")):
            content_type = "image/gif"
        elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
            content_type = "image/webp"
        else:
            return url
        return f"data:{content_type};base64," + base64.b64encode(data).decode()
    except Exception as exc:
        decky.logger.warning(
            "Avatar curl gagal untuk %s, %s",
            urlparse(url).hostname,
            type(exc).__name__,
        )
        return url


def avatar_data_uri(url):
    """Unduh avatar kecil dari CDN Steam dan kirim sebagai data URI.

    Panel Decky tidak selalu memuat gambar avatar CDN dengan andal,
    sedangkan capsule game tampil. Data URI menghilangkan ketergantungan
    pada CSP, referrer, dan format animasi. Tidak ada cookie atau token
    yang dikirim, hanya GET publik ke host gambar Steam yang diizinkan.
    """
    if not url or url.startswith("data:"):
        return url
    if url in _AVATAR_CACHE:
        return _AVATAR_CACHE[url]
    result = url
    if safe_image(url):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Referer": "https://steamcommunity.com/",
                },
            )
            with urllib.request.urlopen(request, timeout=10) as response:
                content_type = response.headers.get_content_type()
                data = response.read(262145)
            if content_type in (
                "image/jpeg",
                "image/png",
                "image/gif",
                "image/webp",
            ) and 0 < len(data) <= 262144:
                result = (
                    f"data:{content_type};base64,"
                    + base64.b64encode(data).decode()
                )
            else:
                decky.logger.warning(
                    "Avatar data URI ditolak untuk %s, tipe %s ukuran %s",
                    urlparse(url).hostname,
                    content_type,
                    len(data),
                )
        except Exception as exc:
            decky.logger.warning(
                "Avatar data URI gagal untuk %s, %s, %s",
                urlparse(url).hostname,
                type(exc).__name__,
                str(getattr(exc, "reason", exc))[:160],
            )
            result = curl_avatar_data_uri(url)
    if len(_AVATAR_CACHE) > 200:
        _AVATAR_CACHE.clear()
    _AVATAR_CACHE[url] = result
    return result


async def inline_avatars(items):
    slots = []
    for item in items:
        slots.append((item, "avatar"))
        slots.extend((comment, "avatar") for comment in item.get("comments", []))
        for entry in item.get("daily", []):
            slots.append((entry, "avatar"))
            slots.extend(
                (achievement, "src") for achievement in entry.get("achievements", [])
            )
    urls = [owner.get(key) for owner, key in slots if owner.get(key)]
    unique = list(dict.fromkeys(urls))
    if not unique:
        return items
    converted = await asyncio.gather(
        *(asyncio.to_thread(avatar_data_uri, url) for url in unique)
    )
    mapping = dict(zip(unique, converted))
    for owner, key in slots:
        if owner.get(key) in mapping:
            owner[key] = mapping[owner[key]]
    return items


def clean_action_message(value):
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    return clean_space(html_lib.unescape(text), 300)


def steam_language(language):
    return "indonesian" if language == "id" else "english"


def read_pattern(path, pattern, limit=-1, flags=0):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            match = re.search(pattern, fh.read(limit), flags)
        return match.group(1) if match else ""
    except Exception:
        return ""


def system_language():
    """Bahasa sistem SteamOS atau Steam, dibatasi Indonesia dan English."""
    candidates = [
        read_pattern(
            os.path.expanduser(path), r'"Language"\s+"([A-Za-z_]+)"', 262144, re.I
        )
        for path in (
            "~/.steam/registry.vdf",
            "~/.local/share/Steam/registry.vdf",
            "~/.local/share/Steam/config/config.vdf",
        )
    ]
    candidates.extend(
        os.environ.get(name, "") for name in ("LANGUAGE", "LC_ALL", "LANG")
    )
    locale = read_pattern("/etc/locale.conf", r"^LANG=([^\s]+)", flags=re.M)
    if locale:
        candidates.append(locale.strip("\"'"))
    for candidate in candidates:
        value = str(candidate or "").strip().lower().replace("-", "_")
        if value.startswith(("indonesian", "id_", "id.", "in_", "in.")) or value in (
            "id",
            "in",
        ):
            return "id"
        if value.startswith(("english", "en_", "en.")) or value == "en":
            return "en"
    return "en"


_APP_ICON_CACHE = {}


def _fetch_app_icons(appids, language="id"):
    """Ambil community icon persegi resmi Steam untuk daftar appid.

    Endpoint publik IStoreBrowseService tidak memakai kunci, cookie, token,
    atau sesi akun. Nilai community_icon adalah hash ikon 184 kali 184.
    Kegagalan jaringan tidak menggagalkan feed, frontend memakai capsule
    yang dicrop persegi sebagai cadangan.
    """
    wanted = []
    for appid in appids:
        value = str(appid or "")
        if value.isdigit() and value not in wanted and value not in _APP_ICON_CACHE:
            wanted.append(value)
    if wanted:
        payload = {
            "ids": [{"appid": int(appid)} for appid in wanted[:60]],
            "context": {
                "language": steam_language(language),
                "country_code": "ID",
            },
            "data_request": {"include_assets": True},
        }
        params = urlencode(
            {"input_json": json.dumps(payload, separators=(",", ":"))}
        )
        url = f"https://api.steampowered.com/IStoreBrowseService/GetItems/v1/?{params}"
        raw = fetch_bytes(
            url, 1048576,
            {"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
            "Ikon persegi Steam gagal lewat urllib, %s, memakai curl",
        )
        found = {}
        if 0 < len(raw) <= 1048576:
            try:
                data = json.loads(raw.decode("utf-8", "replace"))
                items = (
                    data.get("response", {}).get("store_items", [])
                    if isinstance(data, dict)
                    else []
                )
                for item in items if isinstance(items, list) else []:
                    if not isinstance(item, dict):
                        continue
                    appid = str(item.get("appid") or item.get("id") or "")
                    assets = item.get("assets")
                    icon_hash = (
                        str(assets.get("community_icon") or "")
                        if isinstance(assets, dict)
                        else ""
                    )
                    if appid.isdigit() and re.fullmatch(r"[0-9a-f]{40}", icon_hash):
                        found[appid] = (
                            "https://cdn.cloudflare.steamstatic.com/"
                            f"steamcommunity/public/images/apps/{appid}/{icon_hash}.jpg"
                        )
            except Exception as exc:
                decky.logger.warning(
                    "Respons ikon persegi Steam tidak terbaca, %s",
                    type(exc).__name__,
                )
        for appid in wanted:
            _APP_ICON_CACHE[appid] = found.get(appid, "")
    return {str(appid): _APP_ICON_CACHE.get(str(appid), "") for appid in appids}


def clean_tag_apps(apps, limit, id_key="appid", source=None):
    clean = []
    seen = set()
    for app in apps if isinstance(apps, list) else []:
        if not isinstance(app, dict):
            continue
        appid = str(app.get(id_key) or "")
        name = clean_space(app.get("name"), 160)
        if not appid.isdigit() or not name or appid in seen:
            continue
        seen.add(appid)
        entry = {"appid": appid, "name": name}
        entry_source = source or app.get("source")
        if entry_source:
            entry["source"] = str(entry_source)[:40]
        clean.append(entry)
        if len(clean) >= limit:
            break
    return clean


async def enrich_tag_apps(apps, language="id"):
    clean = clean_tag_apps(apps, 60)
    if clean:
        icons = await asyncio.to_thread(
            _fetch_app_icons, [app["appid"] for app in clean], language
        )
        for app in clean:
            if icons.get(app["appid"]):
                app["iconUrl"] = icons[app["appid"]]
    return clean


class Plugin:
    def __init__(self):
        self._analog_tokens = set()
        self._analog_task = None
        self._update_lock = asyncio.Lock()
        self._updater = None

    def _plugin_dir(self):
        return getattr(decky, "DECKY_PLUGIN_DIR", "") or os.path.dirname(
            os.path.abspath(__file__)
        )

    def _runtime_dir(self):
        return getattr(decky, "DECKY_PLUGIN_RUNTIME_DIR", "") or os.path.join(
            os.path.expanduser("~"), "homebrew", "data", "Friend Activity"
        )

    def _current_version(self):
        version = str(getattr(decky, "DECKY_PLUGIN_VERSION", "") or "")
        if updater.parse_version(version):
            return updater.version_text(version)
        try:
            with open(
                os.path.join(self._plugin_dir(), "package.json"),
                encoding="utf-8",
            ) as handle:
                version = json.load(handle).get("version", "")
            return updater.version_text(version)
        except Exception:
            return PLUGIN_VERSION

    def _get_updater(self):
        if self._updater is None:
            self._updater = updater.Updater(
                self._current_version(),
                self._plugin_dir(),
                os.path.dirname(self._settings_path()),
                self._runtime_dir(),
                logger=decky.logger,
            )
        return self._updater

    async def get_update_status(self, force=False):
        async with self._update_lock:
            return await asyncio.to_thread(
                self._get_updater().check, bool(force)
            )

    async def prepare_update(self, expected_version=""):
        async with self._update_lock:
            try:
                return await asyncio.to_thread(
                    self._get_updater().prepare, str(expected_version or "")
                )
            except Exception as exc:
                decky.logger.warning(
                    "Friend Activity prepare update gagal %s", type(exc).__name__
                )
                return {"ok": False, "error": str(exc)[:300]}

    async def discard_staged_update(self):
        async with self._update_lock:
            return await asyncio.to_thread(self._get_updater().discard)

    async def mark_update_boot_ok(self, version=""):
        async with self._update_lock:
            return await asyncio.to_thread(
                self._get_updater().mark_boot_ok, str(version or "")
            )

    @staticmethod
    def _close_fd(fd):
        try:
            os.close(fd)
        except Exception:
            pass

    async def _cancel_analog_task(self):
        task = self._analog_task
        self._analog_task = None
        if task:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    @staticmethod
    def _analog_devices():
        devices = []
        for path in sorted(glob.glob("/dev/input/js*")):
            name_path = "/sys/class/input/" + os.path.basename(path) + "/device/name"
            try:
                with open(name_path, encoding="utf-8", errors="replace") as fh:
                    name = fh.read().strip()
            except Exception:
                continue
            lowered = name.lower()
            if any(word in lowered for word in ("mouse", "keyboard", "touchpad")):
                continue
            if not any(
                word in lowered
                for word in ("x-box", "xbox", "gamepad", "controller", "dualsense", "dualshock")
            ):
                continue
            if os.access(path, os.R_OK):
                devices.append(path)
        return devices

    async def _analog_loop(self):
        handles = {}
        states = {}
        last_emit = 0.0
        last_payload = None
        last_scan = 0.0
        try:
            while self._analog_tokens:
                now = time.monotonic()
                if now - last_scan >= 2.0:
                    last_scan = now
                    wanted = set(self._analog_devices())
                    for path in list(handles):
                        if path not in wanted:
                            self._close_fd(handles.pop(path))
                            states.pop(path, None)
                    for path in wanted:
                        if path not in handles:
                            try:
                                handles[path] = os.open(
                                    path, os.O_RDONLY | os.O_NONBLOCK
                                )
                                states[path] = {0: 0.0, 1: 0.0, 3: 0.0, 4: 0.0}
                            except Exception:
                                pass
                changed = False
                for path, fd in list(handles.items()):
                    try:
                        while True:
                            data = os.read(fd, 4096)
                            if not data:
                                break
                            for offset in range(0, len(data) - 7, 8):
                                _stamp, value, kind, number = struct.unpack(
                                    "<IhBB", data[offset : offset + 8]
                                )
                                if kind & 0x7F == 0x02 and number in states[path]:
                                    states[path][number] = max(
                                        -1.0, min(1.0, value / 32767.0)
                                    )
                                    changed = True
                    except BlockingIOError:
                        pass
                    except Exception:
                        self._close_fd(fd)
                        handles.pop(path, None)
                        states.pop(path, None)
                        changed = True
                if changed or (last_payload and any(last_payload.values())):
                    def dominant(axis):
                        values = [state.get(axis, 0.0) for state in states.values()]
                        return max(values, key=abs) if values else 0.0

                    payload = {
                        "leftX": dominant(0),
                        "leftY": dominant(1),
                        "rightX": dominant(3),
                        "rightY": dominant(4),
                    }
                    if payload != last_payload and now - last_emit >= 0.016:
                        last_payload = payload
                        last_emit = now
                        await decky.emit("friend-activity-analog", payload)
                await asyncio.sleep(0.008 if handles else 0.25)
        finally:
            for fd in handles.values():
                self._close_fd(fd)
            try:
                await decky.emit(
                    "friend-activity-analog",
                    {"leftX": 0.0, "leftY": 0.0, "rightX": 0.0, "rightY": 0.0},
                )
            except Exception:
                pass

    async def set_analog_scroll_active(self, token="decky", active=False):
        token = str(token or "decky")
        if token not in ("qam", "decky"):
            token = "decky"
        if active:
            self._analog_tokens.add(token)
            if not self._analog_task or self._analog_task.done():
                self._analog_task = asyncio.create_task(self._analog_loop())
        else:
            self._analog_tokens.discard(token)
            if not self._analog_tokens:
                await self._cancel_analog_task()
        return {"ok": True, "active": bool(self._analog_tokens)}

    async def _eval_in_community(self, expr, timeout=35):
        def work():
            target = find_community_target()
            if target is None:
                return None
            cdp = CDP(target["webSocketDebuggerUrl"])
            try:
                return cdp.evaluate(expr, timeout=timeout)
            finally:
                cdp.close()

        return await asyncio.to_thread(work)

    def _settings_path(self):
        folder = getattr(decky, "DECKY_PLUGIN_SETTINGS_DIR", "") or os.path.join(
            os.path.expanduser("~"), "homebrew", "settings", "Friend Activity"
        )
        return os.path.join(folder, "settings.json")

    @staticmethod
    def _valid_qam_position(value):
        return isinstance(value, str) and bool(
            re.fullmatch(
                r"(first|second|third|last|top|bottom|before:-?\d{1,12})",
                value,
            )
        )

    @classmethod
    def _clean_settings(cls, values, base):
        clean = dict(base)
        if isinstance(values, dict):
            if values.get("language") in ("system", "id", "en"):
                clean["language"] = values["language"]
            if cls._valid_qam_position(values.get("qamPosition")):
                clean["qamPosition"] = values["qamPosition"]
            if "qamTab" in values:
                clean["qamTab"] = bool(values["qamTab"])
        return clean

    async def get_settings(self):
        defaults = {"language": "system", "qamTab": True, "qamPosition": "last"}
        try:
            with open(self._settings_path(), encoding="utf-8") as fh:
                saved = json.load(fh)
        except Exception:
            saved = None
        defaults = self._clean_settings(saved, defaults)
        detected = system_language()
        defaults["systemLanguage"] = detected
        defaults["resolvedLanguage"] = (
            detected if defaults["language"] == "system" else defaults["language"]
        )
        return defaults

    async def set_settings(self, settings):
        current = await self.get_settings()
        clean = self._clean_settings(settings, {
            "language": current["language"],
            "qamTab": current["qamTab"],
            "qamPosition": current["qamPosition"],
        })
        path = self._settings_path()
        updater.write_json_atomic(path, clean)
        decky.logger.info("Friend Activity setting disimpan %s", clean)
        return await self.get_settings()

    async def get_feed(self, start="", language="id"):
        start = str(start or "")
        if start and not start.isdigit():
            return {"ok": False, "message": "penanda halaman tidak valid"}
        lang = steam_language(language)
        expr = FEED_JS.replace("%START%", json.dumps(start)).replace(
            "%LANG%", json.dumps(lang)
        )
        raw = await self._eval_in_community(expr)
        if raw is None:
            return {"ok": False, "message": "view Community belum siap"}
        data = json.loads(raw)
        if not data.get("ok"):
            return {
                "ok": False,
                "message": "feed belum bisa dibaca, sesi Community belum masuk",
            }
        items = await inline_avatars(parse_blotter(data.get("html", "")))
        owner_avatar = safe_image(data.get("ownerAvatar", ""))
        if re.fullmatch(
            r"https://avatars\.akamai\.steamstatic\.com/[0-9a-f]+\.jpg",
            owner_avatar or "",
        ):
            owner_avatar = owner_avatar[:-4] + "_medium.jpg"
        if owner_avatar:
            owner_avatar = await asyncio.to_thread(avatar_data_uri, owner_avatar)
        owner_avatar_animated = safe_profile_item_image(
            data.get("ownerAvatarAnimated", ""), ("gif", "png", "webp")
        )
        owner_avatar_frame = safe_profile_item_image(
            data.get("ownerAvatarFrame", ""), ("png", "gif", "webp")
        )
        owner_avatar_frame_static = safe_profile_item_image(
            data.get("ownerAvatarFrameStatic", ""),
            ("png", "gif", "jpg", "jpeg", "webp"),
        )
        return {
            "ok": True,
            "items": items,
            "next": data.get("next"),
            "apps": await enrich_tag_apps(data.get("apps", []), language),
            "ownerAvatar": owner_avatar,
            "ownerAvatarAnimated": owner_avatar_animated,
            "ownerAvatarFrame": owner_avatar_frame,
            "ownerAvatarFrameStatic": owner_avatar_frame_static,
            "ownerName": data.get("ownerName", ""),
            "ownerProfileUrl": safe_profile_url(data.get("ownerProfileUrl", "")),
        }

    async def search_games(self, term="", language="id"):
        """Cari katalog Steam lewat endpoint publik store search.

        Endpoint ini milik domain resmi Steam dan tidak memakai kunci,
        cookie, token, atau sesi akun. Hasil katalog hanya pilihan appid,
        Steam Community tetap menentukan tag diterima saat status diposting.
        """
        query = clean_space(term, 80)
        if len(query) < 2:
            return {"ok": True, "apps": []}
        lang = steam_language(language)
        params = urlencode({"term": query, "l": lang, "cc": "ID"})
        url = f"https://store.steampowered.com/api/storesearch/?{params}"

        def fetch():
            return fetch_bytes(
                url, 262144,
                {"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
                "Pencarian katalog Steam gagal, %s, memakai curl",
                raise_on_curl=True,
            )

        try:
            raw = await asyncio.to_thread(fetch)
            if not 0 < len(raw) <= 262144:
                return {"ok": False, "message": "hasil pencarian Steam terlalu besar", "apps": []}
            data = json.loads(raw.decode("utf-8", "replace"))
            items = data.get("items", []) if isinstance(data, dict) else []
            apps = clean_tag_apps(
                [item for item in items if isinstance(item, dict)
                 and item.get("type") in (None, "app")],
                20, id_key="id", source="catalog",
            )
            return {"ok": True, "apps": await enrich_tag_apps(apps, language)}
        except Exception as exc:
            decky.logger.warning(
                "Pencarian katalog Steam gagal, %s", type(exc).__name__
            )
            return {"ok": False, "message": "pencarian katalog Steam gagal", "apps": []}

    async def do_action(self, action):
        if not isinstance(action, dict):
            return {"ok": False, "message": "aksi tidak valid"}
        kind = action.get("kind", "")
        clean = {"kind": kind}
        raw_voted = action.get("voted")
        if isinstance(raw_voted, bool):
            voted_value = raw_voted
        elif raw_voted in (0, 1, "0", "1"):
            voted_value = bool(int(raw_voted))
        elif isinstance(raw_voted, str) and raw_voted.lower() in ("true", "false"):
            voted_value = raw_voted.lower() == "true"
        else:
            voted_value = None
        if kind in ("vote_thread", "vote_publishedfile", "vote_review"):
            ident = str(action.get("id", ""))
            if not re.fullmatch(r"[A-Za-z0-9_]+", ident):
                return {"ok": False, "message": "id aksi tidak valid"}
            if voted_value is None:
                return {"ok": False, "message": "keadaan rate tidak valid"}
            clean["id"] = ident
            clean["voted"] = voted_value
        elif kind == "vote_announcement":
            url = str(action.get("url", ""))
            parsed_url = urlparse(url)
            if parsed_url.scheme != "https" or parsed_url.hostname != "steamcommunity.com":
                return {"ok": False, "message": "alamat aksi tidak valid"}
            if voted_value is None:
                return {"ok": False, "message": "keadaan rate tidak valid"}
            clean["url"] = url
            clean["id"] = str(action.get("id", ""))
            clean["clan"] = str(action.get("clan", ""))
            clean["voted"] = voted_value
            if not clean["id"].isdigit() or not clean["clan"].isdigit():
                return {"ok": False, "message": "id aksi tidak valid"}
        elif kind == "comment":
            thread = str(action.get("thread", ""))
            text = str(action.get("text", "")).strip()
            if not re.fullmatch(r"[A-Za-z0-9_]+", thread) or not text:
                return {"ok": False, "message": "komentar tidak valid"}
            clean["thread"] = thread
            clean["text"] = text[:1000]
        elif kind == "delete_comment":
            thread = str(action.get("thread", ""))
            comment_id = str(action.get("id", ""))
            if not re.fullmatch(r"[A-Za-z0-9_]+", thread) or not comment_id.isdigit():
                return {"ok": False, "message": "komentar yang akan dihapus tidak valid"}
            clean["thread"] = thread
            clean["id"] = comment_id
        elif kind == "delete_status":
            postid = str(action.get("postid", ""))
            url = str(action.get("url", ""))
            parsed_url = urlparse(url)
            if (
                not postid.isdigit()
                or parsed_url.scheme != "https"
                or parsed_url.hostname != "steamcommunity.com"
                or not re.fullmatch(
                    r"/(id/[^/]+|profiles/\d+)/ajaxdeleteuserstatus/",
                    parsed_url.path,
                )
            ):
                return {"ok": False, "message": "status yang akan dihapus tidak valid"}
            clean["postid"] = postid
            clean["url"] = url
        elif kind == "status":
            text = str(action.get("text", "")).strip()
            appid = str(action.get("appid", "0"))
            if not text or not appid.isdigit():
                return {"ok": False, "message": "status tidak valid"}
            clean["text"] = text[:1000]
            clean["appid"] = appid
            clean["language"] = (
                action.get("language")
                if action.get("language") in ("id", "en")
                else (await self.get_settings())["resolvedLanguage"]
            )
        else:
            return {"ok": False, "message": "aksi tidak dikenal"}
        expr = ACTION_JS.replace("%ACTION%", json.dumps(clean))
        raw = await self._eval_in_community(expr)
        if raw is None:
            return {"ok": False, "message": "view Community belum siap"}
        result = json.loads(raw)

        def finish_message(fallback):
            result["message"] = clean_action_message(result.get("message", ""))
            if not result.get("ok") and not result["message"]:
                result["message"] = fallback

        if kind == "status" and isinstance(result, dict):
            item = None
            verified = False
            if result.get("ok"):
                posted_html = str(result.pop("html", "") or "")
                parsed = parse_blotter(posted_html)
                if parsed:
                    item = (await inline_avatars(parsed[:1]))[0]
                    verified = True
                else:
                    feed = await self.get_feed("", clean.get("language", "en"))
                    wanted = clean_space(clean["text"]).lower()
                    for candidate in feed.get("items", []) if feed.get("ok") else []:
                        haystack = clean_space(
                            f"{candidate.get('headline', '')} {candidate.get('body', '')}"
                        ).lower()
                        if wanted and wanted in haystack:
                            item = candidate
                            verified = True
                            break
                if item is not None:
                    item["key"] = f"posted-{item.get('thread') or int(time.time())}"
                result["item"] = item
                result["verifiedInFeed"] = verified
            else:
                result.pop("html", None)
            finish_message("Steam menolak post status")
            decky.logger.info(
                "Friend Activity post status ok=%s http=%s success=%s appid=%s "
                "panjang=%s kartu=%s terverifikasi=%s",
                bool(result.get("ok")),
                result.get("status"),
                result.get("successCode"),
                clean.get("appid"),
                len(clean.get("text", "")),
                item is not None,
                verified,
            )
        if kind in ("comment", "delete_comment") and isinstance(result, dict):
            if kind == "comment":
                comments_html = str(result.pop("html", "") or "")
                comment = None
                if result.get("ok") and comments_html:
                    parser = DOMParser()
                    parser.feed(f"<div>{comments_html}</div>")
                    parsed_comments = parse_comments(parser.root)
                    wanted = clean_space(clean["text"]).lower()
                    for candidate in reversed(parsed_comments):
                        candidate_text = clean_space(candidate.get("text", "")).lower()
                        if candidate_text == wanted:
                            comment = candidate
                            break
                    if comment is None and parsed_comments:
                        comment = parsed_comments[-1]
                    if comment is not None and comment.get("avatar"):
                        comment["avatar"] = await asyncio.to_thread(
                            avatar_data_uri, comment["avatar"]
                        )
                result["comment"] = comment
            finish_message(
                "Steam menolak mengirim komentar" if kind == "comment"
                else "Steam menolak menghapus komentar"
            )
            decky.logger.info(
                "Friend Activity %s komentar ok=%s http=%s success=%s total=%s",
                "kirim" if kind == "comment" else "hapus",
                bool(result.get("ok")),
                result.get("status"),
                result.get("successCode"),
                result.get("totalCount"),
            )
        if kind == "delete_status" and isinstance(result, dict):
            finish_message("Steam menolak menghapus status")
            decky.logger.info(
                "Friend Activity hapus status ok=%s http=%s success=%s",
                bool(result.get("ok")),
                result.get("status"),
                result.get("successCode"),
            )
        if isinstance(result, dict) and isinstance(result.get("voters"), str):
            voters = re.sub(r"<[^>]+>", "", result["voters"])
            result["voters"] = clean_space(html_lib.unescape(voters), 300)
        return result

    async def _main(self):
        try:
            await asyncio.to_thread(
                self._get_updater().restore_settings_if_needed
            )
        except Exception as exc:
            decky.logger.warning(
                "Friend Activity pemulihan settings gagal %s",
                type(exc).__name__,
            )
        decky.logger.info(
            "Friend Activity backend siap v%s", self._current_version()
        )

    async def _unload(self):
        self._analog_tokens.clear()
        await self._cancel_analog_task()
        decky.logger.info("Friend Activity backend berhenti")
