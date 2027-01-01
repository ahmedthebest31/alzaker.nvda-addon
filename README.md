# Alzaker

[![downloads: 8.7k](https://img.shields.io/github/downloads/ahmedthebest31/alzaker.nvda-addon/total)](https://github.com/ahmedthebest31/alzaker.nvda-addon/releases)
[![build: passing](https://github.com/ahmedthebest31/alzaker.nvda-addon/actions/workflows/build_addon.yml/badge.svg)](https://github.com/ahmedthebest31/alzaker.nvda-addon/actions/workflows/build_addon.yml)
[![License: GPL v2](https://img.shields.io/badge/License-GPL%20v2-blue.svg)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)
[![NVDA: 2019.3+](https://img.shields.io/badge/NVDA-2019.3%2B-brightgreen.svg)](https://www.nvaccess.org/download/)

Alzaker is an NVDA screen reader add-on that reminds users of Islamic remembrances. Users can receive these reminders in multiple ways: spoken, audio, and Windows notifications, randomly at a user-specified interval.

## 🌟 Features

- **Speak Now**: `NVDA+Alt+Z` speaks a random dhikr immediately. Reminders are switched on and off in `NVDA menu > Preferences > Settings > Alzaker`, together with the interval, the reminder type and the volume. The shortcuts can be changed under `NVDA menu > Preferences > Input gestures > Alzaker`.
- **Settings Page**: Choose spoken TTS, recorded audio or Windows notifications for the reminders, and set the interval between them.
- **Copy to Clipboard**: Copy the last spoken remembrance to the system clipboard with `NVDA+Alt+X`. When a recorded audio reminder plays, the text copied is that recording's own dhikr.
- **Tasbih Counter**: Count with `NVDA+Alt+C`. The number is spoken as you go, and when you reach your target (33 by default) a sound plays, NVDA says you reached it, and the counter starts again from zero. The target and the sound are on the same settings page.
- **Notification Fallback**: A Windows notification reminder stays on screen for its normal time. If the notification cannot be shown, NVDA speaks the dhikr instead.
- **Compatibility**: Runs on NVDA 2019.3 and newer, on Windows.
- **Multilingual**: The interface follows NVDA's language, in English or Arabic.

## Installation

### Direct Installation (NVDA Version 2023.2+)

For users on NVDA 2023.2 or newer:
- Navigate to the Add-on store.
- Search for "alzaker" and install.

### Manual Installation (For Older Versions)

1. Visit the [Releases](https://github.com/ahmedthebest31/alzaker.nvda-addon/releases/) section and download the latest release.
2. Open the downloaded add-on file and confirm the installation with "OK".
3. NVDA will restart automatically. Enjoy the enhanced reminders with Alzaker!

## Alzaker on Android

Alzaker is also a phone app, and it is not just the same features: it has everything this add-on does and much more, including a complete adhkar library. Free, open source, 3 MB.

<a href="https://play.google.com/store/apps/details?id=com.ahmedsamy.alzaker">
  <img alt="Get it on Google Play" src="https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png" width="250" />
</a>

- Google Play: [الذاكر - رفيقك في ذكر الله](https://play.google.com/store/apps/details?id=com.ahmedsamy.alzaker)
- Source code: [Alzaker-Android](https://github.com/ahmedthebest31/Alzaker-Android)

## Development

The add-on is plain Python, and the tests do not need NVDA, a display or an audio device.

- Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/).
- `uv sync` installs the tooling.
- `uv run pytest tests` runs the suite.
- `uv run ruff check alzaker tests` and `uv run ruff format alzaker tests` keep it clean.

Continuous integration runs the lint, the format check and the tests on every push and pull request, then builds the `.nvda-addon` file and its checksum. A tag starting with `v` publishes that build as a release and submits it to the NVDA add-on store.

The interface strings live in `alzaker/locale/`. Edit `alzaker/locale/ar/LC_MESSAGES/nvda.po` and compile it to `nvda.mo` next to it.

`alzaker/globalPlugins/alzaker/resources/audio_texts.json` maps each recorded reminder to its own dhikr text, as `{"1.wav": "the dhikr that recording says", ...}`. A recording with no entry there leaves nothing to copy, rather than copying another dhikr.

## Contributing

Contributions to this project are welcome! If you find a bug, have an idea for an improvement, or want to contribute in any other way, please feel free to open an issue or submit a pull request.

## License

This project is licensed under the [GNU General Public License, version 2](LICENSE).
