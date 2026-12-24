# Snake River salmon survival study

**Forecasting Survival of Wild Snake River Chinook Salmon and Steelhead and the Gains Available from Barging and Spill**
Adam Stein, Fish4Cast · version 2.0 draft for review, December 2026 · not yet peer reviewed

Live site: https://salmon.rifflecompass.com · Forecast app: https://salmon.rifflecompass.com/app/

This repository holds everything behind the study: the paper, the data tables, the analysis scripts that produce every number in it, independent verification scripts, the daily data pipeline, and the forecast app.

## What the study does

Wild Snake River spring/summer Chinook (1994–2023) and steelhead (1997–2023), measured as smolt-to-adult return (SAR) at Lower Granite Dam. Version 2.0 uses one survival source for every complete year: the Comparative Survival Study (CSS) 2026 draft annual report (Fish Passage Center).

* **Model A** forecasts survival from natural conditions (winter PDO, spring river temperature, NOAA's June juvenile salmon catch, southern copepods off Newport), in tiers that run as each input posts.
* **Model B** splits survival into stages using the CSS 2026 life-stage tables (B.132–B.133) and computes how much the best barging or spill choice changes survival in a given spring. Spill enters as powerhouse passages at all eight dams (CSS 2023 Chapter 8 equations). Ocean survival cancels out of the comparison.
* **Within-season timing** of the barging benefit from PTAGIS tag records, smolt years 2019–2023 (`analysis/timing/`).
* **Wild fall Chinook**: a separate, descriptive record (CSS 2026 Tables B.54, A.8, A.70), to be updated 2027–2029.

## Layout

| Path | Contents |
|---|---|
| `site/paper/` | The v2.0 paper as PDF (for citing) and Word (for reviewer comments) |
| `site/data/v2/` | Supplement tables S1.1–S2.3 and paper Tables 8, 11, 12 and 14 as CSV |
| `site/data/model.json` | The fitted models the app uses, exported from the analysis outputs |
| `site/data/fall_chinook.json` | Wild fall Chinook record used by the app's fall Chinook page |
| `site/data/current.json` | Today's inputs, each with its source, posting date and status, refreshed daily |
| `site/app/` | The forecast and operations app (static HTML/JS; `model.js` holds the model math) |
| `analysis/` | Scripts and intermediate data behind every figure and table in the paper |
| `analysis/css2026/` | CSS 2026 tables extracted from the report text |
| `analysis/timing/` | Within-season barged vs in-river analysis (PTAGIS, 2019–2023) |
| `paper/v2/` | Manuscript template and builder, and the independent verification scripts (`verify_b.py`, `verify_all.py`) |
| `pipeline/` | `build_model.py` (export models), `update_current.py` (daily input refresh), `test_model.js` (checks the app against the study) |

## Reproduce

```
cd analysis
python3 -I css2026_extract.py <CSS 2026 report text>   # v2.0: CSS 2026 SAR, stage and TIR tables -> css2026/, css_sar.json, css_decomp.json, css_tir.json
python3 -I pitph.py              # v2.0: powerhouse passages by year (CSS 2023 Ch. 8 equations, all eight dams) -> pitph.json
python3 -I splice.py             # survival record (snake_sar.json; v2.0: CSS 2026 for every complete year)
python3 -I ocean_model.py        # builds ocean_years.csv from the raw inputs in ocean/, dart_env/, sar/
python3 -I mgmt.py               # CSS transport ratios by conditions (mgmt.json)
python3 -I pitph_models.py       # v2.0: spill (LGR %) vs powerhouse-passage comparisons
# timing/: within-season barged vs in-river curve, smolt years 2019-2023 (PTAGIS; see timing/README.md)
python3 -I pitph_sub.py          # v2.0: subyearling (fall Chinook) powerhouse passages, CSS 2023 Table 8.4, May 20 - Jul 15
python3 -I fall_chinook.py <CSS 2026 report text>  # v2.0: stand-alone wild fall Chinook record (descriptive) -> fall_chinook.json
python3 -I report_analysis.py    # correlations, tiered Model A fits, leave-one-out skill
python3 -I mgmt_model.py         # Model B stage fits and multipliers
python3 -I combo.py              # Model A x Model B by year
python3 -I math2.py              # selection-inclusive leave-one-out, median vs mean check
python3 -I decision_test.py      # April-May decision test with archived NWRFC forecasts
cd .. && node pipeline/validate_app.js && python3 -I analysis/validate_history.py   # validation (paper Tables 11-12, Supplement S2)
python3 -I pipeline/build_model.py && node pipeline/test_model.js
cd paper/v2 && bash make.sh            # manuscript (needs pandoc); python3 verify_b.py / verify_all.py re-check every number
```

`test_model.js` confirms the app reproduces the study's Model A and Model B results for every year and species (64 of 64 checks).

Large raw downloads are not stored here: the PTAGIS exports used in `analysis/timing/` (queries described in `timing/README.md`) and the CSS 2026 and 2023 annual report PDFs (fpc.org). DART data are fetched by `pull_sar.py`, `pull_sar2.py` and `pull_env.sh`.

## Data sources

All public: Fish Passage Center Comparative Survival Study (2026 draft report; 2023 report Chapter 8); Columbia Basin Research DART; PTAGIS (Pacific States Marine Fisheries Commission; free account); NOAA NCEI (ERSST v5 PDO); NOAA CCIEA on ERDDAP (copepods, June juvenile salmon survey, habitat compression, marine heatwaves); NOAA Northwest River Forecast Center (water-supply forecasts for Lower Granite, LGDW1). Full list in the paper's references.

## Licence and citation

Code: MIT. Paper and derived data tables: CC BY 4.0. See `LICENSE` and `CITATION.cff`. Archived on Zenodo: https://doi.org/10.5281/zenodo.25533998 (all versions; earlier versions v1.0-review, v1.0.1-review and v1.1.0 used the CSS 2021 report and are superseded by v2.0).

AI assistance: data assembly, statistical analysis, charts and first drafts were done with Claude (Anthropic). The author directed the work, reviewed the results and is responsible for the content.

Contact: hello@fish4cast.net

## Deployment

Hosted on Cloudflare Pages (project `salmon-survival-study`, build output directory `site`, no build command).

| Branch | Address | Use |
|---|---|---|
| `main` | https://salmon.rifflecompass.com (also salmon-survival-study.pages.dev) | production |
| `dev` | https://dev.salmon-survival-study.pages.dev | QA before merging to `main` |

Every push publishes automatically. Work on `dev`, check the preview, then merge to `main`.
The daily input refresh (`.github/workflows/update-data.yml`) commits `site/data/current.json` to `main` at about 6:17 am Mountain.
The redirect rule on rifflecompass.com that sends the domain to fish4cast.net excludes `salmon.rifflecompass.com`.
