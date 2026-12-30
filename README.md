# Friend Activity

![Friend Activity preview](assets/preview.svg)

Friend Activity is a native Decky Loader plugin that shows the Steam Community Friend Activity feed in the Quick Access Menu and in Decky Loader. It renders the feed as native Decky cards instead of opening a web page.

## Screenshot

<p align="center">
  <img src="assets/screenshot.svg" alt="Friend Activity home panel in the Quick Access Menu" width="360">
</p>

Account names and avatars in the screenshot are anonymized.

## Features

- Chronological friend activity, group announcements, screenshots, artwork, reviews, favorite published items, ownership updates, achievements, and daily activity
- GitHub release update notifications with a user confirmed in plugin update flow
- Rate up and remove Rate up directly
- Read and send comments, with immediate display after sending
- Post a status with an optional Steam game tag
- Delete your own status posts and comments
- Open games in the Steam Store, profiles in Steam, and caption links in the built in Steam browser
- View screenshots and artwork in a popup
- Search Steam games for status tags
- Indonesian, English, or system language
- Optional Quick Access Menu tab with adjustable position
- D-pad navigation and fast analog stick scrolling
- Steam avatar frames and animated avatars when the feed provides them, with static fallbacks and reduced motion support

## Installation

Install Friend Activity from DeckyHub when listed, or download the plugin ZIP from the GitHub Releases page and install it through Decky Loader Developer settings.

## Security and privacy

Friend Activity uses the Steam Community session already signed in to the Steam client on the device. It does not ask for or store a password, cookie, token, session identifier, or API key.

The Python backend talks only to Steam client debugging on loopback. Community requests are locked to steamcommunity.com. The session identifier is read and used inside the authenticated Steam Community view for actions such as Rate up, comments, status posts, and deletions. It is never returned to the plugin frontend, written to plugin files, or logged.

Feed HTML is parsed into text and Steam hosted images. Raw feed HTML is not rendered. Caption links are limited to HTTP and HTTPS addresses without embedded credentials. Steam catalog search for game tags uses a public Steam endpoint without account credentials.

The updater checks only the latest stable release from destradess/friend-activity-decky through the GitHub API. It never installs silently. After the user presses Update, the backend downloads the matching release ZIP, verifies the GitHub SHA-256 digest and plugin structure, backs up settings and the current release ZIP for rollback, then hands the verified local ZIP to Decky Loader for its own confirmation, installation, and hot reload.

The backend reads the local Steam virtual joystick only while the Friend Activity home panel is visible, so the analog sticks can scroll the feed quickly. It stops when the panel is hidden.

## Compatibility

Friend Activity was developed and verified on a ROG Xbox Ally X running SteamOS with Decky Loader. It uses standard Decky interfaces, but Steam Deck hardware testing is still welcome through GitHub Issues.

## Development

```bash
npm ci
npm run build
```

The release workflow builds the frontend, packages one Decky plugin ZIP, and publishes it to GitHub Releases.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

Friend Activity is an unofficial community plugin and is not affiliated with Valve or Steam.
