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
        DECKY_PLUGIN_VERSION="1.2.8",
    ),
)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main


STATUS_HTML = """
<div class="blotter_block">
  <div class="blotter_author_block">
    <div class="blotter_avatar_holder">
      <a href="https://steamcommunity.com/id/teman">
        <img src="https://avatars.akamai.steamstatic.com/example_medium.jpg">
      </a>
    </div>
    <div><a href="https://steamcommunity.com/id/teman">Teman</a> posted a status</div>
  </div>
  <div class="blotter_statuspost_text">Baris pertama 😀 <img src="https://community.fastly.steamstatic.com/economy/emoticon/steamhappy" alt=":steamhappy:" title="Steam Happy" class="emoticon"><br>Baris kedua<br><br>Paragraf kedua <a href="https://steamcommunity.com/linkfilter/?u=https%3A%2F%2Fexample.com%2Faman">tautan<br>aman</a> <img src="http://steamcommunity-a.akamaihd.net/economy/emoticon/questionmark" alt=":questionmark:" class="emoticon"><br><br><br>Paragraf ketiga <img src="https://evil.example/economy/emoticon/steamhappy" alt=":steamhappy:" class="emoticon"><script>alert(1)</script><img src="x" onerror="alert(2)"></div>
  <div class="commentthread_comment" id="comment_123">
    <a class="commentthread_author_link" href="https://steamcommunity.com/id/komentator">Komentator</a>
    <div class="commentthread_comment_text">Komentar pertama 🎮 <img src="https://community.akamai.steamstatic.com/economy/emoticon/D" alt=":D:" title="Senyum" class="emoticon"><br>baris berikutnya<br><br>Paragraf komentar</div>
    <span class="commentthread_comment_timestamp">baru saja</span>
  </div>
</div>
"""


class CaptionTests(unittest.TestCase):
    def parse_one(self, html=STATUS_HTML):
        items = main.parse_blotter(html)
        self.assertEqual(len(items), 1)
        return items[0]

    def test_status_single_and_double_enter_with_emoticons_and_link(self):
        item = self.parse_one()
        self.assertEqual(
            item["body"],
            "Baris pertama 😀 :steamhappy:\n"
            "Baris kedua\n\n"
            "Paragraf kedua tautan\n"
            "aman :questionmark:\n\n"
            "Paragraf ketiga :steamhappy:",
        )
        self.assertNotIn("alert", item["body"])
        self.assertEqual(
            item["links"],
            [{"text": "tautan\naman", "url": "https://example.com/aman"}],
        )
        self.assertEqual(
            item["emoticons"],
            [
                {
                    "alt": ":steamhappy:",
                    "title": "Steam Happy",
                    "src": "https://community.fastly.steamstatic.com/economy/emoticon/steamhappy",
                },
                {
                    "alt": ":questionmark:",
                    "title": ":questionmark:",
                    "src": "https://steamcommunity-a.akamaihd.net/economy/emoticon/questionmark",
                },
            ],
        )

    def test_comment_single_and_double_enter_with_emoticon(self):
        item = self.parse_one()
        self.assertEqual(len(item["comments"]), 1)
        comment = item["comments"][0]
        self.assertEqual(
            comment["text"],
            "Komentar pertama 🎮 :D:\nbaris berikutnya\n\nParagraf komentar",
        )
        self.assertEqual(
            comment["emoticons"],
            [
                {
                    "alt": ":D:",
                    "title": "Senyum",
                    "src": "https://community.akamai.steamstatic.com/economy/emoticon/D",
                }
            ],
        )

    def test_announcement_cleanup_preserves_paragraph_blank_line(self):
        self.assertEqual(
            main.clean_group_announcement_body(
                "Paragraf satu\n\nParagraf dua\n\n12\nsuka"
            ),
            "Paragraf satu\n\nParagraf dua",
        )

    def test_announcement_rate_widget_tail_removed(self):
        body = (
            "The Survivalists\n"
            "Epic Games daily giveaway\n"
            "https://store.epicgames.com/p/the-survivalists\n"
            "64\nRate up\n64 people rated this up"
        )
        self.assertEqual(
            main.clean_group_announcement_body(body),
            "The Survivalists\n"
            "Epic Games daily giveaway\n"
            "https://store.epicgames.com/p/the-survivalists",
        )
        self.assertEqual(
            main.clean_group_announcement_body("Isi\n\n12\nRate up"),
            "Isi",
        )
        self.assertEqual(
            main.clean_group_announcement_body("Isi\n64 orang memberi rate up"),
            "Isi",
        )
        self.assertEqual(
            main.announcement_voters_text(body),
            "64 people rated this up",
        )

    def test_announcement_keeps_small_voters_text_for_button_row(self):
        item = self.parse_one(
            """
            <div class="blotter_block">
              <div class="blotter_group_announcement_header_text">
                GrabFreeGames
                Announcement
              </div>
              <div class="blotter_group_announcement_content">
                Epic The Survivalists<br>
                Giveaway<br>
                64<br>
                Rate up<br>
                64 people rated this up
              </div>
              <span id="VotesUpCount_123">64</span>
              <a onclick="RateAnnouncement('https://steamcommunity.com/groups/example/announcements/detail/123', '123', true, 456)">Rate up</a>
            </div>
            """
        )
        self.assertEqual(item["body"], "Epic The Survivalists\n\nGiveaway")
        self.assertEqual(item["voters"], "64 people rated this up")
        self.assertEqual(item["voteCount"], 64)
        self.assertEqual(item["vote"]["kind"], "announcement")

    def test_unsafe_emoticon_hosts_and_paths_rejected(self):
        cases = [
            '<img class="emoticon" alt=":steamhappy:" src="https://evil.example/economy/emoticon/steamhappy">',
            '<img class="emoticon" alt=":steamhappy:" src="https://community.fastly.steamstatic.com/economy/emoticon/other">',
            '<img class="emoticon" alt=":steamhappy:" src="javascript:alert(1)">',
            '<img alt=":steamhappy:" src="https://community.fastly.steamstatic.com/economy/emoticon/steamhappy">',
        ]
        for html in cases:
            with self.subTest(html=html):
                parser = main.DOMParser()
                parser.feed(html)
                img = main.find_first(parser.root, main.by_tag("img"))
                self.assertIsNone(main.safe_emoticon(img))


if __name__ == "__main__":
    unittest.main()
