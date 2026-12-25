<div align="center">

# <img width="652" height="168" alt="bmandl-pixelart-x4" src="https://github.com/user-attachments/assets/66108875-84a4-4bbc-95c4-d3a92a67dac2" />

![Platform](https://img.shields.io/badge/platform-Windows-0078D6?logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/built%20with-Python-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/github/v/release/BmanGames024/bman-downloader?label=latest)
![Stars](https://img.shields.io/github/stars/BmanGames024/bman-downloader?style=flat)
![Downloads](https://img.shields.io/github/downloads/BmanGames024/bman-downloader/total?style=flat)

<p>Join the Discord</p>
<a href="https://discord.gg/GJZAAFTc6h">
  <img width="220" height="220" alt="Discord" src="https://github.com/user-attachments/assets/9db630c6-9fde-4399-9115-9367d03211c6" />
</a>

</div>

Bman Downloader finds Xbox 360 and OG Xbox games on archive.org, plus Xbox 360 prototypes on Hidden Palace, downloads them, converts them, and can send them straight to your console.

## Install

### Windows
1. Grab the latest `BmanDownloader.exe` from the [Releases](https://github.com/BmanGames024/bman-downloader/releases/latest) page.
2. Run it. There's nothing to install.
3. The first start can take a minute while it caches the archive lists.
4. Go to Settings, press **Grab API Keys**, paste them in and hit **Save**.

### Mac / Linux
1. Download the source code and install 64-bit Python 3.10 to 3.14.
2. In a terminal, run `python3 -m pip install -r requirements.txt`
3. Run `python3 BmanDownloader.py`

## How to use it
1. Search for a game in the Library tab.
2. Pick GOD, Extract ISO (XEX), or Just Download.
3. If you want it sent to your console, set up FTP or your HDD in Settings and tick the upload box.
4. Hit Download. Progress shows in the Downloads tab and everything else goes to Logs.

## Features
- Converts ISOs to GOD or extracts them to a XEX folder, all built in.
- GOD All and XEX All to convert everything you've downloaded at once.
- Uploads over FTP to a modded 360 or OG Xbox, or writes directly to a 360 hard drive hooked up to your PC.
- Multi-disc games are handled for you. Install discs get extracted and their content goes to `Content\0000000000000000`, and games you swap discs in are always converted to GOD.
- One-click Xefu / HDD compatibility install for OG Xbox games.
- Collections, so you can share a list of games and your friends can grab them all at once.
- Retro Downloader, built into the same app, for older consoles like the NES, SNES, N64, PS1, PS2, GameCube, Wii and more.
- Hidden Palace tab for Xbox 360 prototypes from [hiddenpalace.org](https://hiddenpalace.org/Category:Xbox_360_prototypes). Turn it on in Settings > Hidden Palace, then search, download and upload prototypes like normal games. ISO builds are extracted to XEX for you. Only builds Hidden Palace has a download for can be downloaded.

## Disclaimer
This is for making and installing backups of games you own and preserving software on hardware you own. Follow the laws where you live. I don't host any game files. Everything comes from third-party archives.

All rights reserved, see LICENSE.md
