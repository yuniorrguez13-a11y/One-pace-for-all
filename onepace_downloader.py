"""
One Pace – Pixeldrain Downloader
=================================
English Sub, best available quality, no cover stories.
Fully resumable: Ctrl+C saves progress and partial files resume automatically.

SETUP — do this once:
  pip install requests tqdm

USAGE:
  python onepace_downloader.py                         # prompts for path + arc selection
  python onepace_downloader.py "D:\One Pace"          # prompts for arc selection only
  python onepace_downloader.py "D:\One Pace" all      # download everything
  python onepace_downloader.py "D:\One Pace" 1 5 12   # download specific arcs
"""

import os, sys, json, signal, logging, time, re
from datetime import datetime
from pathlib import Path

import random
import requests
from tqdm import tqdm

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
BASE_DEST      = None  # set via CLI arg or interactive prompt
CHUNK_SIZE     = 1024 * 256   # 256 KB
RETRY_ATTEMPTS = 5
RETRY_DELAY    = 8            # seconds between retries
PROGRESS_FILE  = "onepace_progress.json"
# ─────────────────────────────────────────────

# English Sub · best quality available · no cover stories
# Quality shown in comment = highest resolution offered for that arc
ARCS = [
    ( 1, "Romance Dawn",          "LVyeVAjL"),  # 1080p
    ( 2, "Orange Town",           "MAwZejPC"),  # 1080p
    ( 3, "Syrup Village",         "bZughUL3"),  # 1080p
    ( 4, "Gaimon",                "34RuaDWW"),  # 1080p
    ( 5, "Baratie",               "DvABXt6w"),  # 1080p
    ( 6, "Arlong Park",           "7zXoKGrW"),  # 1080p
    ( 7, "Loguetown",             "sng6aHYQ"),  # 480p (best available)
    ( 8, "Reverse Mountain",      "Fa5Ro9Mh"),  # 1080p
    ( 9, "Whisky Peak",           "5d4WRz1y"),  # 480p (best available)
    (10, "Little Garden",         "NBMcTurd"),  # 1080p
    (11, "Drum Island",           "4juJksu7"),  # 720p (best available)
    (12, "Alabasta",              "KX3E2PR4"),  # 1080p
    (13, "Jaya",                  "P6mnmZpN"),  # 720p (best available)
    (14, "Skypiea",               "arhxWEdj"),  # 1080p
    (15, "Long Ring Long Land",   "naP4DUTn"),  # 1080p
    (16, "Water Seven",           "o8YkGt9i"),  # 720p (best available)
    (17, "Enies Lobby",           "Lbggw3VT"),  # 1080p
    (18, "Post-Enies Lobby",      "upyN5vVk"),  # 720p (best available)
    (19, "Thriller Bark",         "Cq9faLGv"),  # 720p (best available)
    (20, "Sabaody Archipelago",   "jhpKUqF8"),  # 720p (best available)
    (21, "Amazon Lily",           "Bsr9gKsn"),  # 720p (best available)
    (22, "Impel Down",            "y5ywnHdF"),  # 720p (best available)
    (23, "Marineford",            "uFuFpnpi"),  # 720p (best available)
    (24, "Post-War",              "7EANMSA7"),  # 720p (best available)
    (25, "Return to Sabaody",     "igysH62b"),  # 720p (best available)
    (26, "Fishman Island",        "o6ZzNwzp"),  # 720p (best available)
    (27, "Punk Hazard",           "wJoipMZu"),  # 720p (best available)
    (28, "Dressrosa",             "DMuj2Pqe"),  # 720p (best available)
    (29, "Zou",                   "nSkEY2Cq"),  # 720p (best available)
    (30, "Whole Cake Island",     "phsTwRmF"),  # 720p (best available)
    (31, "Reverie",               "RLz2BXe7"),  # 1080p
    (32, "Wano",                  "iRATbpNF"),  # 1080p
    (33, "Egghead",               "ddzH3mPn"),  # 1080p
]

# ─────────────────────────────────────────────
#  Logging
# ─────────────────────────────────────────────
LOG_FOLDER = Path("logs")
LOG_FOLDER.mkdir(exist_ok=True)

LOG_FILE = LOG_FOLDER / f"onepace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger()

# ─────────────────────────────────────────────
#  Graceful Ctrl+C stop
# ─────────────────────────────────────────────
_stop = False

def _handle_sigint(sig, frame):
    global _stop
    if not _stop:
        print("\n\n⚠  Stop requested — finishing current file then saving progress…\n")
        _stop = True

signal.signal(signal.SIGINT, _handle_sigint)

# ─────────────────────────────────────────────
#  Progress persistence
# ─────────────────────────────────────────────
def load_progress() -> set:
    p = Path(PROGRESS_FILE)
    if p.exists():
        with open(p, encoding="utf-8") as f:
            return set(json.load(f))
    return set()

def save_progress(done: set):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(done), f, indent=2)

# ─────────────────────────────────────────────
#  Shared HTTP session — browser headers so
#  Pixeldrain doesn't drop the connection
# ─────────────────────────────────────────────
PD_API   = "https://pixeldrain.com/api"
_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14.4; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
]

_session = requests.Session()
_session.headers.update({
    "Accept":          "application/json, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer":         "https://pixeldrain.com/",
})

# ─────────────────────────────────────────────
#  Pixeldrain helpers
# ─────────────────────────────────────────────
def get_list_files(list_id: str) -> list[dict]:
    url = f"{PD_API}/list/{list_id}"
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            r = _session.get(url, timeout=30)
            r.raise_for_status()
            return r.json().get("files", [])
        except Exception as e:
            log.warning(f"  List fetch attempt {attempt}/{RETRY_ATTEMPTS} failed: {e}")
            if attempt < RETRY_ATTEMPTS:
                time.sleep(RETRY_DELAY)
    log.error(f"  Could not fetch list {list_id} after {RETRY_ATTEMPTS} attempts")
    return []


def sanitize(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "-", name).strip()


def download_file(file_id: str, file_name: str, dest_dir: str) -> tuple[bool, str]:
    """Download with HTTP Range resume support. Returns (success, message)."""
    os.makedirs(dest_dir, exist_ok=True)
    out_path    = Path(dest_dir) / sanitize(file_name)
    tmp_path    = out_path.with_suffix(out_path.suffix + ".part")
    url         = f"{PD_API}/file/{file_id}"
    resume_from = tmp_path.stat().st_size if tmp_path.exists() else 0

    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            headers = {}
            if resume_from:
                headers["Range"] = f"bytes={resume_from}-"

            r = _session.get(url, headers=headers, stream=True, timeout=60)

            if r.status_code == 416:        # already complete
                tmp_path.rename(out_path)
                return True, "already complete (renamed)"

            if r.status_code not in (200, 206):
                raise requests.HTTPError(f"HTTP {r.status_code}")

            total = int(r.headers.get("Content-Length", 0))
            if r.status_code == 206:
                total += resume_from

            mode = "ab" if resume_from else "wb"
            desc = f"{file_name[:45]:<45}"

            with open(tmp_path, mode) as fh, tqdm(
                total=total, initial=resume_from,
                unit="B", unit_scale=True, unit_divisor=1024,
                desc=desc, leave=False, dynamic_ncols=True,
            ) as bar:
                for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
                    if chunk:
                        fh.write(chunk)
                        bar.update(len(chunk))
                    if _stop:
                        return False, "stopped by user (partial saved)"

            tmp_path.rename(out_path)
            return True, f"{total / 1_048_576:.1f} MB"

        except Exception as e:
            log.warning(f"  Attempt {attempt}/{RETRY_ATTEMPTS} failed for {file_name}: {e}")
            resume_from = tmp_path.stat().st_size if tmp_path.exists() else 0
            # Clear stale sockets from the connection pool so the next
            # attempt opens a fresh TCP connection instead of reusing
            # the broken one (which causes instant failures on retry).
            _session.close()
            _session.headers["User-Agent"] = random.choice(_USER_AGENTS)
            if attempt < RETRY_ATTEMPTS and not _stop:
                log.info(f"  Retrying in {RETRY_DELAY}s…")
                time.sleep(RETRY_DELAY)

    return False, f"failed after {RETRY_ATTEMPTS} attempts"


# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
def main():
    global BASE_DEST
    args = sys.argv[1:]

    # ── Resolve output path ──────────────────
    if args and not args[0].isdigit() and args[0].lower() != "all":
        BASE_DEST = args[0]
        args = args[1:]
    else:
        print("Where do you want to save One Pace?")
        BASE_DEST = input("  Download path: ").strip().strip('"').strip("'")
        if not BASE_DEST:
            print("No path provided. Exiting.")
            sys.exit(1)

    # ── Resolve arc selection ────────────────
    if args and args[0].lower() == "all":
        arc_filter = set()  # empty = all
    elif args:
        arc_filter = set(int(x) for x in args if x.isdigit())
    else:
        print()
        print("Which arcs do you want to download?")
        for num, name, _ in ARCS:
            print(f"  {num:>2}. {name}")
        print()
        raw = input("""  Enter arc numbers separated by spaces, or "all": """).strip().lower()
        if raw == "all" or raw == "":
            arc_filter = set()
        else:
            arc_filter = set(int(x) for x in raw.split() if x.isdigit())

    if arc_filter:
        log.info(f"Arc filter active: {sorted(arc_filter)}")

    log.info("=" * 62)
    log.info("One Pace – English Sub Downloader")
    log.info(f"Output : {BASE_DEST}")
    log.info(f"Arcs   : {len(ARCS)}  (cover stories excluded)")
    log.info("=" * 62)

    done   = load_progress()
    stats  = {"ok": 0, "skip": 0, "broken": 0, "stopped": 0}
    broken = []

    for arc_num, arc_name, list_id in ARCS:
        if _stop:
            break
        if arc_filter and arc_num not in arc_filter:
            continue

        _session.headers["User-Agent"] = random.choice(_USER_AGENTS)

        log.info(f"\n{'─'*50}")
        log.info(f"  Arc {arc_num:>2}: {arc_name}")
        log.info(f"{'─'*50}")

        arc_dir = os.path.join(BASE_DEST, f"{arc_num:02d} - {sanitize(arc_name)}")
        files   = get_list_files(list_id)

        if not files:
            log.warning(f"  No files found for list {list_id} — skipping arc")
            continue

        log.info(f"  {len(files)} file(s) in this arc")

        for idx, f in enumerate(files, 1):
            if _stop:
                break

            fid   = f["id"]
            fname = f.get("name", fid)
            fsize = f.get("size", 0)
            key   = fid
            pfx   = f"  [{idx:>3}/{len(files)}]"

            if key in done:
                log.info(f"{pfx} SKIP  {fname}")
                stats["skip"] += 1
                continue

            log.info(f"{pfx} ↓     {fname}  ({fsize / 1_048_576:.1f} MB)")
            ok, msg = download_file(fid, fname, arc_dir)

            if _stop and not ok:
                log.info(f"{pfx} ⏸     {fname}  (paused — rerun to resume)")
                stats["stopped"] += 1
            elif ok:
                log.info(f"{pfx} ✓     {fname}  ({msg})")
                stats["ok"] += 1
                done.add(key)
                save_progress(done)
            else:
                log.warning(f"{pfx} ✗     {fname}  →  {msg}")
                stats["broken"] += 1
                broken.append(f"Arc {arc_num} {arc_name} / {fname}")
                # Do NOT add to done — leaving it out means a rerun will
                # attempt this file again automatically.

    log.info(f"\n{'='*62}")
    log.info("DONE" if not _stop else "STOPPED — rerun to continue from where you left off")
    log.info(f"  Downloaded : {stats['ok']}")
    log.info(f"  Skipped    : {stats['skip']}  (already finished)")
    log.info(f"  Paused     : {stats['stopped']}  (partial — auto-resumes)")
    log.info(f"  Broken     : {stats['broken']}")

    if broken:
        log.info("\nBroken / unreachable:")
        for x in broken:
            log.info(f"    ✗ {x}")

    log.info(f"\nProgress → {PROGRESS_FILE}")
    log.info(f"Log      → {LOG_FILE}")
    log.info("=" * 62)


if __name__ == "__main__":
    main()
