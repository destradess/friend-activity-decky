import logging
import sys
import types
import unittest
from pathlib import Path

sys.modules.setdefault(
    "decky",
    types.SimpleNamespace(
        logger=logging.getLogger("test"),
        DECKY_PLUGIN_DIR=str(Path(__file__).resolve().parents[1]),
        DECKY_PLUGIN_SETTINGS_DIR="/tmp",
        DECKY_PLUGIN_RUNTIME_DIR="/tmp",
        DECKY_PLUGIN_VERSION="1.2.6",
    ),
)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main


FRAME_STATIC = (
    "https://shared.akamai.steamstatic.com/community_assets/images/items/"
    "897160/99737662f3f48468e170690d1212988f6e13bd67.png"
)
FRAME_ANIMATED = (
    "https://shared.akamai.steamstatic.com/community_assets/images/items/"
    "897160/1befaf5aa7e17fa9efdfe0636775ee0138894cec.png"
)
AVATAR_STATIC = (
    "https://shared.fastly.steamstatic.com/community_assets/images/items/"
    "1504020/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.jpg"
)
AVATAR_ANIMATED = (
    "https://shared.fastly.steamstatic.com/community_assets/images/items/"
    "1504020/397b0a7e2d1355bca92d3e803270f7947ba973aa.gif"
)
COMMENT_FRAME = (
    "https://cdn.cloudflare.steamstatic.com/steamcommunity/public/images/items/"
    "465200/e89b3a70625c980c3d68869f5cdb1da9baa447f8.png"
)

STATUS_HTML = f"""
<div class="blotter_block">
  <div class="blotter_author_block">
    <div class="blotter_avatar_holder">
      <a href="https://steamcommunity.com/id/teman">
        <div class="playerAvatar online">
          <div class="profile_avatar_frame">
            <picture>
              <source media="(prefers-reduced-motion: reduce)" srcset="{FRAME_STATIC}">
              <source srcset="{FRAME_ANIMATED}">
              <img src="{FRAME_ANIMATED}">
            </picture>
          </div>
          <picture>
            <source media="(prefers-reduced-motion: reduce)" srcset="{AVATAR_STATIC}">
            <img src="" srcset="{AVATAR_ANIMATED}">
          </picture>
        </div>
      </a>
    </div>
    <div><a href="https://steamcommunity.com/id/teman">Teman</a> posted a status</div>
  </div>
  <div class="blotter_statuspost_text">Halo</div>
  <div class="commentthread_comment" id="comment_123">
    <div class="commentthread_comment_avatar playerAvatar offline">
      <div class="profile_avatar_frame">
        <picture>
          <source media="(prefers-reduced-motion: reduce)" srcset="{COMMENT_FRAME}">
          <source srcset="{COMMENT_FRAME}">
          <img src="{COMMENT_FRAME}">
        </picture>
      </div>
      <a href="https://steamcommunity.com/id/komentator">
        <img src="https://avatars.akamai.steamstatic.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa_medium.jpg"
             srcset="https://avatars.akamai.steamstatic.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.jpg 1x, https://avatars.akamai.steamstatic.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa_medium.jpg 2x">
      </a>
    </div>
    <a class="commentthread_author_link" href="https://steamcommunity.com/id/komentator">Komentator</a>
    <div class="commentthread_comment_text">Komentar</div>
  </div>
</div>
"""

DAILY_HTML = """
<div class="blotter_block">
  <div class="blotter_daily_rollup">
    <div class="blotter_daily_rollup_line">
      <div class="blotter_rollup_avatar">
        <div class="blotter_small_friend_block_container">
          <a href="https://steamcommunity.com/id/harian">
            <div class="blotter_playerAvatarSmall online">
              <img src="https://avatars.akamai.steamstatic.com/bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb.jpg">
            </div>
          </a>
        </div>
      </div>
      <span><a href="https://steamcommunity.com/id/harian"><strong>Harian</strong></a> owns a game</span>
    </div>
  </div>
</div>
"""


class AvatarTests(unittest.TestCase):
    def test_status_animated_avatar_and_frame(self):
        item = main.parse_blotter(STATUS_HTML)[0]
        self.assertEqual(item["avatar"], AVATAR_STATIC)
        self.assertEqual(item["avatarAnimated"], AVATAR_ANIMATED)
        self.assertEqual(item["avatarFrame"], FRAME_ANIMATED)
        self.assertEqual(item["avatarFrameStatic"], FRAME_STATIC)
        self.assertEqual(item["profileUrl"], "https://steamcommunity.com/id/teman/")

    def test_comment_frame_and_static_avatar(self):
        comment = main.parse_blotter(STATUS_HTML)[0]["comments"][0]
        self.assertEqual(comment["avatarFrame"], COMMENT_FRAME)
        self.assertNotIn("avatarFrameStatic", comment)
        self.assertNotIn("avatarAnimated", comment)
        self.assertTrue(comment["avatar"].endswith("_medium.jpg"))

    def test_daily_markup_without_frame_stays_static(self):
        item = main.parse_blotter(DAILY_HTML)[0]
        entry = item["daily"][0]
        self.assertTrue(entry["avatar"].endswith(".jpg"))
        self.assertNotIn("avatarAnimated", entry)
        self.assertNotIn("avatarFrame", entry)

    def test_unsafe_profile_item_urls_rejected(self):
        cases = [
            "https://evil.example/community_assets/images/items/1/" + "a" * 40 + ".png",
            "https://shared.akamai.steamstatic.com/other/1/" + "a" * 40 + ".png",
            "https://shared.akamai.steamstatic.com/community_assets/images/items/1/nothex.png",
            "https://shared.akamai.steamstatic.com/community_assets/images/items/1/"
            + "a" * 40
            + ".png?next=evil",
            "javascript:alert(1)",
        ]
        for url in cases:
            with self.subTest(url=url):
                self.assertEqual(
                    main.safe_profile_item_image(url, ("png", "gif", "webp")), ""
                )


if __name__ == "__main__":
    unittest.main()
