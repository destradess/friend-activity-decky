# Friend Activity v1.2.0

- Added a safe GitHub release updater for Friend Activity.
- Settings now has an Update settings section above the plugin version, showing the latest update version and a Check for update button.
- When an update is available, Settings shows a concise plain text banner with the latest release notes and an Update button.
- When no update is available, Settings says the plugin is already on the latest version.
- Home stays clean. The settings gear gets a small exclamation badge only when an update is available, in both QAM and Decky Loader.
- Updates install only after the user presses Update and confirms the Decky Loader dialog. There is no silent auto update.
- The updater checks only destradess/friend-activity-decky, verifies the release ZIP SHA-256 digest and plugin structure, rejects unsafe ZIP entries, backs up settings and the current release ZIP for rollback, and uses Decky Loader for installation and hot reload.
- Fixed favorite published items in Friend Activity, including screenshots, artwork, Workshop items, guides, reviews, collections, videos, and other published files.
- Favorite items now show the thumbnail, title, description, creator, game, Rate count, and comments when Steam provides them.
- Screenshot and artwork favorites open in the image popup. Other published items open in the Steam browser.
- Verified on ROG Xbox Ally X running SteamOS with Decky Loader v4.0.0.
- Steam Deck hardware testing is still welcome through GitHub Issues.
