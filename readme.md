# One Pace Downloader

A Python script that downloads every arc from [One Pace](https://onepace.net) via Pixeldrain — English sub, best available quality, cover stories excluded.

Fully resumable: partial downloads continue where they left off, and Ctrl+C saves progress so you can stop and restart anytime.

---

## Requirements

- Python 3.10+
- pip install requests tqdm

---

## Usage

**No arguments** — prompts for everything interactively:
```
python onepace_downloader.py
```

**Path only** — prompts for arc selection:
```
python onepace_downloader.py "D:\One Pace"
```

**Download everything:**
```
python onepace_downloader.py "D:\One Pace" all
```

**Download specific arcs:**
```
python onepace_downloader.py "D:\One Pace" 1 5 12
```

---

## Arcs

| # | Arc | Best Quality |
|---|-----|:---:|
| 1 | Romance Dawn | 1080p |
| 2 | Orange Town | 1080p |
| 3 | Syrup Village | 1080p |
| 4 | Gaimon | 1080p |
| 5 | Baratie | 1080p |
| 6 | Arlong Park | 1080p |
| 7 | Loguetown | 480p |
| 8 | Reverse Mountain | 1080p |
| 9 | Whisky Peak | 480p |
| 10 | Little Garden | 1080p |
| 11 | Drum Island | 1080p |
| 12 | Alabasta | 1080p |
| 13 | Jaya | 720p |
| 14 | Skypiea | 1080p |
| 15 | Long Ring Long Land | 1080p |
| 16 | Water Seven | 720p |
| 17 | Enies Lobby | 1080p |
| 18 | Post-Enies Lobby | 1080p |
| 19 | Thriller Bark | 720p |
| 20 | Sabaody Archipelago | 720p |
| 21 | Amazon Lily | 720p |
| 22 | Impel Down | 720p |
| 23 | Marineford | 720p |
| 24 | Post-War | 720p |
| 25 | Return to Sabaody | 720p |
| 26 | Fishman Island | 1080p |
| 27 | Punk Hazard | 720p |
| 28 | Dressrosa | 720p |
| 29 | Zou | 720p |
| 30 | Whole Cake Island | 720p |
| 31 | Reverie | 1080p |
| 32 | Wano | 1080p |
| 33 | Egghead | 1080p |

> Quality shown is the best available on Pixeldrain for each arc. Some earlier arcs simply don't have higher resolution uploads yet.

---

## How resuming works

- Each file downloads to a `.part` file first and is only renamed on completion
- A `onepace_progress.json` file tracks every finished file by ID
- Rerunning the script skips anything already completed and resumes any interrupted download mid-file via HTTP Range requests
- Ctrl+C finishes the current file's active chunk, saves progress, and exits cleanly

---

## Notes

- Cover story arcs (Buggy's Crew, Koby-Meppo, Straw Hat Adventures) are intentionally excluded as they are not part of the main One Pace viewing order
- A log file (`onepace_YYYYMMDD_HHMMSS.log`) is created each run
- Files are organised into numbered folders: `01 - Romance Dawn`, `02 - Orange Town`, etc.
