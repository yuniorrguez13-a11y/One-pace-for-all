# One Pace Downloader

A Python script that downloads every arc from [One Pace](https://onepace.net) via Pixeldrain — English sub, best available quality, cover stories excluded.

Fully resumable: partial downloads continue where they left off, and Ctrl+C saves progress so you can stop and restart anytime.

---

## Requirements

- Python 3.10+ (the normal installer from python.org — it includes tkinter, which the app needs)
- pip install requests tqdm — or let the app install them for you the first time you press Download

`--jellyfin-only` (organising files you already downloaded) needs neither of those —
it runs on the standard library alone.

---

## The app

**Just open the file.** Double-click `onepace_downloader.py` (or run it with no
arguments) and a window opens:

- tick the arcs you want — each one shows how many episodes are already on disk
- pick the folder
- choose whether you also want the Jellyfin-ready library, the full artwork set,
  the torrent fallback, re-encoding, and whether to add the library to Jellyfin
  for you (server, username, password — the password is used once and never saved)
- press **Download the selected arcs**, or **Organise what is already on disk**
  if you only want the library built from files you already have

The log, the progress and a **Stop** button are right there; stopping is safe and
the next run picks up where it left off. The **Tools** menu has the rest: a preview
of the library build that changes nothing, tidying a messy folder, re-encoding,
checking pixeldrain's limits. Every job also prints the equivalent command line,
so you can move to a terminal or a scheduled task whenever you like.

The window and the command line run the exact same code; the window only asks the
questions. `--cli` gives you the terminal prompts instead, `--gui` opens the window
even when a path is given. Where no window can be opened (a server, ssh) the script
falls back to the prompts by itself.

---

## Watching

No download needed: tick arcs in the app and press **Watch**. They open in VLC in
episode order at the best quality One Pace offers (pixeldrain sends the original
files, nothing is re-encoded). Episodes you already downloaded play from your folder.

- **+ Watchlist** adds the ticked arcs to your watchlist (press again to remove them;
  with nothing ticked it shows the list).
- **Continue** picks up the exact episode and second where you stopped, then the rest
  of that arc and the next arcs on your watchlist. The button shows where you are,
  e.g. `Continue: Wano 56 (14:32)`. Keep the app open while you watch so it can save
  your spot (it asks VLC every few seconds; saved in `onepace_watch.json`).

Terminal: `watch 7`, `watch 7 --from 3`, `watch continue`, `watch add 13 14`,
`watch remove 13`, `watch list`.

## Usage

**No arguments** — opens the app (see above); `--cli` asks in the terminal instead:
```
python onepace_downloader.py --cli
```

Answer the arc question with numbers or the word `all` — there is no default,
because "I didn't answer" and "yes, download all 143 GB" should not be the same
thing. It exits with a non-zero status if anything failed, so it can be run from a
scheduled task.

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

## Jellyfin-ready version

The downloaded files are named the way One Pace names them
(`[One Pace][3-5] Romance Dawn 03 [1080p][En Sub][4AADE29F].mp4`), which Jellyfin
cannot make sense of. Add `--jellyfin` and the script also builds a second folder
laid out the way Jellyfin expects:

```
D:\One Pace\Jellyfin\
    HOW TO ADD THIS TO JELLYFIN.txt
    One Pace\
        tvshow.nfo   poster.png   backdrop.jpg
        Season 01\
            season.nfo
            poster.png
            One Pace - S01E01 - Romance Dawn 01.mp4
            One Pace - S01E01 - Romance Dawn 01.nfo
            One Pace - S01E01 - Romance Dawn 01-thumb.jpg
            ...
        Season 02\
            ...
```

- **one arc = one season**, in the official viewing order
- **covers and episode pictures download themselves** — nothing to unzip, see below
- every item gets an `.nfo` with the arc synopsis, the manga chapters it adapts and
  `<lockdata>true</lockdata>`, so Jellyfin shows your data and never goes online to
  "identify" the show (left to itself it matches One Pace against the real One Piece
  and overwrites everything)
- the videos are **hard-linked**, not copied — the library costs no extra disk space,
  and deleting one of the two names does not touch the other. If the destination is on
  a different drive, it falls back to copying.
- safe to re-run at any time; it only creates what is missing

**Download and build the library in one go:**
```
python onepace_downloader.py "D:\One Pace" all --jellyfin
```

**Already downloaded? Just organise what is on disk (no network, no dependencies):**
```
python onepace_downloader.py "D:\One Pace" --jellyfin-only
```

**See what it would do without writing anything:**
```
python onepace_downloader.py "D:\One Pace" --jellyfin-only --dry-run
```

### Covers and episode pictures

**You don't have to do anything.** If there is no artwork on the machine, the script
downloads it itself from [TVmaze](https://www.tvmaze.com) — free, no account, no API
key — and caches it in a `.onepace-artwork` folder next to your videos. You get a
series poster and a 1920×1080 picture for every episode, plus a backdrop per arc.
Only the pictures actually used are fetched: about one per One Pace episode, roughly
80 MB for the full 468, once. Nothing to find, download or unzip by hand.

Each episode gets the title card of one of the anime episodes it was cut from —
approximate by nature, since a One Pace episode covers a range of them.

If you already have an artwork set for the original anime, point `--art` at it and
that wins instead. The ones from [MediUX](https://mediux.pro) work as-is — a folder
holding `One Piece (1999) - Season 5.jpg` and `One Piece (1999) - S1 E1.jpg` files:

```
python onepace_downloader.py "D:\One Pace" --jellyfin-only --art="D:\covers\One Piece (1999)"
```

A set like that also has a poster per season, which the free source does not, so each
arc gets a real poster instead of just a backdrop. The script looks for such a folder
next to the download folder and next to itself, so usually you can leave `--art` out.

`--no-thumbs` skips the episode pictures entirely; `--no-fetch-art` keeps them but
never goes online, using only what is already on disk.

### Options

| Option | What it does |
|---|---|
| `--jellyfin` | build the library after downloading |
| `--jellyfin-only` | don't download, just organise what is already there |
| `--jellyfin-out=PATH` | where the library goes (default: a `Jellyfin` folder inside the download folder; a relative path here is relative to where you run the command) |
| `--art=PATH` | artwork folder (auto-detected if omitted) |
| `--link=MODE` | `auto` (default), `hardlink`, `copy` or `move`. **`move` is destructive** — it empties your download folder and asks you to type MOVE to confirm. Hard links already cost no extra space, so you almost never want it. |
| `--no-thumbs` | skip the per-episode pictures |
| `--no-torrent` | never fall back to torrents, even when pixeldrain throttles you |
| `--tidy` | move stray videos into their arc folder and stop |
| `--no-tidy` | leave the download folder exactly as the torrent client left it |
| `--compress` | re-encode oversized videos after downloading (off by default) |
| `--compress-only` | just re-encode what is already on disk |
| `--no-fetch-art` | never download pictures; use only artwork already on disk |
| `--add-to-jellyfin` | create the library in Jellyfin over its API and check it worked |
| `--jellyfin-server=URL` | where Jellyfin is (default `http://127.0.0.1:8096`) |
| `--jellyfin-user=NAME` | your Jellyfin username |
| `--jellyfin-name=NAME` | what to call the library (default `One Pace`) |
| `--dry-run` | print the plan, write nothing (only valid together with `--jellyfin-only`) |
| `--gui` | open the app even when a path is given |
| `--cli` | never open the app; ask in the terminal instead |
| `--help` | show the usage text |

### Adding it to Jellyfin without the dashboard

`--add-to-jellyfin` creates the library over Jellyfin's own API, waits for the scan
and then reports what Jellyfin actually ended up showing — season covers, episode
pictures, plots, the lot:

```
python onepace_downloader.py "D:\One Pace" --jellyfin-only --add-to-jellyfin --jellyfin-user=yourname
```

**Where you type the password:** a small window opens for it. The terminal is not
always something you can type into — a launcher that captures the output, a
double-clicked script, some emulated consoles — and a prompt that silently swallows
your keystrokes looks exactly like a prompt that is working. A window can't.

If you would rather not be asked at all, or there is no screen to put a window on:

```
$env:JELLYFIN_USER = "yourname"
$env:JELLYFIN_PASSWORD = "yourpassword"
```

The password is never written to the log file or put in a URL, and it is dropped
from memory as soon as Jellyfin has answered.

> After the first scan Jellyfin **locks** each item, and stops re-reading its `.nfo`.
> If you re-run the script later and the changes don't show up, open the item in
> Jellyfin, Edit metadata, untick the lock, then refresh.

---

## When pixeldrain throttles you

Pixeldrain gives anonymous users a few GB of transfer per day and then pins the
connection to **1 MB/s**. The full library is 143 GB, so that turns a two-hour
download into a day and a half.

The script notices (it asks pixeldrain's own `rate_limits` endpoint) and switches
the rest over to torrents by itself:

- it reads the official One Pace release feed at `onepace.net/en/releases/rss.xml`
  — the same releases, published by the team, and the only machine-readable
  interface their `robots.txt` allows
- it skips anything marked `outdated`, and the extended / alternate cuts
- for each arc it either grabs the whole-arc pack or the individual episodes,
  whichever it can get **without ever dropping to a lower resolution** than
  pixeldrain offers; today that covers 427 of the 468 episodes
- the magnets go to qBittorrent with the save path already set, so the files land
  in the same folder as everything else
- whatever no torrent covers at the same quality stays on pixeldrain, slowly

Every magnet is also written to `onepace_magnets.txt` in the download folder, so
if you use a different client you can just add them yourself.

Torrent releases are named slightly differently from the pixeldrain ones
(`[One Pace][149-152] Drum Island 07 [1080p][D549B6DF].mkv` — `.mkv`, no
`[En Sub]` tag), and the Jellyfin builder understands both, so a library built
from a mix of the two comes out the same.

Turn the whole thing off with `--no-torrent`.

> If qBittorrent has **torrent queueing** switched off it will start every
> torrent at once and they will starve each other. The script warns you; turn it
> on in Tools → Options → BitTorrent → Torrent Queueing.

---

## Keeping the folder tidy

Everything lands in `01 - Romance Dawn`, `02 - Orange Town` and so on. Torrents are
handed to the client with their arc folder already set, so nothing is dumped loose at
the top.

If a folder did end up messy — an older version of this script pointed the client at
the top level, or you added the magnets yourself — this puts it right:

```
python onepace_downloader.py "D:\One Pace" --tidy
```

It moves every stray video and whole-arc pack into its arc folder **and updates
qBittorrent's own record of where each torrent lives**, so nothing has to be
re-downloaded and seeding keeps working. Close qBittorrent first; the script refuses to
move anything while it is running, and keeps a `.bak` of every file it edits. Add
`--dry-run` to see the plan first, or `--no-tidy` to switch it off.

---

## Making the files smaller (optional)

The torrent releases are the team's full-quality encodes, roughly **twice the size** of
the copies pixeldrain serves — the whole library is around 260 GB that way rather than
143 GB. If that does not fit, the script can re-encode them:

```
python onepace_downloader.py "D:\One Pace" --compress-only
```

- **off unless you ask for it** — re-encoding always loses a little quality
- only touches files above 3 Mbit/s, so the already-small pixeldrain copies are left
  alone rather than squeezed twice
- picks an encoder by actually testing it: NVENC, then Quick Sync, then AMD AMF, then
  the CPU. Everything is forced to 8-bit, because AMD drivers below 23.30 cannot encode
  10-bit at all and fail with a misleading error
- audio and subtitles are copied through untouched
- the original is only deleted once the new file has been probed and is playable, the
  right length, and genuinely smaller
- **a re-encoded file no longer matches its torrent, so you stop seeding it**

Measured on a laptop with an AMD APU: about half the size, at roughly 3x real time.
Add `--compress` to do it automatically after a download.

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
- The Jellyfin library (if you build one) is a separate tree under `Jellyfin\` inside the
  same folder, made of hard links — it does not move or rename your downloads (unless you
  ask for `--link=move`), and the `--jellyfin-only` pass can be run again at any time
