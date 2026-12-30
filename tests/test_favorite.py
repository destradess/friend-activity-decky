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
        DECKY_PLUGIN_VERSION="1.2.0",
    ),
)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main


def favorite_block(
    kind_text="A Screenshot of DOOM Eternal",
    title="YEAH, YEAH... WAKE ME UP WHEN YOU'RE DONE!",
    creator="CMDR. STEFFA XMAS™",
    creator_url="",
    description="",
    appid="782330",
    item_id="3865872842",
    extra="",
):
    creator_html = (
        f'<a href="{creator_url}">{creator}</a>' if creator_url else creator
    )
    return f"""
<div class="blotter_block">
  <div class="blotter_workshopitempublished blotter_entry" data-appid="{appid}">
    <div class="blotter_author_block">
      <div class="blotter_avatar_holder">
        <a href="https://steamcommunity.com/id/fgroeger">
          <img src="https://avatars.akamai.steamstatic.com/example_medium.jpg">
        </a>
      </div>
      <div><a href="https://steamcommunity.com/id/fgroeger">Godfather GER</a></div>
      <div>added an item to their favorites</div>
    </div>
    <div class="blotter_workshopitem artwork">
      <div class="blotter_workshopitem_metadata">
        <a href="https://steamcommunity.com/sharedfiles/filedetails/?id={item_id}"
           class="dynamiclink_box modalContentLink ugc"
           data-appid="{appid}" data-publishedfileid="{item_id}">
          <img class="dynamiclink_preview"
               src="https://images.steamusercontent.com/ugc/1/ABC/?imw=37&amp;imh=88&amp;ima=fit&amp;letterbox=true">
          <div class="dynamiclink_content">
            <div class="dynamiclink_name">{title}</div>
            <div><span class="dynamiclink_type">{kind_text}</span></div>
            <div class="dynamiclink_author">By:
              <span class="dynamiclink_authorname">{creator_html}</span>
            </div>
            <div class="dynamiclink_description">{description}</div>
          </div>
        </a>
      </div>
    </div>
    <div class="blotter_control_container">
      <a onclick="return VoteUp({item_id});" class="active">Rate up</a>
      <span class="blotter_voters_names">165 people rated this up</span>
    </div>
    {extra}
  </div>
</div>
"""


class FavoriteTests(unittest.TestCase):
    def parse_one(self, html):
        items = main.parse_blotter(html)
        self.assertEqual(len(items), 1)
        return items[0]

    def test_favorite_screenshot_example(self):
        item = self.parse_one(favorite_block())
        self.assertTrue(item["favorite"])
        self.assertTrue(item["screenshot"])
        self.assertFalse(item["artwork"])
        self.assertEqual(item["author"], "Godfather GER")
        self.assertIn("WAKE ME UP", item["title"])
        self.assertEqual(item["publishedItem"]["kind"], "screenshot")
        self.assertEqual(item["publishedItem"]["creator"], "CMDR. STEFFA XMAS™")
        self.assertEqual(item["publishedItem"]["gameName"], "DOOM Eternal")
        self.assertEqual(item["publishedItem"]["gameAppid"], "782330")
        self.assertEqual(item["voteCount"], 165)
        self.assertEqual(item["vote"]["kind"], "publishedfile")
        self.assertIn("imw=640", item["images"][0])
        self.assertEqual(item["games"][0]["name"], "DOOM Eternal")

    def test_favorite_kinds_creator_link_description_comments(self):
        cases = [
            ("An Artwork for Hades", "artwork"),
            ("A Workshop Item for Portal 2", "workshop"),
            ("A Guide for Stardew Valley", "guide"),
            ("A Review of Balatro", "review"),
            ("A Collection for Counter-Strike 2", "collection"),
        ]
        comments = """
        <div id="commentthread_PublishedFile_3865872842_area">
          <div id="commentthread_PublishedFile_3865872842_totalcount">2</div>
        </div>
        """
        for type_text, kind in cases:
            with self.subTest(kind=kind):
                item = self.parse_one(
                    favorite_block(
                        kind_text=type_text,
                        title=f"Favorite {kind}",
                        creator="Creator Name",
                        creator_url="https://steamcommunity.com/profiles/76561198000000000",
                        description="Deskripsi item favorit.",
                        extra=comments,
                    )
                )
                self.assertEqual(item["publishedItem"]["kind"], kind)
                self.assertEqual(item["body"], "Deskripsi item favorit.")
                self.assertEqual(
                    item["publishedItem"]["creatorUrl"],
                    "https://steamcommunity.com/profiles/76561198000000000/",
                )
                self.assertEqual(
                    item["thread"], "PublishedFile_3865872842"
                )
                self.assertEqual(item["commentCount"], 2)

    def test_unsafe_published_url_rejected(self):
        html = favorite_block().replace(
            "https://steamcommunity.com/sharedfiles/filedetails/?id=3865872842",
            "https://example.com/sharedfiles/filedetails/?id=3865872842",
        )
        item = self.parse_one(html)
        self.assertEqual(item["publishedItem"]["url"], "")


if __name__ == "__main__":
    unittest.main()
