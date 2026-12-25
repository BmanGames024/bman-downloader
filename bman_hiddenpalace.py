"""Hidden Palace (hiddenpalace.org): Xbox 360 prototypes for the Hidden Palace tab.

The game list is the wiki category of Xbox 360 prototypes, read through the wiki's
own API and kept on disk for a week. Each prototype's page names its download in a
{{Download|file=...}} template; the file itself is on Hidden Palace's file server,
at the path MediaWiki gives every uploaded file.

Downloads go through the normal queue, into the normal downloads / extracted
folders, using the same download engine as archive.org (bman_core.Downloader) -
only where the file comes from differs, plus a low connection count for the site.
"""
from __future__ import annotations

import hashlib
import json
import queue
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

from curl_cffi import requests as curl_cffi_requests

from bman_settings import (
    HIDDEN_PALACE_SITE, HIDDEN_PALACE_API, HIDDEN_PALACE_FILES, HIDDEN_PALACE_CATEGORY,
    HIDDEN_PALACE_CACHE_TTL_SECONDS, HIDDEN_PALACE_MAX_CONNECTIONS, HIDDEN_PALACE_API_TIMEOUT,
    SPOOF,
)
from bman_core import (
    CORE_DIR, DownloadError, Downloader, Files, apply_download_settings, log_event,
    load_settings, save_settings, write_json_atomic, search_tokens, search_text_matches,
)

HP_SOURCE_TYPE = "hiddenpalace"          # Files.source_type of a Hidden Palace download
HP_SOURCE_LABEL = "Hidden Palace"        # shown as its source, like an archive.org item name
SHOW_HP_TAB_KEY = "show_hidden_palace"   # settings: show the Hidden Palace tab (off by default)
HP_CACHE_FILE = CORE_DIR / "hiddenpalace_index.json"


def hp_tab_enabled() -> bool:
    return bool(load_settings().get(SHOW_HP_TAB_KEY, False))


def set_hp_tab_enabled(on: bool) -> None:
    data = load_settings()
    data[SHOW_HP_TAB_KEY] = bool(on)
    save_settings(data)


def is_hidden_palace_entry(entry) -> bool:
    return getattr(entry, "source_type", None) == HP_SOURCE_TYPE


HP_DELETE_KEY = "hiddenpalace_delete_after"   # settings: Hidden Palace's own delete-after tick (off by default)


def hp_delete_enabled() -> bool:
    """Settings > Hidden Palace: delete a prototype's download once it is unpacked
    (Just Download) or once it has uploaded (FTP / HDD). Separate from the main setting."""
    return bool(load_settings().get(HP_DELETE_KEY, False))


def set_hp_delete_enabled(on: bool) -> None:
    data = load_settings()
    data[HP_DELETE_KEY] = bool(on)
    save_settings(data)


# ----------------------------------------------------------------------------- names
_PROTO_SUFFIX_RE = re.compile(r"\s*\(([^()]*\bprototype)\)\s*$", re.IGNORECASE)


def hp_game_name(title: str) -> str:
    """'007: Blood Stone (Jul 13, 2010 prototype)' -> '007: Blood Stone'."""
    return _PROTO_SUFFIX_RE.sub("", title or "").strip() or (title or "")


def hp_build_label(title: str) -> str:
    """'007: Blood Stone (Jul 13, 2010 prototype)' -> 'Jul 13, 2010' ('' if none)."""
    match = _PROTO_SUFFIX_RE.search(title or "")
    if not match:
        return ""
    return re.sub(r"\s*\bprototype$", "", match.group(1), flags=re.IGNORECASE).strip()


@dataclass(frozen=True)
class HPGame:
    """One prototype page in the list (what the Hidden Palace tab shows and searches)."""
    title: str

    @property
    def name(self) -> str:             # so shared helpers that read .name work on it
        return self.title

    @property
    def game(self) -> str:
        return hp_game_name(self.title)

    @property
    def build(self) -> str:
        return hp_build_label(self.title)

    def url(self) -> str:
        return f"{HIDDEN_PALACE_SITE}/{quote(self.title.replace(' ', '_'), safe=':(),\'!')}"


def search_hp_games(games: list, term: str) -> list:
    """The same search as the Library: punctuation, accents, 'spiderman' vs 'Spider-Man'
    and Roman numerals ('3' finds 'III') are all handled by bman_core's matcher."""
    tokens = search_tokens(term)
    if not tokens:
        return list(games)
    return [g for g in games if search_text_matches(tokens, g.title)]


# ----------------------------------------------------------------------------- wiki API
def _session():
    session = curl_cffi_requests.Session(impersonate="chrome124")
    session.headers.update({"User-Agent": SPOOF, "Referer": HIDDEN_PALACE_SITE + "/"})
    return session


def _api_get(session, params: dict) -> dict:
    query = dict(params, format="json", formatversion="2")
    resp = session.get(HIDDEN_PALACE_API, params=query, timeout=HIDDEN_PALACE_API_TIMEOUT)
    if resp.status_code != 200:
        raise DownloadError(f"Hidden Palace answered HTTP {resp.status_code}")
    try:
        data = resp.json()
    except Exception:
        raise DownloadError("Hidden Palace sent back something that isn't the wiki's API answer") from None
    if isinstance(data, dict) and data.get("error"):
        info = data["error"].get("info") or data["error"].get("code") or "unknown error"
        raise DownloadError(f"Hidden Palace's wiki API said: {info}")
    return data


def fetch_hp_titles() -> list[str]:
    """Every page in the Xbox 360 prototypes category (about 10 requests of 500)."""
    session = _session()
    titles: list[str] = []
    params = {"action": "query", "list": "categorymembers", "cmtitle": HIDDEN_PALACE_CATEGORY,
              "cmlimit": "500", "cmnamespace": "0", "cmtype": "page", "cmprop": "title"}
    cont: dict = {}
    try:
        for _ in range(200):                      # a runaway "continue" can't loop forever
            data = _api_get(session, dict(params, **cont))
            for member in (data.get("query") or {}).get("categorymembers") or []:
                title = member.get("title")
                if title:
                    titles.append(title)
            cont = data.get("continue") or {}
            if not cont:
                break
            time.sleep(0.3)                       # gentle on a small site
    finally:
        try:
            session.close()
        except Exception:
            pass
    return sorted(set(titles), key=lambda t: t.upper())


_TITLES_LOCK = threading.Lock()
_TITLES_STATE = {"titles": None}


def _read_cache(ignore_age: bool = False):
    try:
        blob = json.loads(HP_CACHE_FILE.read_text(encoding="utf-8"))
        titles = [t for t in blob.get("titles", []) if isinstance(t, str)]
        age = time.time() - float(blob.get("fetched", 0))
    except Exception:
        return None, None
    if not titles:
        return None, None
    if not ignore_age and (age < 0 or age > HIDDEN_PALACE_CACHE_TTL_SECONDS):
        return None, blob.get("fetched")
    return titles, blob.get("fetched")


def cached_hp_list_info() -> tuple[int, float | None]:
    """(prototypes in the list saved on this PC, when it was fetched). Never goes online."""
    titles, fetched = _read_cache(ignore_age=True)
    return (len(titles) if titles else 0), (float(fetched) if fetched else None)


def load_hp_games(force: bool = False, strict: bool = False) -> list[HPGame]:
    """The prototype list: from disk while it is under a week old, else from the wiki.
    If the wiki can't be reached, an older saved list is used rather than nothing
    (strict=True raises instead, for the Refresh button)."""
    with _TITLES_LOCK:
        if not force and _TITLES_STATE["titles"] is not None:
            return [HPGame(t) for t in _TITLES_STATE["titles"]]
    if not force:
        titles, _fetched = _read_cache()
        if titles:
            with _TITLES_LOCK:
                _TITLES_STATE["titles"] = titles
            return [HPGame(t) for t in titles]
    try:
        titles = fetch_hp_titles()
        if not titles:
            raise DownloadError("the Xbox 360 prototypes category came back empty")
        write_json_atomic(HP_CACHE_FILE, {"fetched": time.time(), "titles": titles}, indent=None)
        log_event(f"Hidden Palace: {len(titles):,} Xbox 360 prototypes listed.")
    except Exception as exc:
        stale, _fetched = _read_cache(ignore_age=True)
        if stale and not strict:
            log_event(f"Hidden Palace: could not refresh the list ({exc}) - using the saved one.")
            titles = stale
        else:
            raise DownloadError(f"Could not load the Hidden Palace list: {exc}") from None
    with _TITLES_LOCK:
        _TITLES_STATE["titles"] = titles
    return [HPGame(t) for t in titles]


# ----------------------------------------------------------------------------- pages
@dataclass
class HPPage:
    title: str
    files: list = field(default_factory=list)       # file names from {{Download|file=...}}
    fields: dict = field(default_factory=dict)      # the {{Prototype ...}} box
    missing: bool = False
    title_ids: list = field(default_factory=list)   # Xbox 360 title IDs the page gives (for covers)


def _template_blocks(text: str, name: str) -> list[str]:
    """The inside of every {{name ...}} in wikitext, nested templates included."""
    blocks = []
    pattern = re.compile(r"\{\{\s*" + re.escape(name) + r"\s*(?=[|}])", re.IGNORECASE)
    for match in pattern.finditer(text or ""):
        depth, i = 1, match.end()
        while i < len(text) and depth:
            if text.startswith("{{", i):
                depth += 1
                i += 2
            elif text.startswith("}}", i):
                depth -= 1
                i += 2
            else:
                i += 1
        if depth == 0:
            blocks.append(text[match.end():i - 2])
    return blocks


def _split_params(block: str) -> list[str]:
    """Split a template's inside at its own '|'s (not those of nested templates / links)."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(block):
        two = block[i:i + 2]
        if two in ("{{", "[["):
            depth += 1
            cur.append(two)
            i += 2
            continue
        if two in ("}}", "]]"):
            depth = max(0, depth - 1)
            cur.append(two)
            i += 2
            continue
        ch = block[i]
        if ch == "|" and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    parts.append("".join(cur))
    return parts


def _plain(value: str) -> str:
    """Wikitext -> plain text: nested templates' values, links' labels, no tags."""
    text = value or ""
    for _ in range(5):
        new = re.sub(r"\{\{[^{}|]*\|([^{}]*)\}\}", lambda m: " ".join(
            p.split("=", 1)[-1].strip() for p in m.group(1).split("|")), text)
        new = re.sub(r"\{\{[^{}]*\}\}", "", new)
        if new == text:
            break
        text = new
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", text)
    text = re.sub(r"<br\s*/?>", ", ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip(" ,")


def parse_hp_wikitext(title: str, text: str) -> HPPage:
    page = HPPage(title=title)
    for block in _template_blocks(text, "Download"):
        params = _split_params(block)[1:]
        for i, part in enumerate(params):
            key, sep, value = part.partition("=")
            if sep:
                if not key.strip().lower().startswith("file"):
                    continue
                name = value
            elif i == 0:
                name = part
            else:
                continue
            name = re.sub(r"^\s*(?:file|image)\s*:", "", name.strip(), flags=re.IGNORECASE).strip()
            if name and name not in page.files:
                page.files.append(name)
    boxes = _template_blocks(text, "Prototype")
    if boxes:
        for part in _split_params(boxes[0])[1:]:
            key, sep, value = part.partition("=")
            if sep and key.strip():
                page.fields[key.strip().lower()] = _plain(value)
    page.title_ids = hp_title_ids(text, page.files)
    return page


def hp_title_ids(text: str, files: list) -> list[str]:
    """Title IDs a page gives away, best first: "Title ID: 4156081F" in the notes,
    "(5841098F)" in a download's name, or the XEX's Maker ID + Product Code
    ("SP" + 2015 -> 535007DF, which is how a 360 title ID is built)."""
    found: list[str] = []

    def add(tid):
        tid = tid.upper()
        if tid not in found and tid[:4] != "0000":
            found.append(tid)

    for m in re.finditer(r"title\s*id[^0-9A-Za-z]{0,6}([0-9A-F]{8})\b", text or "", re.IGNORECASE):
        add(m.group(1))
    for name in files or []:
        for m in re.finditer(r"\(([0-9A-F]{8})\)", name, re.IGNORECASE):
            if not re.fullmatch(r"(?:19|20)\d\d(?:0[1-9]|1[0-2])\d\d", m.group(1)):   # not a date
                add(m.group(1))
    maker = re.search(r"maker\s*id[^A-Za-z0-9]{0,6}([A-Z0-9]{2})\b", text or "", re.IGNORECASE)
    product = re.search(r"product\s*code[^0-9]{0,6}(\d{1,5})\b", text or "", re.IGNORECASE)
    if maker and product and int(product.group(1)) <= 0xFFFF:
        code = maker.group(1).upper()
        add(f"{ord(code[0]):02X}{ord(code[1]):02X}{int(product.group(1)):04X}")
    return found


# ----------------------------------------------------------------------------- covers
def hp_cover_names(game_name: str, files: list | None = None) -> list[str]:
    """Names to look a prototype's cover up by, best first: the page's game name, then
    the game part of each download's name ("Minecraft - Xbox 360 Edition (Feb 1, 2012
    prototype).rar" -> "Minecraft - Xbox 360 Edition"), which often uses the retail name."""
    names = [game_name] if game_name else []
    for name in files or []:
        stem = re.sub(r"\.(?:7z|rar|zip|iso|tar|gz)$", "", name.strip(), flags=re.IGNORECASE)
        stem = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", " ", stem)
        stem = re.sub(r"\s+", " ", stem).strip(" -_.")
        if stem and stem.lower() not in (n.lower() for n in names):
            names.append(stem)
    return names


def _cover_covers_all_words(index, name: str, path: str) -> bool:
    """True if the cover's name (or one of its aliases) has every real word of `name`.
    Hidden Palace has lots of unreleased games, so a cover that only shares a word or
    two ("Minecraft: Legacy Console Edition" -> "Console Info") is a wrong cover."""
    import bman_core as core
    names = index.x360_names
    entries = [tokens for tokens, entry_path, *_ in names.entries if entry_path == path]
    if not entries:
        return False
    queries = []
    for query in core._cover_queries(f"{name}.zip", False):
        text = query[0] if isinstance(query, tuple) else query
        queries.extend(core._cover_token_variants(text, False))
    for words in queries:
        real = [w for w in words if w not in core._COVER_GENERIC_WORDS]
        if not real:
            continue
        for tokens in entries:
            if not core._cover_numbers_agree(words, tokens):
                continue
            if all(any(core._cover_word_match(w, t) >= 0.9 for t in tokens) for w in real):
                return True
    return False


def hp_cover_path(game_name: str, files: list | None = None, title_ids: list | None = None) -> str | None:
    """Which cover in the cover repo goes with a prototype, or None.
    Same cover list and matcher as the Library, but stricter: an exact title ID
    first, then a name match only if the cover has every word of the game's name."""
    import bman_core as core
    index = core._cover_index()
    if index is None:
        return None
    for tid in title_ids or []:
        path = index.x360_by_tid.get(tid.upper())
        if path:
            return path
    for name in hp_cover_names(game_name, files):
        try:
            path, how, score = core.cover_match(f"{name}.zip", False)
        except Exception:
            continue
        if path and (how == "title ID" or _cover_covers_all_words(index, name, path)):
            return path
    return None


def hp_fetch_cover(game_name: str, files: list | None = None, title_ids: list | None = None) -> bytes | None:
    """The cover picture for a prototype (same download and disk cache as the Library)."""
    import bman_core as core
    path = hp_cover_path(game_name, files, title_ids)
    return core._cover_repo_image(path) if path else None


def fetch_hp_pages(titles: list[str]) -> dict:
    """{title: HPPage} for up to any number of titles (50 per request)."""
    found: dict = {}
    titles = [t for t in dict.fromkeys(titles) if t]
    if not titles:
        return found
    session = _session()
    try:
        for start in range(0, len(titles), 50):
            batch = titles[start:start + 50]
            data = _api_get(session, {"action": "query", "prop": "revisions", "rvprop": "content",
                                      "rvslots": "main", "redirects": "1",
                                      "titles": "|".join(batch)})
            q = data.get("query") or {}
            # Map the wiki's spelling of each title back to the one asked for.
            back = {t: t for t in batch}
            for hop in (q.get("normalized") or []) + (q.get("redirects") or []):
                src, dst = hop.get("from"), hop.get("to")
                if src and dst:
                    back[dst] = back.get(src, src)
            for page in q.get("pages") or []:
                wiki_title = page.get("title") or ""
                asked = back.get(wiki_title, wiki_title)
                if page.get("missing") or page.get("invalid"):
                    found[asked] = HPPage(title=asked, missing=True)
                    continue
                revs = page.get("revisions") or []
                content = ""
                if revs:
                    slot = (revs[0].get("slots") or {}).get("main") or {}
                    content = slot.get("content") or revs[0].get("content") or ""
                found[asked] = parse_hp_wikitext(asked, content)
            if start + 50 < len(titles):
                time.sleep(0.3)
    finally:
        try:
            session.close()
        except Exception:
            pass
    return found


# ----------------------------------------------------------------------------- files
_BAD_PATH_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def hp_file_url(name: str) -> str:
    """Where Hidden Palace's file server keeps an uploaded file: MediaWiki's hashed
    path, made from the file's wiki name (spaces as _, first letter capital)."""
    wiki_name = re.sub(r"\s+", "_", name.strip())
    if wiki_name:
        wiki_name = wiki_name[0].upper() + wiki_name[1:]
    digest = hashlib.md5(wiki_name.encode("utf-8")).hexdigest()
    return f"{HIDDEN_PALACE_FILES}/{digest[0]}/{digest[:2]}/{quote(wiki_name, safe='')}"


def hp_local_name(name: str) -> str:
    """The file's name in the downloads folder (Windows can't have : ? * etc. in one).
    '007: Blood Stone.7z' -> '007 - Blood Stone.7z'."""
    local = re.sub(r"\s*:\s*", " - ", name.strip())
    local = _BAD_PATH_CHARS.sub("", local)
    local = re.sub(r"\s+", " ", local).strip(" .")
    return local or "Hidden Palace download"


def hp_entries_for(page: HPPage) -> list:
    """The page's downloads as queue entries for the normal download queue."""
    date = page.fields.get("builddate") or hp_build_label(page.title) or None
    return [
        Files(id=hp_file_url(name), name=hp_local_name(name), size=None, date=date,
              source_type=HP_SOURCE_TYPE, archive_identifier=HP_SOURCE_LABEL,
              allow_iso_conversion=False, content_source=False)
        for name in page.files
    ]


# ----------------------------------------------------------------------------- download
class HiddenPalaceDownloader(Downloader):
    """bman_core's download engine, pointed at Hidden Palace's file server.

    Everything that downloads (pieces, retries, stall handling, the part file,
    the final rename) is Downloader's own; this only says where the file is, keeps
    the connection count low, and words errors for Hidden Palace."""

    def __init__(self, index):
        super().__init__(index)
        self._apply_limits()

    def _apply_limits(self) -> None:
        apply_download_settings(self)          # the user's chunk size, retries, backoff...
        self.max_segments = max(1, min(int(self.max_segments), HIDDEN_PALACE_MAX_CONNECTIONS))

    def _create_session(self, host: str = ""):
        try:
            return self._pool_for(host).get_nowait()
        except queue.Empty:
            pass
        session = curl_cffi_requests.Session(impersonate="chrome124")
        session.headers.update({"User-Agent": SPOOF, "Referer": HIDDEN_PALACE_SITE + "/"})
        try:
            session._ia_pool_host = host
        except Exception:
            pass
        return session

    def _candidate_urls(self, entry) -> list:
        # Downloader treats the last two as archive.org's fallbacks: placeholders here
        # (never requested - see _probe), so the file server counts as the data node.
        url = entry.id
        return [url, url + "#fallback-1", url + "#fallback-2"]

    def _probe(self, candidates: list, attempts: int = 3):
        return super()._probe(candidates[:1], attempts)

    def _verify_part(self, entry, part, progress_callback=None, cancel_event=None) -> None:
        log_event("  checksum: Hidden Palace lists none for its files - not checked.")

    def fetch(self, entry, destination_dir, progress_callback=None, cancel_event=None):
        self._apply_limits()
        log_event(f"Hidden Palace: {entry.name} from {entry.id}")
        try:
            return super().fetch(entry, destination_dir, progress_callback, cancel_event)
        except DownloadError as exc:
            text = str(exc)
            if "cancel" in text.lower():
                raise
            if "archive" in text.lower() or "API keys" in text:
                raise DownloadError(
                    f"Could not download {entry.name} from Hidden Palace - its file server didn't "
                    f"have it or didn't answer (see Logs). Some Xbox 360 builds listed on the wiki "
                    f"aren't on the file server.") from None
            raise


# ----------------------------------------------------------------------------- ISO builds
def hp_extract_isos(archive_path, progress_callback=None) -> str:
    """After a Hidden Palace archive is unpacked: if all it held was an ISO (no game folder
    with a default.xex), extract the ISO with the app's ISO extractor (xgd_extract, the same
    as the Library's XEX option) so the build can be played and uploaded.

    Returns "" (nothing to do), "ok" or "failed". The ISO itself is kept, as with XEX."""
    import bman_core as core
    path = Path(archive_path)
    game_dir = core.EXTRACT_DIR / path.stem
    if core.is_install_disc_name(path.name):
        return ""                                   # install discs already have their own handling
    try:
        if not game_dir.is_dir():
            return ""
        isos = sorted((p for p in game_dir.rglob("*.iso")
                       if p.is_file() and "GOD_Output" not in p.parts), key=lambda p: str(p).lower())
        if not isos:
            return ""
        done = {iso for iso in isos if (iso.parent / iso.stem / "default.xex").is_file()}
        xex_elsewhere = any(
            hit for hit in game_dir.rglob("default.xex")
            if "GOD_Output" not in hit.parts and not any(iso.parent / iso.stem in hit.parents for iso in isos))
    except OSError as exc:
        log_event(f"Hidden Palace: couldn't look for an ISO in {game_dir} ({exc})")
        return ""
    if xex_elsewhere:
        return ""                                   # the archive had a playable folder as well
    todo = [iso for iso in isos if iso not in done]
    if not todo:
        return ""                                   # already extracted on an earlier run
    for iso in todo:
        log_event(f"Hidden Palace: {path.name} unpacked to an ISO ({iso.name}) - extracting it.")
        if not core.run_extract_xiso(iso, game_dir, progress_callback, game_dir.name):
            log_event(f"Hidden Palace: couldn't extract {iso.name} - the ISO is still in {iso.parent}.")
            return "failed"
        log_event(f"Hidden Palace: extracted {iso.name} into {iso.parent / iso.stem}.")
    return "ok"
