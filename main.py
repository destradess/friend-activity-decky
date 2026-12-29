import asyncio
import glob
import time
import base64
import html as html_lib
import json
import os
import re
import socket
import struct
import subprocess
import urllib.request
from urllib.parse import parse_qs, urlencode, urljoin, urlparse

import decky

CDP_HOST = "127.0.0.1"
CDP_PORT = 8080
ALLOWED_IMAGE_HOSTS = (
    "steamstatic.com",
    "steamusercontent.com",
    "steamcommunity.com",
    "akamaihd.net",
)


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
        if url.startswith("https://steamcommunity.com/") and (
            url.rstrip("/").endswith("/home") or "/home" in url
        ):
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


def node_text(node, skip_classes=()):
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
        for child in n.children:
            rec(child)
        if n.tag in ("div", "p", "li"):
            parts.append("\n")

    rec(node)
    text = "".join(parts)
    text = html_lib.unescape(text).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line).strip()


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


def img_candidate(img):
    srcset = img.attrs.get("srcset", "").strip()
    if srcset:
        first = srcset.split(",", 1)[0].strip().split()
        if first:
            candidate = safe_image(first[0])
            if candidate:
                return candidate
    return safe_image(img.attrs.get("src", ""))


def inside_avatar_frame(node):
    cur = node
    while cur is not None:
        if cur.has_class("profile_avatar_frame"):
            return True
        cur = cur.parent
    return False


def img_src(node):
    if node is None:
        return ""
    images = [node] if node.tag == "img" else find_all(node, lambda n: n.tag == "img")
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


def safe_body_link(href):
    """Terima hanya alamat web http atau https tanpa kredensial tertanam."""
    value = html_lib.unescape(href or "").strip()
    if not value or len(value) > 2048 or re.search(r"[\s\x00-\x1f\x7f]", value):
        return ""
    if value.startswith("//"):
        value = "https:" + value
    value = urljoin("https://steamcommunity.com/", value)
    parsed = urlparse(value)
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
    value = html_lib.unescape(href or "").strip()
    if not value or len(value) > 512 or re.search(r"[\s\x00-\x1f\x7f]", value):
        return ""
    if value.startswith("//"):
        value = "https:" + value
    value = urljoin("https://steamcommunity.com/", value)
    parsed = urlparse(value)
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
    nodes.extend(find_all(node, lambda n: n.tag == "a"))
    for link in nodes:
        url = safe_profile_url(link.attrs.get("href", ""))
        if url:
            candidates.append((re.sub(r"\s+", " ", node_text(link)).strip(), url))
    preferred = re.sub(r"\s+", " ", preferred_text or "").strip().lower()
    if preferred:
        for text, url in candidates:
            if text.lower() == preferred:
                return url
    return candidates[0][1] if candidates else ""


def parse_body_links(body_nodes):
    """Ambil label dan tujuan link asli dari caption status atau pengumuman."""
    links = []
    seen = set()
    for holder in body_nodes:
        for link in find_all(holder, lambda n: n.tag == "a"):
            if has_ancestor_class(
                link,
                (
                    "commentthread_comment",
                    "commentthread_entry",
                    "blotter_voters_names",
                    "found_helpful",
                ),
            ):
                continue
            text = re.sub(r"\s+", " ", node_text(link)).strip()[:500]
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


def has_ancestor_class(node, names):
    cur = node
    while cur is not None:
        if any(cur.has_class(name) for name in names):
            return True
        cur = cur.parent
    return False


def parse_game_refs(block):
    """Ambil referensi game yang benar benar membawa appid Steam."""
    refs = {}
    order = []

    def add(appid, name=""):
        if not appid or not appid.isdigit():
            return
        clean_name = re.sub(r"\s+", " ", name or "").strip()[:160]
        if appid not in refs:
            refs[appid] = {"appid": appid, "name": clean_name}
            order.append(appid)
        elif clean_name and not refs[appid]["name"]:
            refs[appid]["name"] = clean_name

    for link in find_all(block, lambda n: n.tag == "a"):
        if has_ancestor_class(
            link,
            (
                "commentthread_comment",
                "commentthread_entry",
                "blotter_daily_rollup",
            ),
        ):
            continue
        appid = appid_from_href(link.attrs.get("href", ""))
        if appid:
            add(appid, node_text(link))

    for img in find_all(block, lambda n: n.tag == "img"):
        if has_ancestor_class(
            img,
            (
                "commentthread_comment",
                "commentthread_entry",
                "blotter_daily_rollup",
            ),
        ):
            continue
        src = img_candidate(img)
        if "capsule" in src:
            add(appid_from_image(src), img.attrs.get("alt", ""))

    return [refs[appid] for appid in order[:12]]


def avatar_src(node):
    """Ambil avatar asli, bukan bingkai animasi di cabang sebelahnya.

    Steam menaruh class profile_avatar_frame pada div induk, bukan img.
    Versi reduced motion biasanya jpg statis kecil, jadi lebih kokoh
    untuk panel daripada gif animasi besar.
    """
    if node is None:
        return ""
    for source in find_all(node, lambda n: n.tag == "source"):
        if inside_avatar_frame(source):
            continue
        if "prefers-reduced-motion" not in source.attrs.get("media", ""):
            continue
        srcset = source.attrs.get("srcset", "").strip()
        if srcset:
            first = srcset.split(",", 1)[0].strip().split()
            if first:
                candidate = safe_image(first[0])
                if candidate:
                    return candidate
    return img_src(node)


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
            segment = {"text": text, "strong": strong}
            if appid:
                segment["appid"] = appid
            if profile_url:
                segment["profileUrl"] = profile_url
            segments.append(segment)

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
            clean_segment = {"text": text, "strong": segment["strong"]}
            if segment.get("appid"):
                clean_segment["appid"] = segment["appid"]
            if segment.get("profileUrl"):
                clean_segment["profileUrl"] = segment["profileUrl"]
            cleaned.append(clean_segment)
    if cleaned:
        cleaned[-1]["text"] = cleaned[-1]["text"].rstrip()
        cleaned = [segment for segment in cleaned if segment["text"]]
    return cleaned


def parse_daily_rollup(block):
    rollup = find_first(block, lambda n: n.has_class("blotter_daily_rollup"))
    if rollup is None:
        return []
    entries = []
    for line in find_all(
        rollup, lambda n: n.has_class("blotter_daily_rollup_line")
    ):
        avatar_holder = find_first(
            line, lambda n: n.has_class("blotter_rollup_avatar")
        )
        avatar = avatar_src(avatar_holder)
        status = "offline"
        status_node = find_first(
            line, lambda n: n.has_class("blotter_playerAvatarSmall")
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
        for img in find_all(line, lambda n: n.tag == "img"):
            if avatar_holder is not None and img in list(iter_nodes(avatar_holder)):
                continue
            if inside_avatar_frame(img):
                continue
            src = img_candidate(img)
            if not src or src == avatar:
                continue
            title = re.sub(r"\s+", " ", img.attrs.get("title", "")).strip()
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
                "avatar": avatar,
                "profileUrl": profile_url,
                "status": status,
                "segments": segments,
                "achievements": achievements[:12],
            }
        )
    return entries[:40]


def parse_comments(block):
    comments = []
    for comment in find_all(block, lambda n: n.has_class("commentthread_comment")):
        author_node = find_first(
            comment, lambda n: n.has_class("commentthread_author_link")
        )
        text_node = find_first(
            comment, lambda n: n.has_class("commentthread_comment_text")
        )
        time_nodes = find_all(
            comment, lambda n: n.has_class("commentthread_comment_timestamp")
        )
        time_text = ""
        for tn in time_nodes:
            t = node_text(tn)
            if t:
                time_text = t
        avatar_node = find_first(
            comment, lambda n: n.has_class("commentthread_comment_avatar")
        )
        comment_author = node_text(author_node) if author_node else ""
        comment_id = ""
        id_match = re.fullmatch(r"comment_(\d+)", comment.attrs.get("id", ""))
        if id_match:
            comment_id = id_match.group(1)
        delete_comment = None
        for node in find_all(comment, lambda n: n.tag == "a"):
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
        comments.append(
            {
                "id": comment_id,
                "author": comment_author,
                "avatar": avatar_src(avatar_node),
                "profileUrl": find_profile_url(author_node, comment_author)
                or find_profile_url(avatar_node, comment_author),
                "time": time_text,
                "text": node_text(text_node)[:1000] if text_node else "",
                "deleteComment": delete_comment,
            }
        )
    return comments[:10]


def parse_vote_count(text):
    """Ambil angka voters dari teks Steam Indonesia atau Inggris."""
    value = re.sub(r"\s+", " ", text or "").strip()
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
    value = re.sub(r"\s+", " ", text or "").strip()
    return bool(GENERIC_VOTERS_RE.fullmatch(value))


def clean_group_announcement_body(body):
    """Buang ekor jumlah suka Steam yang ikut terbaca sebagai caption."""
    lines = [line.strip() for line in (body or "").splitlines() if line.strip()]
    while lines:
        last = lines[-1]
        if is_generic_voters_text(last):
            lines.pop()
            continue
        if (
            len(lines) >= 2
            and re.fullmatch(r"[0-9][0-9.,]*", lines[-2])
            and re.fullmatch(r"(?:suka|like|likes)\.?", last, re.I)
        ):
            lines.pop()
            lines.pop()
            continue
        break
    return "\n".join(lines).strip()


def parse_block(block, index):
    author_block = find_first(block, lambda n: n.has_class("blotter_author_block"))
    author = ""
    avatar = ""
    profile_url = ""
    headline = ""
    is_group_announcement = False
    daily = parse_daily_rollup(block)
    if author_block is not None:
        avatar_holder = find_first(
            author_block, lambda n: n.has_class("blotter_avatar_holder")
        )
        avatar = avatar_src(avatar_holder)
        headline = node_text(author_block)
        links = find_all(author_block, lambda n: n.tag == "a" and node_text(n))
        if links:
            author = node_text(links[0])
        profile_url = find_profile_url(avatar_holder, author) or find_profile_url(
            author_block, author
        )
    if not headline:
        group_header = find_first(
            block, lambda n: n.has_class("blotter_group_announcement_header_text")
        )
        if group_header is not None:
            is_group_announcement = True
            headline = node_text(group_header)
            author = headline.split("\n")[0][:120]
            # Avatar grup hanya boleh diambil dari header pengumuman.
            # Memindai seluruh blok akan menemukan avatar akun sendiri
            # pada kotak komentar lebih dulu lewat source reduced motion.
            group_avatar_holder = find_first(
                block, lambda n: n.has_class("blotter_group_container")
            )
            avatar = avatar_src(group_avatar_holder)
            if not avatar and group_header.parent is not None:
                avatar = avatar_src(group_header.parent)
            profile_url = (
                find_profile_url(group_avatar_holder, author)
                or find_profile_url(group_header, author)
                or find_profile_url(group_header.parent, author)
            )
    if daily and not headline:
        headline = "Aktivitas harian"
        author = "Aktivitas harian"
        avatar = daily[0].get("avatar", "")

    workshop_item = find_first(
        block, lambda n: n.has_class("blotter_workshopitem")
    )
    is_artwork = bool(
        workshop_item is not None and workshop_item.has_class("artwork")
    )
    title_node = find_first(
        block, lambda n: n.has_class("blotter_workshopitem_title")
    )
    description_node = find_first(
        block, lambda n: n.has_class("blotter_workshopitem_description")
    )
    item_title = node_text(title_node)[:600] if title_node else ""
    item_description = (
        node_text(description_node)[:3000] if description_node else ""
    )

    images = []
    image_kinds = []
    image_appids = []

    def holder_appid(holder, src):
        cur = holder
        while cur is not None:
            if cur.tag == "a":
                appid = appid_from_href(cur.attrs.get("href", ""))
                if appid:
                    return appid
            cur = cur.parent
        link = find_first(holder, lambda n: n.tag == "a")
        if link is not None:
            appid = appid_from_href(link.attrs.get("href", ""))
            if appid:
                return appid
        return appid_from_image(src)

    for cls, kind in (
        ("blotter_workshopitem_preview", "artwork" if is_artwork else "workshop"),
        ("blotter_gamepurchase_logo", "game"),
        ("blotter_screenshot_image", "screenshot"),
        ("blotter_group_container", "group"),
    ):
        for holder in find_all(block, lambda n, c=cls: n.has_class(c)):
            src = img_src(holder)
            if src and src != avatar and src not in images:
                images.append(src)
                image_kinds.append(kind)
                image_appids.append(holder_appid(holder, src))
    if not images:
        for img in find_all(block, lambda n: n.tag == "img"):
            if inside_avatar_frame(img):
                continue
            src = img_candidate(img)
            if src and "capsule" in src and src not in images:
                images.append(src)
                image_kinds.append("game")
                image_appids.append(holder_appid(img, src))

    body_parts = []
    body_nodes = []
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
            if find_first(node, lambda n: n.has_class("commentthread_comment")):
                continue
            text = node_text(
                node,
                skip_classes=("blotter_voters_names", "found_helpful"),
            )
            if text and text not in body_parts and text != headline:
                body_parts.append(text)
                body_nodes.append(node)
    body = "\n".join(body_parts)[:3000]
    if is_group_announcement:
        body = clean_group_announcement_body(body)
    if workshop_item is not None:
        # Judul artwork dirender terpisah dan tebal di frontend.
        # Badan kartu cukup deskripsinya supaya judul tidak tampil dua kali.
        body = item_description
        body_nodes = [description_node] if description_node is not None else []
    body_links = parse_body_links(body_nodes)

    voters_node = find_first(block, lambda n: n.has_class("blotter_voters_names"))
    voters = node_text(voters_node) if voters_node else ""
    helpful_node = find_first(block, lambda n: n.has_class("found_helpful"))
    helpful_text = node_text(helpful_node) if helpful_node else ""
    if not voters and helpful_text:
        voters = helpful_text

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
    # Teks voters berada di bawah tombol Tutup dan memang harus tetap
    # tampil. Yang dibersihkan hanya ekor angka Suka pada caption di atasnya.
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

    return {
        "key": f"{index}-{thread or (vote_action or {}).get('id', '')}-{headline[:40]}",
        "author": author[:120],
        "avatar": avatar,
        "profileUrl": profile_url,
        "headline": headline[:600],
        "title": item_title,
        "artwork": is_artwork,
        "screenshot": "screenshot" in image_kinds,
        "body": body,
        "links": body_links,
        "images": images[:4],
        "imageKinds": image_kinds[:4],
        "imageAppids": image_appids[:4],
        "games": [] if daily else parse_game_refs(block),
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
    blocks = find_all(parser.root, lambda n: n.has_class("blotter_block"))
    items = []
    for i, block in enumerate(blocks):
        item = parse_block(block, i)
        if item["headline"] or item["body"]:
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
  let ownerImg = profileBlock ? profileBlock.querySelector('.blotter_avatar_holder img') : null;
  if (!ownerImg) {
    ownerImg = [...document.querySelectorAll('.blotter_poststatus_avatar img')]
      .find(img => !img.closest('.profile_avatar_frame')) || null;
  }
  const ownerAvatar = ownerImg ? (ownerImg.currentSrc || ownerImg.src || '') : '';
  const ownerName = profileBlock ? (profileBlock.innerText || '').trim().split(String.fromCharCode(10))[0].trim() : '';
  const ownerProfileLink = profileBlock ? profileBlock.querySelector('a[href]') : (ownerImg ? ownerImg.closest('a[href]') : null);
  const ownerProfileUrl = ownerProfileLink ? ownerProfileLink.href : '';
  return JSON.stringify({ok:true, html:j.blotter_html || '', next, apps:apps.slice(0,60), ownerAvatar, ownerName, ownerProfileUrl});
})()
"""

ACTION_JS = """
(async () => {
  const action = %ACTION%;
  const sid = (typeof g_sessionID !== 'undefined') ? g_sessionID : '';
  const post = async (url, params) => {
    const body = new URLSearchParams(params);
    const r = await fetch(url, {method:'POST', credentials:'include',
      headers:{'X-Requested-With':'XMLHttpRequest','Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'},
      body: body.toString()});
    const t = await r.text();
    let j = null;
    try { j = JSON.parse(t); } catch (e) {}
    return {status:r.status, json:j, text:t.slice(0,300)};
  };
  try {
    if (action.kind === 'vote_thread') {
      const parts = action.id.split('_');
      const type = parts[0];
      const owner = parts[1];
      const gid = parts.slice(2).join('_');
      const res = await post('/comment/' + type + '/voteup/' + owner + '/' + gid + '/',
        {sessionid:sid, vote:action.voted ? '1' : '0', count:'6', newestfirstpagination:'true'});
      const ok = res.status === 200 && !!(res.json && res.json.success);
      return JSON.stringify({
        ok,
        status:res.status,
        voted:action.voted,
        upvotes:res.json && typeof res.json.upvotes === 'number' ? res.json.upvotes : null,
        voters:res.json && typeof res.json.votetext === 'string' ? res.json.votetext : null
      });
    }
    if (action.kind === 'vote_publishedfile') {
      const endpoint = action.voted ? '/sharedfiles/voteup' : '/sharedfiles/votedown';
      const res = await post(endpoint, {sessionid:sid, id:action.id});
      const ok = res.status === 200 && !!(res.json && (res.json.success === 1 || res.json.success === true));
      return JSON.stringify({ok, status:res.status, voted:action.voted});
    }
    if (action.kind === 'vote_announcement') {
      const res = await post(action.url + action.id, {
        sessionid:sid,
        voteup:String(action.voted),
        clanid:action.clan
      });
      const ok = res.status === 200 && (!res.json || res.json.success === 1 || res.json.success === true);
      return JSON.stringify({ok, status:res.status, voted:action.voted});
    }
    if (action.kind === 'vote_review') {
      const res = await post('/userreviews/rate/' + action.id, {
        sessionid:sid,
        rateup:String(action.voted)
      });
      const ok = res.status === 200 && !!(res.json && (res.json.success === 1 || res.json.success === true));
      return JSON.stringify({ok, status:res.status, voted:action.voted});
    }
    if (action.kind === 'comment') {
      const parts = action.thread.split('_');
      const type = parts[0];
      const owner = parts[1];
      const gid = parts.slice(2).join('_');
      const res = await post('/comment/' + type + '/post/' + owner + '/' + gid + '/',
        {sessionid:sid, comment:action.text, count:'6', newestfirstpagination:'true', feature2:'-1'});
      const successCode = res.json && Object.prototype.hasOwnProperty.call(res.json, 'success')
        ? res.json.success : null;
      const ok = res.status === 200 && (successCode === true || successCode === 1);
      return JSON.stringify({ok, status:res.status, successCode,
        html:ok && res.json ? String(res.json.comments_html || '').slice(0, 500000) : '',
        totalCount:res.json && typeof res.json.total_count === 'number' ? res.json.total_count : null,
        message: res.json && (res.json.message || res.json.error)
          ? String(res.json.message || res.json.error).slice(0,300) : ''});
    }
    if (action.kind === 'delete_comment') {
      const parts = action.thread.split('_');
      const type = parts[0];
      const owner = parts[1];
      const gid = parts.slice(2).join('_');
      const res = await post('/comment/' + type + '/delete/' + owner + '/' + gid + '/',
        {sessionid:sid, gidcomment:String(action.id), start:'0', count:'6',
         newestfirstpagination:'true', feature2:'-1'});
      const successCode = res.json && Object.prototype.hasOwnProperty.call(res.json, 'success')
        ? res.json.success : null;
      const ok = res.status === 200 && (successCode === true || successCode === 1);
      return JSON.stringify({ok, status:res.status, successCode,
        totalCount:res.json && typeof res.json.total_count === 'number' ? res.json.total_count : null,
        message: res.json && (res.json.message || res.json.error)
          ? String(res.json.message || res.json.error).slice(0,300) : ''});
    }
    if (action.kind === 'delete_status') {
      const res = await post(action.url, {sessionid:sid, postid:String(action.postid)});
      const successCode = res.json && Object.prototype.hasOwnProperty.call(res.json, 'success')
        ? res.json.success : null;
      const ok = res.status === 200 && (successCode === true || successCode === 1);
      return JSON.stringify({ok, status:res.status, successCode,
        message: res.json && (res.json.message || res.json.error)
          ? String(res.json.message || res.json.error).slice(0,300) : ''});
    }
    if (action.kind === 'status') {
      const profileCandidates = [];
      const profileBlock = document.querySelector('.profile_link_block');
      if (profileBlock) {
        profileBlock.querySelectorAll('a[href]').forEach(link => profileCandidates.push(link.href));
      }
      document.querySelectorAll('.blotter_poststatus_avatar a[href]').forEach(link => profileCandidates.push(link.href));
      profileCandidates.push(location.href);
      let endpoint = '';
      for (const candidate of profileCandidates) {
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
      const successCode = res.json && Object.prototype.hasOwnProperty.call(res.json, 'success')
        ? res.json.success : null;
      const ok = res.status === 200 && (successCode === true || successCode === 1);
      const html = res.json
        ? String(res.json.blotter_html || res.json.html || res.json.status_html || res.json.post_html || '')
        : '';
      return JSON.stringify({ok, status:res.status, successCode,
        html:ok ? html.slice(0, 500000) : '',
        message: res.json && (res.json.message || res.json.error)
          ? String(res.json.message || res.json.error).slice(0,300) : ''});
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
        proc = subprocess.run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "10",
                "--max-filesize",
                "262144",
                "--proto",
                "=https",
                "--tlsv1.2",
                "--user-agent",
                "Mozilla/5.0",
                "--referer",
                "https://steamcommunity.com/",
                url,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=15,
            check=False,
        )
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
    urls = []
    for item in items:
        if item.get("avatar"):
            urls.append(item["avatar"])
        for comment in item.get("comments", []):
            if comment.get("avatar"):
                urls.append(comment["avatar"])
        for entry in item.get("daily", []):
            if entry.get("avatar"):
                urls.append(entry["avatar"])
            for achievement in entry.get("achievements", []):
                if achievement.get("src"):
                    urls.append(achievement["src"])
    unique = list(dict.fromkeys(urls))
    if not unique:
        return items
    converted = await asyncio.gather(
        *(asyncio.to_thread(avatar_data_uri, url) for url in unique)
    )
    mapping = dict(zip(unique, converted))
    for item in items:
        if item.get("avatar") in mapping:
            item["avatar"] = mapping[item["avatar"]]
        for comment in item.get("comments", []):
            if comment.get("avatar") in mapping:
                comment["avatar"] = mapping[comment["avatar"]]
        for entry in item.get("daily", []):
            if entry.get("avatar") in mapping:
                entry["avatar"] = mapping[entry["avatar"]]
            for achievement in entry.get("achievements", []):
                if achievement.get("src") in mapping:
                    achievement["src"] = mapping[achievement["src"]]
    return items



def steam_success(value):
    """Steam memakai kode numerik lain untuk gagal, jadi jangan truthy."""
    return value is True or (type(value) is int and value == 1)


def clean_action_message(value):
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()[:300]


def system_language():
    """Bahasa sistem SteamOS atau Steam, dibatasi Indonesia dan English."""
    candidates = []
    for path in (
        os.path.expanduser("~/.steam/registry.vdf"),
        os.path.expanduser("~/.local/share/Steam/registry.vdf"),
        os.path.expanduser("~/.local/share/Steam/config/config.vdf"),
    ):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                match = re.search(
                    r'"Language"\s+"([A-Za-z_]+)"', fh.read(262144), re.I
                )
            if match:
                candidates.append(match.group(1))
        except Exception:
            pass
    candidates.extend(
        os.environ.get(name, "") for name in ("LANGUAGE", "LC_ALL", "LANG")
    )
    try:
        with open("/etc/locale.conf", encoding="utf-8", errors="replace") as fh:
            match = re.search(r"^LANG=([^\s]+)", fh.read(), re.M)
        if match:
            candidates.append(match.group(1).strip("\"'"))
    except Exception:
        pass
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
                "language": "indonesian" if language == "id" else "english",
                "country_code": "ID",
            },
            "data_request": {"include_assets": True},
        }
        params = urlencode(
            {"input_json": json.dumps(payload, separators=(",", ":"))}
        )
        url = f"https://api.steampowered.com/IStoreBrowseService/GetItems/v1/?{params}"
        raw = b""
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
            )
            with urllib.request.urlopen(request, timeout=10) as response:
                raw = response.read(1048577)
        except Exception as exc:
            decky.logger.warning(
                "Ikon persegi Steam gagal lewat urllib, %s, memakai curl",
                type(exc).__name__,
            )
            try:
                proc = subprocess.run(
                    [
                        "curl",
                        "--fail",
                        "--silent",
                        "--show-error",
                        "--location",
                        "--max-time",
                        "10",
                        "--max-filesize",
                        "1048576",
                        "--proto",
                        "=https",
                        "--tlsv1.2",
                        "--user-agent",
                        "Mozilla/5.0",
                        url,
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=15,
                    check=False,
                )
                if proc.returncode == 0:
                    raw = proc.stdout
            except Exception:
                raw = b""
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


async def enrich_tag_apps(apps, language="id"):
    clean = []
    seen = set()
    for app in apps if isinstance(apps, list) else []:
        if not isinstance(app, dict):
            continue
        appid = str(app.get("appid") or "")
        name = re.sub(r"\s+", " ", str(app.get("name") or "")).strip()[:160]
        if not appid.isdigit() or not name or appid in seen:
            continue
        seen.add(appid)
        entry = {"appid": appid, "name": name}
        if app.get("source"):
            entry["source"] = str(app["source"])[:40]
        clean.append(entry)
        if len(clean) >= 60:
            break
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
                            try:
                                os.close(handles.pop(path))
                            except Exception:
                                pass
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
                        try:
                            os.close(fd)
                        except Exception:
                            pass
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
                try:
                    os.close(fd)
                except Exception:
                    pass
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
            if not self._analog_tokens and self._analog_task:
                task = self._analog_task
                self._analog_task = None
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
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

    async def get_settings(self):
        defaults = {"language": "system", "qamTab": True, "qamPosition": "last"}
        try:
            with open(self._settings_path(), encoding="utf-8") as fh:
                saved = json.load(fh)
            if isinstance(saved, dict):
                defaults.update({k: saved[k] for k in defaults if k in saved})
        except Exception:
            pass
        if defaults["language"] not in ("system", "id", "en"):
            defaults["language"] = "system"
        if not self._valid_qam_position(defaults["qamPosition"]):
            defaults["qamPosition"] = "last"
        defaults["qamTab"] = bool(defaults["qamTab"])
        detected = system_language()
        defaults["systemLanguage"] = detected
        defaults["resolvedLanguage"] = (
            detected if defaults["language"] == "system" else defaults["language"]
        )
        return defaults

    async def set_settings(self, settings):
        current = await self.get_settings()
        clean = {
            "language": current["language"],
            "qamTab": current["qamTab"],
            "qamPosition": current["qamPosition"],
        }
        if isinstance(settings, dict):
            if settings.get("language") in ("system", "id", "en"):
                clean["language"] = settings["language"]
            if self._valid_qam_position(settings.get("qamPosition")):
                clean["qamPosition"] = settings["qamPosition"]
            if "qamTab" in settings:
                clean["qamTab"] = bool(settings["qamTab"])
        path = self._settings_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(clean, fh)
        decky.logger.info("Friend Activity setting disimpan %s", clean)
        return await self.get_settings()

    async def get_feed(self, start="", language="id"):
        start = str(start or "")
        if start and not start.isdigit():
            return {"ok": False, "message": "penanda halaman tidak valid"}
        lang = "indonesian" if language == "id" else "english"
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
        owner_avatar = data.get("ownerAvatar", "")
        if re.fullmatch(
            r"https://avatars\.akamai\.steamstatic\.com/[0-9a-f]+\.jpg",
            owner_avatar or "",
        ):
            owner_avatar = owner_avatar[:-4] + "_medium.jpg"
        if owner_avatar:
            owner_avatar = await asyncio.to_thread(avatar_data_uri, owner_avatar)
        return {
            "ok": True,
            "items": items,
            "next": data.get("next"),
            "apps": await enrich_tag_apps(data.get("apps", []), language),
            "ownerAvatar": owner_avatar,
            "ownerName": data.get("ownerName", ""),
            "ownerProfileUrl": safe_profile_url(data.get("ownerProfileUrl", "")),
        }

    async def search_games(self, term="", language="id"):
        """Cari katalog Steam lewat endpoint publik store search.

        Endpoint ini milik domain resmi Steam dan tidak memakai kunci,
        cookie, token, atau sesi akun. Hasil katalog hanya pilihan appid,
        Steam Community tetap menentukan tag diterima saat status diposting.
        """
        query = re.sub(r"\s+", " ", str(term or "")).strip()[:80]
        if len(query) < 2:
            return {"ok": True, "apps": []}
        lang = "indonesian" if language == "id" else "english"
        params = urlencode({"term": query, "l": lang, "cc": "ID"})
        url = f"https://store.steampowered.com/api/storesearch/?{params}"

        def fetch():
            try:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
                )
                with urllib.request.urlopen(request, timeout=10) as response:
                    return response.read(262145)
            except Exception as exc:
                decky.logger.warning(
                    "Pencarian katalog Steam gagal, %s, memakai curl",
                    type(exc).__name__,
                )
            proc = subprocess.run(
                [
                    "curl",
                    "--fail",
                    "--silent",
                    "--show-error",
                    "--location",
                    "--max-time",
                    "10",
                    "--max-filesize",
                    "262144",
                    "--proto",
                    "=https",
                    "--tlsv1.2",
                    "--user-agent",
                    "Mozilla/5.0",
                    url,
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=15,
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"curl pencarian Steam kode {proc.returncode}")
            return proc.stdout

        try:
            raw = await asyncio.to_thread(fetch)
            if not 0 < len(raw) <= 262144:
                return {"ok": False, "message": "hasil pencarian Steam terlalu besar", "apps": []}
            data = json.loads(raw.decode("utf-8", "replace"))
            apps = []
            seen = set()
            for item in data.get("items", []) if isinstance(data, dict) else []:
                if not isinstance(item, dict) or item.get("type") not in (None, "app"):
                    continue
                appid = str(item.get("id", ""))
                name = re.sub(r"\s+", " ", str(item.get("name", ""))).strip()[:160]
                if not appid.isdigit() or not name or appid in seen:
                    continue
                seen.add(appid)
                apps.append({"appid": appid, "name": name, "source": "catalog"})
                if len(apps) >= 20:
                    break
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
        if kind == "status" and isinstance(result, dict):
            result["message"] = clean_action_message(result.get("message", ""))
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
                    wanted = re.sub(r"\s+", " ", clean["text"]).strip().lower()
                    for candidate in feed.get("items", []) if feed.get("ok") else []:
                        haystack = re.sub(
                            r"\s+",
                            " ",
                            f"{candidate.get('headline', '')} {candidate.get('body', '')}",
                        ).strip().lower()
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
                if not result["message"]:
                    result["message"] = "Steam menolak post status"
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
            result["message"] = clean_action_message(result.get("message", ""))
            if kind == "comment":
                comments_html = str(result.pop("html", "") or "")
                comment = None
                if result.get("ok") and comments_html:
                    parser = DOMParser()
                    parser.feed(f"<div>{comments_html}</div>")
                    parsed_comments = parse_comments(parser.root)
                    wanted = re.sub(r"\s+", " ", clean["text"]).strip().lower()
                    for candidate in reversed(parsed_comments):
                        candidate_text = re.sub(
                            r"\s+", " ", candidate.get("text", "")
                        ).strip().lower()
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
                if not result.get("ok") and not result["message"]:
                    result["message"] = "Steam menolak mengirim komentar"
            elif not result.get("ok") and not result["message"]:
                result["message"] = "Steam menolak menghapus komentar"
            decky.logger.info(
                "Friend Activity %s komentar ok=%s http=%s success=%s total=%s",
                "kirim" if kind == "comment" else "hapus",
                bool(result.get("ok")),
                result.get("status"),
                result.get("successCode"),
                result.get("totalCount"),
            )
        if kind == "delete_status" and isinstance(result, dict):
            result["message"] = clean_action_message(result.get("message", ""))
            if not result.get("ok") and not result["message"]:
                result["message"] = "Steam menolak menghapus status"
            decky.logger.info(
                "Friend Activity hapus status ok=%s http=%s success=%s",
                bool(result.get("ok")),
                result.get("status"),
                result.get("successCode"),
            )
        if isinstance(result, dict) and isinstance(result.get("voters"), str):
            voters = re.sub(r"<[^>]+>", "", result["voters"])
            result["voters"] = re.sub(
                r"\s+", " ", html_lib.unescape(voters)
            ).strip()[:300]
        return result

    async def _main(self):
        decky.logger.info("Friend Activity backend siap")

    async def _unload(self):
        self._analog_tokens.clear()
        if self._analog_task:
            self._analog_task.cancel()
            try:
                await self._analog_task
            except asyncio.CancelledError:
                pass
            self._analog_task = None
        decky.logger.info("Friend Activity backend berhenti")
