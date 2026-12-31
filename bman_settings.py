"""Bman Downloader settings for the coder.

Everything the app is set up with in code: which archive.org items it uses, default
limits, cache times, GitHub repos and update URLs. The app reads these when it starts;
rebuild the exe after changing any of them.

These are not the settings users change in the app (those are saved per user in
core\\app_settings.json). Defaults here are what a new user starts with.

The Retro Downloader has its own settings in retro\\bman_core.py.
"""


# ============================================================================
# APP VERSION AND UPDATES
# ============================================================================
# Raise APP_VERSION for every release and set the same number in version.json on GitHub.

APP_VERSION = "2.10"

# What changed in each version (the "What's New" popup) lives in changelog.json, not here.
# Edit changelog.json in the repo on GitHub: the app downloads it the first time it opens
# after an update, so notes can be added or fixed without a new release. If GitHub can't
# be reached it uses the changelog.json next to the app, then the "notes" in version.json.
CHANGELOG_URL = "https://raw.githubusercontent.com/BmanGames024/bman-downloader/refs/heads/main/changelog.json"
CHANGELOG_FILE = "changelog.json"      # local copy, next to the .py files (or bundled in the exe)
CHANGELOG_TIMEOUT = 5                  # seconds to wait for GitHub before using the local copy

# version.json the app checks for updates (version, url, sha256, notes)
UPDATE_MANIFEST_URL = "https://raw.githubusercontent.com/BmanGames024/bman-downloader/refs/heads/main/version.json"

# a downloaded update smaller than this is treated as broken
MIN_UPDATE_BYTES = 5 * 1024 * 1024

# tries to download an update before giving up
UPDATE_DOWNLOAD_ATTEMPTS = 3

# Running from the .py files (Mac, Linux, or Windows without the exe): the update
# installs the "Source code (zip)" of the same GitHub release instead of the exe.
# version.json may set "source_url" (and "source_sha256") to point somewhere else.
SOURCE_UPDATE_REPO = "BmanGames024/bman-downloader"

# a downloaded source zip smaller than this is treated as broken
MIN_SOURCE_UPDATE_BYTES = 100 * 1024


# ============================================================================
# ARCHIVE.ORG SOURCES
# ============================================================================
# Every archive.org item the game list is built from.
#   True  = its games can be converted (GOD / XEX options shown)
#   False = downloaded / extracted / uploaded as they are

ARCHIVE_SOURCES = {
    "XBOX_360_XBLA": False,
    "mxogcxpt2-xbox-ztm": False,
    "mxogcxo": False,
    "mxogcx-xbox-ztm": False,
    "XBOX_360_1": True,
    "XBOX_360_2": True,
    "XBOX_360_3": True,
    "XBOX_360_4": True,
    "XBOX_360_5": True,
    "XBOX_360_6": True,
    "xbox_360_indie_games": False,
    "XBOX_360_DLC_1": False,
    "XBOX_360_DLC_2": False,
    "XBOX_360_DLC_3": False,
    "XBOX_360_DLC_4": False,
    "XBOX_360_DLC_5": False,
    "XBOX_360_DLC_6": False,
    "XBOX_360_1_OTHER": True,
    "total-miner-forge-v-2.5": False,
    "castle-miner-z_202605": False,
    "call-of-duty-black-ops-2-dlc-5": False,
    "gta-v-online-dlc": False,
    "Bman-Downloader-Extras": False,
}

# title ID content (XBLA, DLC, indie...): only the title ID folder is uploaded, to
# Content\0000000000000000\, with no upload folder to pick
CONTENT_SOURCES = frozenset({
    "XBOX_360_XBLA",
    "xbox_360_indie_games",
    "XBOX_360_DLC_1",
    "XBOX_360_DLC_2",
    "XBOX_360_DLC_3",
    "XBOX_360_DLC_4",
    "XBOX_360_DLC_5",
    "XBOX_360_DLC_6",
    "castle-miner-z_202605",
    "gta-v-online-dlc",
    "total-miner-forge-v-2.5",
})

# original Xbox games (covers and compatibility info come from the OG Xbox lists)
OG_XBOX_SOURCES = frozenset({
    "mxogcxpt2-xbox-ztm",
    "mxogcxo",
    "mxogcx-xbox-ztm",
})

# indie games: extracted into <title ID>\00000002\ (see arrange_indie_content)
INDIE_SOURCE = "xbox_360_indie_games"

INDIE_TITLE_ID = "584E07D2"              # every XNA indie game; used when the zip name has none

# content type folder indie games go in
INDIE_CONTENT_TYPE = "00000002"

# Themes tab
THEME_SOURCE = "xbox_360_themes"

# Gamer Pictures tab
GAMERPIC_SOURCE = "xbox_360_gamer_pictures"

# theme wallpaper previews
WALLPAPER_SOURCE = "xbox360-theme-wallpapers-zip"

# Themes / Gamer Pictures: when a download holds no recognisable package, files
# with these endings are never pushed to the console.
CATALOG_JUNK_SUFFIXES = (".txt", ".nfo", ".diz", ".sfv", ".md5", ".url", ".htm", ".html", ".ini",
                         ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".db", ".md", ".pdf")

# files in a source with these endings are never listed as games
EXCLUDED_EXTENSIONS = (".xml", ".sqlite", ".torrent")

# Misspelt names in the archive.org files. Only what the app SHOWS is fixed (game
# list, search, details, downloads, collections, cover matching) - downloads still
# use the real file name, so nothing breaks. Left = the wrong spelling as it is in
# the file name, right = what to show instead. Matched as whole words, any case;
# longer entries win over shorter ones, so a phrase can fix a word in context.
NAME_FIXES = {
    # phrases (only fixed where the words appear together)
    "Monster vs Allien": "Monsters vs Aliens",
    "Saint Row": "Saints Row",
    "Skylander Giants": "Skylanders Giants",
    "Biggest Looser": "Biggest Loser",
    "Transformer the Game": "Transformers The Game",
    "Science of Evi": "Science of Evil",
    "Hot Imports Nights": "Hot Import Nights",
    "Master Historic": "Masters Historic",
    "Especial Edition": "Special Edition",
    "Ninja Strom": "Ninja Storm",
    "Roque Warrior": "Rogue Warrior",
    "Ghost Recond": "Ghost Recon",
    # Xbox 360 games
    "Arkam": "Arkham",
    "Galatic": "Galactic",
    "Comando": "Commando",
    "Colletion": "Collection",
    "Erisen": "Arisen",
    "Figth": "Fight",
    "Fantay": "Fantasy",
    "Oddisey": "Odyssey",
    "Kingom": "Kingdom",
    "Airbone": "Airborne",
    "Undecover": "Undercover",
    "Ninga": "Ninja",
    "Samuai": "Samurai",
    "Redemtion": "Redemption",
    "Gerrilla": "Guerrilla",
    "Rubgy": "Rugby",
    "Thrid": "Third",
    "Darknees": "Darkness",
    "Aniversary": "Anniversary",
    "Whell": "Wheel",
    # Xbox Live Arcade
    "Kingdomm": "Kingdom",
    "Alteread": "Altered",
    "Arcarde": "Arcade",
    "Castelvania": "Castlevania",
    # DLC
    "Continum": "Continuum",
    "Revivied": "Revived",
    "rosterr": "roster",
    "Mushihimesame": "Mushihimesama",
    "Onechambara": "Onechanbara",
    "Conteplation": "Contemplation",
    "Oeyster": "Öyster",
    "Ferarri": "Ferrari",
    "Instinc": "Instinct",
    # single items (Bman-Downloader-Extras, CastleMiner Z)
    "warefare": "warfare",
    "Architech": "Architect",
    "lastest": "latest",
}


# ============================================================================
# ARCHIVE.ORG CONNECTION
# ============================================================================

ARCHIVE_BASE_URL = "https://archive.org"

ARCHIVE_S3_BASE_URL = "https://s3.us.archive.org"

# page where users get their S3 API keys
ARCHIVE_S3_KEYS_URL = "https://archive.org/account/s3.php"

ARCHIVE_METADATA_URL = "https://archive.org/metadata"

# browser user agent sent to archive.org
SPOOF = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

# seconds the S3 key check waits for archive.org to answer (both apps)
ARCHIVE_KEY_CHECK_TIMEOUT = 20


# ============================================================================
# GAME LIST CACHE (archive.org)
# ============================================================================

INDEX_CACHE_TTL_SECONDS = 7 * 24 * 60 * 60     # archive.org game list: refreshed once a week

# retry sooner when some sources failed last time
INDEX_CACHE_PARTIAL_TTL_SECONDS = 15 * 60

INDEX_FETCH_TIMEOUT = 12        # seconds per archive.org source

# sources fetched at the same time
INDEX_FETCH_WORKERS = 6

CATALOG_CACHE_TTL_SECONDS = 7 * 24 * 60 * 60   # archive.org themes / gamer pictures: once a week


# ============================================================================
# DOWNLOADS
# ============================================================================
# Defaults for Settings > Downloads (each user can change them there).

# parallel connections per file
DEFAULT_MAX_SEGMENTS = 32

# work chunk size
DEFAULT_MIN_SEGMENT_MB = 8

# files smaller than this use one connection
DEFAULT_SEGMENT_MIN_FILE_MB = 16

# retries per chunk
DEFAULT_MAX_RETRIES = 5

# seconds; attempt N waits backoff x 2^N
DEFAULT_RETRY_BACKOFF = 1.5

# (minimum, maximum, step) of each slider in Settings > Downloads
DOWNLOAD_SETTING_RANGES = {
    "max_segments": (1, 128, 1),
    "min_segment_mb": (1, 128, 1),
    "segment_min_file_mb": (1, 256, 1),
    "max_retries": (1, 15, 1),
    "retry_backoff": (0.5, 5.0, 0.5),
}

# When a download gets stuck (both apps; not in Settings > Downloads).
# Near the end of a download, connections with nothing left to fetch help with
# what is still coming in; these decide when a piece counts as stuck.

# seconds a piece that was receiving data can get nothing before another
# connection takes over the rest of it (counts as one of its retries)
DOWNLOAD_TAIL_STALL_SECONDS = 10.0

# seconds a request archive.org has not answered at all may wait before it is
# handed to another connection (archive.org can take many seconds when busy)
DOWNLOAD_TAIL_NO_REPLY_SECONDS = 45.0

# seconds a connection may receive nothing before it gives up and retries
DOWNLOAD_STALL_TIMEOUT = 30

# seconds with no data on any connection before the download stops with
# "archive.org stopped sending data - try again later"
DOWNLOAD_NO_DATA_LIMIT = 180.0



# ============================================================================
# HIDDEN PALACE (Xbox 360 prototypes, hiddenpalace.org)
# ============================================================================
# The Hidden Palace tab (shown with Settings > "Show the Hidden Palace tab").
# Its games are the pages in this wiki category; each page's {{Download}} file
# is fetched from Hidden Palace's file server.

HIDDEN_PALACE_SITE = "https://hiddenpalace.org"
HIDDEN_PALACE_API = "https://hiddenpalace.org/w/api.php"
HIDDEN_PALACE_FILES = "https://files.hiddenpalace.org"
HIDDEN_PALACE_CATEGORY = "Category:Xbox 360 prototypes"

# the prototype list is kept on disk and refreshed once a week
# (Settings > Hidden Palace > Refresh Hidden Palace List does it straight away)
HIDDEN_PALACE_CACHE_TTL_SECONDS = 7 * 24 * 60 * 60

# connections per download from Hidden Palace. It is a small, donation-run site,
# so this stays low whatever "Parallel connections" is set to for archive.org.
HIDDEN_PALACE_MAX_CONNECTIONS = 4

# seconds to wait for the wiki's API to answer
HIDDEN_PALACE_API_TIMEOUT = 30


# ============================================================================
# DOWNLOADS TAB
# ============================================================================

DOWNLOAD_QUEUE_ROWS = 15     # queued downloads that get a row on the Downloads tab ahead of time

DOWNLOAD_PAGE_SIZE = 15      # downloaded files listed per page once there are more than this

DOWNLOAD_ROW_SLACK = 0      # just-finished rows allowed to linger before the page is tidied

CATALOG_PAGE_SIZE = 1000       # themes / gamer picture packs listed per page on their tabs


# ============================================================================
# FTP UPLOADS
# ============================================================================
# Defaults for Settings > FTP (each user can change them there).

DEFAULT_FTP_PORT = 21

DEFAULT_FTP_USER = "xbox"

DEFAULT_FTP_PASS = "xbox"

# seconds
DEFAULT_FTP_TIMEOUT = 15

# files uploaded at once
DEFAULT_FTP_PARALLEL = 4

# highest choice offered
MAX_FTP_PARALLEL = 4

FTP_BLOCK_SIZE = 1024 * 1024

# tries per file before an FTP upload gives up, and the pause before the first retry
# in seconds (doubles each time: 3, 6, 12...)
FTP_UPLOAD_ATTEMPTS = 4
FTP_RETRY_PAUSE = 3

# when the console drops the connection (Wi-Fi blip, its FTP server restarting), how
# many seconds to keep trying to get back in before the upload gives up
FTP_RECONNECT_WINDOW = 120

FTP_SOCKET_BUFFER = 4 * 1024 * 1024

FTP_PASSIVE_CONNECT_TIMEOUT = 5

# drive used when the console's drive can't be worked out
FTP_FALLBACK_DRIVE = "Hdd1"

# where uploads go until someone picks their own folder (new installs only - a folder
# someone already saved is kept). GOD games, DLC and other title ID content still go
# to Content/0000000000000000 by themselves.
DEFAULT_FTP_FOLDER = "/Hdd1/Games"


# ============================================================================
# WHERE UPLOADS GO (FTP and HDD)
# ============================================================================

# title ID content and GOD games always go to FORCED_CONTENT_SUBPATH
FORCE_TITLE_ID_TO_CONTENT = True

FORCED_CONTENT_SUBPATH = ("Content", "0000000000000000")

# how deep to look for title ID folders in an extracted game
# (content sources look 2 levels deeper)
CONTENT_SCAN_DEPTH = 6

# Content type folders that downloads sometimes ship NEXT TO the game's title ID
# folder instead of inside it. After extracting they are moved into place:
#   <game>\4156091D\  +  <game>\000B0000\   ->   <game>\4156091D\000B0000\
# (the title ID comes from the packages inside). Only add folders that belong
# straight inside a title ID folder - not 00000001 (saves go under a profile) or
# 00020000 / 00030000 (gamer pictures / themes are placed by their own code).
STRAY_CONTENT_TYPE_DIRS = ("000B0000", "00000002")   # title updates, DLC


# ============================================================================
# INSTALL DISCS
# ============================================================================
# Some multi-disc games have an "install disc": it isn't played, its data goes on the
# hard drive. Inside the ISO is Content\...\<title ID>\, and that title ID folder
# belongs in Content\0000000000000000\ on the console.
#
# True = every file listed below is ALWAYS handled like that, whatever was picked:
#   - the GOD / XEX choice is never shown or asked for it (single, bulk and
#     collection downloads, and the Downloads tab buttons)
#   - after downloading, its ISO is extracted, the title ID folder is found, and the
#     ISO is deleted (so GOD All / XEX All can never convert it)
#   - FTP / HDD uploads (and Upload All) send only the title ID folder to
#     Content\0000000000000000\, the same way GOD games and DLC go
# False = they are treated like any other game again.
FORCE_INSTALL_DISC_EXTRACT = True

# The install discs, by file name as it is on archive.org (the extension doesn't
# matter, capitals don't matter). Add or remove names here.
INSTALL_DISC_FILES = (
    "Alien Isolation [RF][DVD1].rar",
    "Call of Duty 10 Ghosts [RF][DVD2].rar",
    "Call Of Duty 11 Advanced Warfare [PAL][NTSCU][DVD1].rar",
    "Call Of Duty 11 Advanced Warfare [RF][DVD1].rar",
    "Call of Duty 11 Advanced Warfare [PAL][DVD1].rar",
    "Dragon Age Inquisition [RF][DVD1].rar",
    "Dragons Dogma Dark Erisen [RF][DVD2].rar",            # optional HD textures / Japanese voices
    "Forza 3 [NTSCU][DVD2].zip",
    "Forza 3 Ultimate Collection [PAL][DVD2].rar",
    "Forza 4 [NTSCU][DVD2].zip",
    "Forza 4 [PAL][DVD2].rar",
    "Forza Motorsport 4 [NTSCJ][DVD2].zip",
    "Grand Theft Auto 5 [RF][DVD1].zip",
    "Guitar Hero Live [RF][DVD2].zip",
    "Halo 4 [PAL][PL][DVD2].zip",
    "Halo 4 [RF][DVD2][SPA,ENG].zip",
    "Metal Gear Solid V The Phantom Pain [RF][DVD1].zip",
    "Middle-Earth Shadow of Mordor [RF][DVD1].zip",
    "Resident Evil  6 [RF][DVD2].zip",                     # voice-over (language) pack
    "The Crew [RF][DVD1].zip",
    "Watch Dogs [PAL][NTSCU][DVD1][ENG][BR].zip",
    "Watch Dogs [RF][DVD1].zip",
    "Wolfenstein The New Order [RF][DVD1].zip",
    # Not listed on purpose:
    #   Battlefield Hardline [RF][DVD1] - its install is also the multiplayer play disc
)

# Multi-disc games with more than one play disc - games you swap discs in (L.A. Noire,
# Mass Effect 2, Lost Odyssey, the Battlefield single-player / multiplayer discs...).
# Games with only one play disc plus an install or DLC disc (GTA V, Watch Dogs, Skyrim LE)
# are not listed: their play disc works as XEX too, so it keeps the normal choice.
# True = every file in MULTI_DISC_GOD_FILES is always converted to GOD: no XEX / Just
# Download choice is offered, and bulk downloads and XEX All convert them to GOD too.
# GOD keeps the discs together in one title ID folder, each named "(Disc N)" on the
# dashboard.
# False = they get the normal GOD / XEX choice again.
FORCE_MULTI_DISC_GOD = True

# The play discs, by file name as it is on archive.org (the extension doesn't matter,
# capitals don't matter). Add or remove names here. A file in INSTALL_DISC_FILES or
# DLC_DISC_FILES is never forced to GOD, even if it is listed here too.
MULTI_DISC_GOD_FILES = (
    "Adidas MiCoach [NTSCU][Kinect][DVD1].rar",
    "Adidas MiCoach [NTSCU][Kinect][DVD2].rar",
    "Adidas MiCoach [PAL][Kinect][DVD1].rar",
    "Adidas MiCoach [PAL][Kinect][DVD2].rar",
    "Assassins Creed III [RF] [DVD1].rar",
    "Assassins Creed III [RF] [DVD2].rar",
    "Assassins Creed IV Black Flag [RF][DVD1].rar",
    "Assassins Creed IV Black Flag [RF][DVD2].rar",
    "Batman Arkham Origins [RF][DVD1].rar",
    "Batman Arkham Origins [RF][DVD2].rar",
    "Battlefield 3 [PAL][NTSCU][DVD1].rar",
    "Battlefield 3 [PAL][NTSCU][DVD2].rar",
    "Battlefield 4 [PAL][NTSCU][DVD1].rar",
    "Battlefield 4 [PAL][NTSCU][DVD2].rar",
    "Battlefield Hardline [RF][DVD1].rar",
    "Battlefield Hardline [RF][DVD2].rar",
    "Blue Dragon [RF][DVD1].rar",
    "Blue Dragon [RF][DVD2].rar",
    "Blue Dragon [RF][DVD3].rar",
    "Castlevania Lords of Shadow [RF][DVD1].rar",
    "Castlevania Lords of Shadow [RF][DVD2].rar",
    "Dead Space 2 [PAL][DVD1].rar",
    "Dead Space 2 [PAL][DVD2].rar",
    "Dead Space 2 [RF][DVD1].rar",
    "Dead Space 2 [RF][DVD2].rar",
    "Dead Space 3 [PAL][NTSCU][DVD1].rar",
    "Dead Space 3 [PAL][NTSCU][DVD2].rar",
    "Deus Ex Human Revolution Directors Cut [RF][DVD1].rar",
    "Deus Ex Human Revolution Directors Cut [RF][DVD2].rar",
    "Final Fantay 13 [PAL][NTSCU][DVD1].rar",
    "Final Fantay 13 [PAL][NTSCU][DVD2].rar",
    "Final Fantay 13 [PAL][NTSCU][DVD3].rar",
    "Grand Theft Auto IV Complete Edition [NTSCJ][DVD1].zip",
    "Grand Theft Auto IV Complete Edition [NTSCJ][DVD2].zip",
    "Halo 3 ODST [RF][DVD1][ENG].zip",
    "Halo 3 ODST [RF][DVD1][MEX].zip",
    "Halo 3 ODST [RF][DVD1][SPA].rar",
    "Halo 3 ODST [RF][DVD2][ENG,SPA,MEX].rar",
    "Hitman HD Trilogy [RF][DVD1].rar",
    "Hitman HD Trilogy [RF][DVD2].rar",
    "Infinite Undiscovery [NTSCU][DVD1].zip",
    "Infinite Undiscovery [NTSCU][DVD2].zip",
    "Infinite Undiscovery [PAL][DVD1].zip",
    "Infinite Undiscovery [PAL][DVD2].zip",
    "Kinect Nat Geo TV [RF][Kinect][DVD1].zip",
    "Kinect Nat Geo TV [RF][Kinect][DVD2].zip",
    "Kinect Rush a Disney Pixar Adventure [RF][Kinect][DVD1].zip",
    "Kinect Rush a Disney Pixar Adventure [RF][Kinect][DVD2].zip",
    "Kinect Sesame Street TV [RF][Kinect][DVD1].zip",
    "Kinect Sesame Street TV [RF][Kinect][DVD2].zip",
    "L.A. Noire The Complete Edition [RF][DVD1].rar",
    "L.A. Noire The Complete Edition [RF][DVD2].rar",
    "L.A. Noire The Complete Edition [RF][DVD3].rar",
    "L.A. Noire The Complete Edition [RF][DVD4].rar",
    "Lost Oddisey [RF][DVD1].zip",
    "Lost Oddisey [RF][DVD2].zip",
    "Lost Oddisey [RF][DVD3].zip",
    "Lost Oddisey [RF][DVD4].zip",
    "Magna Carta 2 [NTSCU][DVD1].zip",
    "Magna Carta 2 [NTSCU][DVD2].zip",
    "MagnaCarta 2 [PAL][DVD1].zip",
    "MagnaCarta 2 [PAL][DVD2].zip",
    "Mass Effect 2 [RF][DVD1].zip",
    "Mass Effect 2 [RF][DVD2].zip",
    "Mass Effect 3 [RF][DVD1].rar",
    "Mass Effect 3 [RF][DVD2].rar",
    "Max Payne 3 [RF][DVD1].rar",
    "Max Payne 3 [RF][DVD2].rar",
    "Medal of Honor Warfighter [PAL][PL][DVD1].zip",
    "Medal of Honor Warfighter [PAL][PL][DVD2].zip",
    "Medal Of Honor Warfighter [RF][DVD1].rar",
    "Medal Of Honor Warfighter [RF][DVD2].rar",
    "Metal Gear Solid HD Coleccion [PAL][DVD1].zip",
    "Metal Gear Solid HD Coleccion [PAL][DVD2].zip",
    "Metal Gear Solid HD Collection [NTSCU][NTSCJ][DVD1].zip",
    "Metal Gear Solid HD Collection [NTSCU][NTSCJ][DVD2].zip",
    "Quake 4 [RF][DVD1].zip",
    "Quake 4 [RF][DVD2][Bonus].zip",
    "Rage [NTSCU][DVD1].zip",
    "Rage [NTSCU][DVD2].zip",
    "Rage [NTSCU][DVD3].zip",
    "Rage [PAL][DVD1].zip",
    "Rage [PAL][DVD2].zip",
    "Rage [PAL][DVD3].zip",
    "Red Dead Redemtion GOTY [RF][DVD1].zip",
    "Red Dead Redemtion GOTY [RF][DVD2].zip",
    "Splinter Cell Blacklist [PAL][DVD1][ENG][GER][ITA][POL].zip",
    "Splinter Cell Blacklist [PAL][DVD2][ENG][GER][ITA][POL].zip",
    "Splinter Cell Blacklist [RF][DVD1].zip",
    "Splinter Cell Blacklist [RF][DVD2].zip",
    "Star Ocean the last Hope [NTSCU][DVD1].zip",
    "Star Ocean the last Hope [NTSCU][DVD2].zip",
    "Star Ocean the last Hope [NTSCU][DVD3].zip",
    "Star Ocean the last Hope [PAL][DVD1].zip",
    "Star Ocean the last Hope [PAL][DVD2].zip",
    "Star Ocean the last Hope [PAL][DVD3].zip",
    "The Last Remnant [NTSCU][NTSCJ][DVD1].zip",
    "The Last Remnant [NTSCU][NTSCJ][DVD2].zip",
    "The Last Remnant [PAL][DVD1].zip",
    "The Last Remnant [PAL][DVD2].zip",
    "The Witcher 2 Assassins of Kings [PAL][PL][DVD1].zip",
    "The Witcher 2 Assassins of Kings [PAL][PL][DVD2].zip",
    "The Witcher 2 Assassins of Kings GOTY [NTSCU][DVD1].zip",
    "The Witcher 2 Assassins of Kings GOTY [NTSCU][DVD2].zip",
    "The Witcher 2 Assassins of Kings GOTY [PAL][DVD1].zip",
    "The Witcher 2 Assassins of Kings GOTY [PAL][DVD2].zip",
    "Wolfenstein The New Order [RF][DVD2].zip",
    "Wolfenstein The New Order [RF][DVD3].zip",
    "Wolfenstein The New Order [RF][DVD4].zip",
)

# DLC / add-on discs (a GOTY or Complete edition's second disc). Each is an installer:
# its DLC packages sit on the disc in Content\0000000000000000\FFED2000\, and running the
# disc on the console copies them into the game's folder.
# True = the app does that copy itself, whatever was picked: it extracts the ISO, reads
# each package's header for its game's title ID and content type, moves it to
# Content\0000000000000000\<title ID>\<content type>\ (DLC is 00000002), and uploads
# that. If any file on the disc isn't a package, nothing is moved and the ISO is kept.
# The disc's title update (title_update.bin) is left out.
# False = DLC discs get the normal GOD / XEX choice; run one on the console to install.
FORCE_DLC_DISC_EXTRACT = True

DLC_DISC_FILES = (
    "Batman Arkam City GOTY [RF] [DVD2].rar",
    "Bioshock GOTY [RF][DVD2].rar",
    "Bioshock 2 GOTY [RF][DVD2].rar",
    "Bioshock Infinite Complete Edition [RF][DVD2].rar",
    "Borderlands GOTY [RF][DVD2][DLC].rar",
    "Borderlands 2 GOTY [RF][DVD2][DLC].rar",
    "Borderlands [Triple Pack][RF][DVD2].rar",
    "Borderlands 2 [Triple Pack][RF][DVD2].rar",
    "Borderlands The Pre-Sequel [Triple Pack][RF][DVD2].rar",
    "Dark Souls II Scholar of the First Sin [RF][DVD2].rar",
    "Dishonored GOTY [PAL][DVD2].rar",
    "Dragon Age Origin Ultimate Edition [RF][DVD2].rar",
    "Fallout 3 GOTY [PAL][NTSCU][DVD2].rar",
    "Fallout 3 GOTY [PAL][NTSCU][DVD2][ENG].zip",
    "Fallout New Vegas Ultimate [PAL][NTSCU][DVD2][SPA,ENG].zip",
    "Ghost Recon Advanced Warfighter 2 Legacy Edition [RF][DVD2].rar",
    "Mafia 2 Directors Cut [PAL][DVD2][Polish][Czech].zip",
    "Saints Row 4 Game of the Century Edition [RF][DVD1].zip",     # disc 1 is the DLC disc here
    "Saints Row The Thrid Full Package [RF][DVD1].zip",     # disc 1 is the DLC installer here
    "Star Wars The Force Unleashed Ultimate Sith Edition [RF][DVD2].zip",
    "The Elder Scrolls Oblivion IV GOTY [PAL][DVD2][SPA].zip",
    "The Elder Scrolls Oblivion IV GOTY [PAL][NTSCU][DVD2][ENG].zip",
    "The Elder Scrolls V Skyrim LE [NTSCJ][DVD2].zip",
    "The Elder Scrolls V Skyrim Legendary Edition [PAL][NTSCU][DVD2][ENG].zip",
)


# ============================================================================
# HDD (direct-attached Xbox 360 drive)
# ============================================================================

DEFAULT_HDD_PARALLEL = 4

MAX_HDD_PARALLEL = 6

HDD_BLOCK_SIZE = 1024 * 1024

# normal drives: when the drive disconnects mid-copy (a USB stick dropping out),
# how many seconds to wait for it to come back, and how many tries each file gets
HDD_RECONNECT_WINDOW = 120
HDD_UPLOAD_ATTEMPTS = 3

# USB flash drives get one file at a time - several at once is what makes cheap
# sticks drop out. USB hard drives and internal drives aren't affected.
USB_STICK_ONE_AT_A_TIME = True

# how often the app checks whether the drive is plugged in
HDD_POLL_MS = 20000

# FATX file name limit
HDD_MAX_NAME = 42

# names this long get the 'pick a shorter name' prompt
HDD_RENAME_AT = 40

# name limit on a normal (non-FATX) drive
NORMAL_MAX_NAME = 255

# where hard drive uploads go until someone picks their own folder (new installs only)
DEFAULT_HDD_FOLDER = "/Games"

# quick picks in the HDD folder browser (FATX drive)
HDD_COMMON_PATHS = (
    ("Root", "/"),
    ("Games", "/Games"),
    ("Content/0's", "/Content/0000000000000000")
)

# quick picks in the HDD folder browser (normal drive)
HDD_COMMON_PATHS_NORMAL = (
    ("Root", "/"),
    ("Games", "/Games"),
    ("Content/0's", "/Content/0000000000000000")
)


# ============================================================================
# COVER ART
# ============================================================================

# GitHub repo the covers come from
COVER_REPO = "BmanGames024/OG-Xbox-and-360-Cover-Art"

COVER_REPO_BRANCH = "main"

COVER_REPO_OG_FOLDER = "Original Xbox Covers"

COVER_REPO_360_FOLDER = "Xbox 360 Covers"

COVER_REPO_INDEX_TTL_SECONDS = 24 * 60 * 60

COVER_REPO_TIMEOUT = (5, 15)                 # (connect, read) seconds

COVER_OFFLINE_PAUSE = 2 * 60                 # after a network failure, don't retry for a bit

COVER_MIN_MATCH_SCORE = 0.01                 # as dbox: any title sharing a real word; the best wins

COVER_NUMBER_MISMATCH = 0.85                 # "Halo 3" for "Halo 2" only if nothing better

COVER_PREFETCH_COUNT = 8

COVER_PREFETCH_WORKERS = 2

# MobCat's original Xbox game list (OG Xbox title info)
MOBCAT_BASE_URL = "https://raw.githubusercontent.com/MobCat/MobCats-original-xbox-game-list/main"

MOBCAT_INDEX_TTL_SECONDS = 7 * 24 * 60 * 60

MOBCAT_OFFLINE_PAUSE = 2 * 60        # after a network failure, don't retry for a bit

MOBCAT_TIMEOUT = 20

MOBCAT_MIN_MATCH_SCORE = 0.75        # below this, no cover beats the wrong cover

MOBCAT_MAIN_TITLE_WEIGHT = 0.9     # "Blinx 2" for "Blinx 2: Masters of Time & Space"


# ============================================================================
# COMMUNITY COLLECTIONS
# ============================================================================

COMMUNITY_REPO_OWNER = "BmanGames024"

COMMUNITY_REPO_NAME = "bman-community"

COMMUNITY_BRANCH = "main"

COMMUNITY_CACHE_TTL_SECONDS = 5 * 60

COMMUNITY_TIMEOUT = 20

# limits for a shared collection
COMMUNITY_MAX_GAMES = 5000

COMMUNITY_MAX_NAME = 80

COMMUNITY_MAX_DESCRIPTION = 400

# GitHub token used to submit community collections (split in parts).
# It is built into the exe, so anyone with the exe can extract it.
COMMUNITY_TOKEN_PARTS = (
    "github_pat_11AODNBHQ08ot3K0wdpd",
    "Dt_bVRAxwrutgChJRlRdqbkxCxgSvPM",
    "oturyTtn7yVi9yD6WCELRMWa06afIM5",
)


# ============================================================================
# GAMER PICTURES AND THEME WALLPAPERS
# ============================================================================

GAMERPICS_SITE = "https://xboxgamer.pics"

GAMERPICS_ASSETS = "https://assets.xboxgamer.pics/titles"

GAMERPICS_SITE_TTL_SECONDS = 7 * 24 * 60 * 60

GAMERPICS_IMAGE_CACHE_MAX = 800

WALLPAPER_TTL_SECONDS = 7 * 24 * 60 * 60

WALLPAPER_THUMB_SIZE = (480, 270)        # kept on disk; the strip shows them smaller

WALLPAPER_THUMB_DISK_MAX = 3000          # thumbnails kept on disk before the oldest go

WALLPAPER_THUMB_MEMORY_MAX = 200


# ============================================================================
# LOOK, LOGS AND UI TIMING
# ============================================================================

DEFAULT_ACCENT = "#1F6AA5"

# colour choices in Settings > Appearance
ACCENT_PRESETS = (
    ("Default blue", "#1F6AA5"),
    ("Sky", "#0284C7"),
    ("Cyan", "#0891B2"),
    ("Teal", "#0D9488"),
    ("Emerald", "#15803D"),
    ("Olive", "#4D7C0F"),
    ("Amber", "#B45309"),
    ("Orange", "#EA580C"),
    ("Red", "#B91C1C"),
    ("Rose", "#BE185D"),
    ("Pink", "#DB2777"),
    ("Purple", "#7C3AED"),
    ("Violet", "#6D28D9"),
    ("Indigo", "#4F46E5"),
    ("Steel", "#475569"),
    ("Graphite", "#52525B"),
)

# older log files in core\logs are deleted
LOG_FILES_TO_KEEP = 30

# lines kept in the Logs tab; older lines are dropped from the tab (the log file
# in core\logs still has everything). Keeps long sessions from slowing the app down.
LOG_VIEW_MAX_LINES = 5000

# how often background work is drawn on screen
UI_PUMP_MS = 60

UI_PUMP_BUDGET = 300

UI_PENDING_CAP = 5000
