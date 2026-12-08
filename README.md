# The iPhone Duo, unfiltered

A study of how people around the world criticise Apple's first foldable, built from 3,522 TikToks, YouTube reviews, X posts and Reddit threads, posted between the September 9 2026 announcement and December 8 2026.

It began as a hunch that each region judges the phone through its own lens. Most of that hunch didn't survive more data. What I found instead:

- **There are two conversations.** People who review the Duo on video, after living with it, complain most about how it handles, apps that don't fit the screen, and the price. Reddit, where people go when something breaks, is mostly about cracks.
- **Region matters less than I thought.** Once you control for platform, only handling (weight, size and buttons) clearly differs by region: Asia and the Middle East against Europe and Latin America.
- **The cracks were real.** Apple confirmed the defect three days after launch, and complaints came back in December when repair parts ran short.
- **Two promises held.** The matte screen and the battery get more praise than complaints. "Apps are optimised" didn't hold. App-fit complaints doubled after launch.

The full write-up is in `report/report.md`, with a rendered PDF next to it.

## What's here

| Folder | What's in it |
|---|---|
| `report/` | The report: an editable Markdown file and the PDF. `sources.md` lists every outside source, sorted by how much I trust it. `archive/` holds version 1. |
| `charts/` | 13 charts, each as a PNG (for slides) and an SVG (scales to any size). |
| `evidence/` | 14 frames from creators' videos showing the problems, plus `evidence.csv` linking each one to its original post. |
| `data/` | `coded_posts.csv` (one row per post with every code), the statistics output, and the Excel workbook. The workbook's Summary sheet recalculates from the raw rows. `raw/` holds the collected posts and transcripts. |
| `scripts/` | Everything needed to collect, code, analyse and render, in the order it ran. |
| `docs/` | `method.md`, `codebook.md`, and `decisions-log.md`, which records every time the conclusions changed and why. |

## What isn't here

Video files, API keys and browser cookies are all left out on purpose.

## Licence

- **Code** (`scripts/`): MIT.
- **Report, charts, docs and coded data**: CC BY 4.0. You can use them freely, including commercially, as long as you credit this study and link to it.
- **Third-party content**: the posts in `data/raw/` and the frames in `evidence/` still belong to their authors and aren't covered by either licence.

See `LICENSE` for the full terms.

## Rerunning it

See `scripts/README.md`. Collection used Monid's data services (about US$0.50 in total) and yt-dlp. Coding used Gemini. Statistics use pandas and statsmodels.
