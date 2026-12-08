# Scripts

These ran in a scratch workspace, so paths are hard-coded to `/home/claude/study`. Change them before rerunning. The Monid CLI needs your own key (`monid keys add`). It isn't stored anywhere in this repo.

They run in this order:

1. **Collect.** `01a_*` TikTok, `01b_*` Reddit, `01c_*` X, `01d_*` YouTube. Each saves the raw search results.
2. **Build the dataset.** `02_build_dataset.py` merges all four platforms into one item list, assigns region and attaches transcripts.
3. **Code.** `03_code_with_gemini.py` holds the main stance-coding prompt (11 topics, verdict, type and language). `03b_code_new_topics.py` adds the two v2 topics.
4. **Analyse.** `04a`–`04c` cover the tables, regressions, launch-vs-later tests, durability check and promise vs reality.
5. **Charts.** `05_charts.py` draws all 13 charts (PNG and SVG).
6. **Outputs.** `06_build_pdf.py` renders `report/report.md` to the PDF. `07_build_workbook.py` builds the Excel file.

`pilot/` holds the first, smaller study, including the keyword-coding attempt I dropped (see docs/decisions-log.md).
