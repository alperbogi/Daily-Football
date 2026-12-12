# DAILY FOOTBALL — Daily PDF automation

A scheduled GitHub Actions workflow builds an iPhone-vertical PDF at 07:00 Türkiye time (04:00 UTC) and commits it to `docs/latest.pdf`.

## Included now
- Python report generator using ReportLab.
- OpenFootball 2026-27 JSON inputs for five major European leagues where available.
- Standings derived from downloaded completed match results (not represented as official standings).
- Source and data-coverage notes in the PDF.
- GitHub Actions scheduled and manual workflow.
- A small landing page in `docs/index.html`.

## Not yet integrated
Turkish Süper Lig/1. Lig, UEFA club competitions, Beşiktaş squad/injury/player data, and news are not included as live data. They require reliable sources and verified reuse permissions. The report does not invent missing information.

## Setup in GitHub
1. Upload the contents of this folder to the root of the `Daily-Football` repository (including the hidden `.github` folder).
2. Open **Actions** and enable workflows if GitHub asks.
3. Run **Build DAILY FOOTBALL PDF** once with **Run workflow** to test it.
4. In **Settings → Pages**, choose **Deploy from a branch**, branch `main`, folder `/docs`, then Save.
5. The public page will be `https://alperbogi.github.io/Daily-Football/` and the PDF will be at `https://alperbogi.github.io/Daily-Football/latest.pdf` after Pages is published.

The first scheduled run is not a substitute for the manual test. Confirm the workflow succeeds before relying on daily updates. GitHub Actions scheduled jobs can be delayed.
