::: {custom-style="Title"}
Forecasting Survival of Wild Snake River Chinook Salmon and Steelhead and the Gains Available from Barging and Spill
:::

Running head: Snake River survival forecasts and dam operations

Adam Stein

Fish4Cast (Caddis Holding Company, LLC), Eagle, Idaho, USA

Corresponding author: Adam Stein (astein@fish4cast.net)

**Preprint.** This manuscript has not been peer reviewed. It is formatted to the author guidelines of the *North American Journal of Fisheries Management* and has not been submitted to or accepted by that journal. Version 2.0.1 (draft for review), December 2026. Version 2.0 rebuilds every result on the Comparative Survival Study's 2026 draft annual report and its powerhouse-passage method; version 1.1.0 and the code, data and earlier versions are at https://doi.org/10.5281/zenodo.25533998.

# Abstract

**Objective:** Survival of wild Snake River spring–summer Chinook Salmon *Oncorhynchus tshawytscha* and steelhead *O. mykiss* (anadromous Rainbow Trout), measured as smolt-to-adult return (SAR), swings widely from year to year and seldom reaches the 2–6% recovery goal. This study separates the survival that natural conditions set from the change that dam and barging operations can make within it.

**Methods:** Two forecasts were built from 30 years of tagged-fish survival (Comparative Survival Study [CSS] 2026 draft annual report, every complete smolt year 1994–2023), NOAA ocean indicators and dam records. Model A forecasts SAR from natural conditions under average operations, with log-linear regressions on four inputs that post on a fixed schedule from April to winter: winter Pacific Decadal Oscillation, spring river temperature at Lower Granite Dam, NOAA's June juvenile salmon catch, and southern copepod biomass. Model B splits survival into river and ocean stages and estimates how much juvenile transportation (barging) and spill change survival under the same conditions; spill enters as the number of powerhouses a juvenile passes at all eight dams, computed with the CSS dam equations. Both were checked by leave-one-year-out refits. PIT-tag records for 2019–2023 were used to estimate how the benefit of barging changes through the season.

**Results:** SAR ranged from {{ch_min}}% to {{ch_max}}% for Chinook Salmon (median {{ch_med}}%) and from {{st_min}}% to {{st_max}}% for steelhead (median {{st_med}}%). Ocean conditions were the largest driver. Out of sample, Model A explained about 30% of the year-to-year variation for Chinook Salmon and about half for steelhead, and held-out forecasts missed measured SAR by a typical factor of {{ch_ho_factor}} and {{st_ho_factor}} with no meaningful bias. In the Comparative Survival Study's cohort-level analysis, fewer powerhouse passages clearly raised steelhead in-river survival and had a smaller effect for Chinook Salmon; in this study's annual record the steelhead pattern rests mostly on the 2001 drought year. Compared with average operations, the best operating choice raised survival by up to {{ch_best_hi}} for Chinook Salmon (median {{ch_best_med}}) and {{st_best_lo_n}}–{{st_best_hi}} for steelhead (median {{st_best_med}}), with the largest gains in hot, low-flow springs. Barging was favored for Chinook Salmon in {{ch_years_n_barge}} of {{ch_years_n}} springs; in the six cool, big-water springs the river was favored by small margins, and measured returns of barged and in-river fish there were about equal or slightly favored the river. Within a season, barged Chinook Salmon did no better than in-river fish before early May and clearly better after mid-May.

**Conclusion:** Nature sets the range of survival; operations move it within that range, most in the years when nature is worst. The best operation depends on species, timing and that spring's conditions, not on one lever alone.

# Lay Summary

Ocean conditions set how many wild Snake River salmon and steelhead return; dam operations change it within that range. Our forecasts show managers each spring whether barging or spill should give better survival, and about how much.

**Keywords:** Chinook Salmon; steelhead; smolt-to-adult return; Snake River; Columbia River; juvenile transportation; spill; powerhouse passage; ocean indicators; Pacific Decadal Oscillation; forecasting

# Introduction

Wild Snake River spring–summer Chinook Salmon *Oncorhynchus tshawytscha* and steelhead *O. mykiss* (anadromous Rainbow Trout) migrate as smolts through eight dams on the lower Snake and Columbia rivers, spend one to three years at sea, and return through the same dams as adults. Their survival over that cycle, the smolt-to-adult return (SAR), varies by more than an order of magnitude among years and has seldom reached the 2–6% range set as the recovery goal. Managers cannot change the ocean, but they can change the river: how many smolts are collected and barged around the dams (juvenile transportation), how much water is spilled rather than sent through turbines and bypasses at each of the eight dams, how reservoirs are drawn down, and how storage is released.

This study builds two forecasts of survival for wild Snake River spring–summer Chinook Salmon and steelhead, measured as SAR: the share of young fish leaving Lower Granite Dam that come back to it as adults. **Model A** forecasts survival from natural conditions alone (ocean and river), assuming average dam operations. **Model B** takes the same conditions and asks how much survival changes when barging and spill are best managed in a given spring. The gap between the two models is how much management can improve survival in a given year. Both models rest on 30 years of tagged-fish survival from the Comparative Survival Study (CSS; Fish Passage Center, 2026), NOAA ocean indicators, and records from all eight dams between Lower Granite and Bonneville. Spill is measured the way the CSS now measures it: as the number of powerhouses (turbines or bypass systems) a juvenile passes on the way to the ocean, computed dam by dam from flow, spill and surface-passage structures (McCann et al., 2023).

Forecasting Columbia Basin salmon survival from ocean and river conditions is established science. Table 1 summarizes the published models this study builds on.

**Table 1.** Published models that forecast Columbia Basin salmon survival or returns, and how they relate to this study.

| **Study** | **What it forecasts** | **Inputs** | **Method and skill** | **Relation to this study** |
|------------------------|------------------------------|------------------------------------|------------------------------|------------------------------------------|
| Scheuerell and Williams (2005) | Snake wild spring/summer Chinook SAR, 1964–2000 | Coastal upwelling (April, September, October) | Bayesian dynamic linear model; one-year-ahead forecast R² 0.71 | Spring upwelling adds almost nothing for Snake Chinook in 1994–2023; newer food-web indicators carry the signal |
| Petrosky and Schaller (2010) | Snake wild Chinook and steelhead SAR, 1964–2006 | PDO, upwelling, sea temperature; water travel time, powerhouse passages, share barged, river temperature | Multiple regression; R² 0.46–0.52 | Closest match. Agrees that river temperature matters for steelhead. They put operations in one equation; this study separates them into Model B |
| Burke et al. (2013) | Spring Chinook adult counts at Bonneville, Ice Harbor and Priest Rapids | 31 ocean and biological indicators, incl. copepods, June juvenile catch, PDO, jacks | Principal-component regression; fitted R² 0.69–0.86; 12–21% error in two test years | Same leading indicators. Forecasts counts directly with many inputs; this study forecasts survival with one or two |
| NOAA NWFSC ocean indicators (annual) | Outlook for coho and Chinook returns | Ranked ocean indicators ("stoplight" table) | Qualitative annual outlook | Source of this study's ocean inputs |
| Comparative Survival Study (Fish Passage Center, 2026; McCann et al., 2023) | Survival by life stage for Snake and Columbia stocks; effects of powerhouse passage and water travel time | Water travel time, powerhouse passages (PITPH), ocean indices; barging ratios | Cohort-level regression and life-cycle decomposition | Source of this study's survival record, stage estimates and powerhouse-passage equations; Model B is built on CSS's split of survival into in-river, barged and ocean stages |

What this study adds is (1) a natural forecast and a managed forecast kept separate, so the effect of operations can be read directly; (2) a tiered schedule that produces a forecast in April and sharpens through winter; (3) a single, current survival record through smolt year 2023, with honest out-of-sample skill; (4) operating recommendations by spring flow, temperature and timing within the season. The out-of-sample skill of the final models ({{ch_t4_loo}} for Chinook Salmon, {{st_t4_loo}} for steelhead) is the share of the year-to-year swing predicted when each year is left out of the fit. It is a stricter test than the fitted R² most of these studies report, so the numbers are not directly comparable.

The objectives were to (1) identify which natural conditions drive year-to-year survival and by how much, (2) build a natural-conditions forecast (Model A) that updates as its inputs post, (3) build a managed forecast (Model B) that estimates how much barging and spill can change survival under the same conditions, (4) check both against historical outcomes, and (5) translate the results into operating recommendations by spring conditions and timing.

# Methods

## Survival data

Survival for Snake River wild spring–summer Chinook Salmon (1994–2023) and wild steelhead (1997–2023) comes from one source, the CSS 2026 draft annual report (Fish Passage Center, 2026): Table B.1 for Chinook Salmon (Lower Granite to Lower Granite, without jacks) and Table B.37 for steelhead. CSS counts the full tagged population, including fish that pass the dams undetected. Every smolt year in those tables is used except those CSS itself marks as incomplete: Chinook Salmon 2024 (adults still returning) and, for the transport ratio only, steelhead 2023. The same rule is applied in every table. Steelhead stage estimates for 1994–1996 appear in the CSS stage table but come from a different method (Petrosky & Schaller, 2010) rather than CSS tags, so they are not used. Smolt years 2024 and later are still returning and are left out of the model fits.

Version 1 of this study used CSS estimates through 2018 (Fish Passage Center, 2021) and DART estimates scaled to CSS for 2019–2023. The 2026 report replaces both. It revises a few earlier SAR values slightly (for example, Chinook Salmon 1994 from 0.43% to 0.57% and 2017 from 0.17% to 0.13%) and revises the pre-2006 stage estimates substantially; all results here use the 2026 values.

Ocean measures come from NOAA's California Current Integrated Ecosystem Assessment, the PDO, ONI and NPGO indices, and NOAA's Newport copepod and June juvenile salmon surveys. River measures are DART daily records at all eight dams. Every measure is lined up to the year the smolts migrated.

## Environmental and operating inputs

Ocean inputs were the winter Pacific Decadal Oscillation (PDO; NOAA National Centers for Environmental Information [NCEI], n.d.), the Oceanic Niño Index (NOAA Physical Sciences Laboratory, n.d.), the North Pacific Gyre Oscillation (Di Lorenzo, n.d.), and NOAA California Current Integrated Ecosystem Assessment (CCIEA) indicators: Newport copepod biomass anomalies, the June juvenile salmon survey, the habitat compression index (cool-water habitat), coastal upwelling indices and marine heatwaves (NOAA CCIEA, n.d.; NOAA Northwest Fisheries Science Center, n.d.). Marine heatwave area is the largest area of any CCIEA heatwave event active in May–September, wherever it sat offshore; version 1 counted only events within 400 km of the coast, which left out the large 2019 offshore event (Amaya et al., 2020). The Bakun upwelling index at 45°N came from NOAA's Pacific Fisheries Environmental Laboratory (n.d.). River inputs were DART daily flow, spill and water temperature (Columbia Basin Research, 2026b), averaged over April 15–June 15 of the migration year at Lower Granite (LGR) unless stated otherwise. Flow is reported in thousands of cubic feet per second (kcfs; 1 kcfs = 28.3 m³/s), the unit used in Columbia River operations. All inputs are listed by year in Supplement S1.

The four Model A inputs, all for the smolt's migration year, were: PDOᵂ = mean PDO, December through March before migration (NOAA NCEI). T = mean Lower Granite water temperature, April 15–June 15, °C (DART). J = NOAA June juvenile salmon survey, yearling Chinook Salmon catch, log₁₀(fish per km + 1) (CCIEA). C = NWFSC southern copepod biomass anomaly off Newport, May–September mean (CCIEA).

## Powerhouse passages

Spill at a single dam is a crude measure of what a juvenile experiences: what matters is how many of the eight dams it passes through a powerhouse (turbine or bypass) rather than over a spillway or surface weir. The CSS index of powerhouse passages (PITPH) was computed for every year from the CSS 2023 dam equations (McCann et al., 2023, Chapter 8, Tables 8.2 and 8.3). At Lower Granite, Little Goose, Lower Monumental, Ice Harbor, McNary and John Day, the bypass share is logit(bypass) = logit(FGE) + b₁·(flow − 24 or 115 kcfs) + b₂·spill% + b₃·weir, and the powerhouse share is that bypass share divided by fish guidance efficiency (FGE); at The Dalles and Bonneville the equations give the powerhouse share directly. Below 15% spill the powerhouse share is set to one minus the spill share, as CSS recommends. PITPH is the sum over the eight dams (0 to 8), using DART daily outflow and spill averaged April 15–May 31. Surface weirs and the Bonneville corner collector enter in the years they came into service: Lower Granite 2001, Ice Harbor 2005, McNary 2007, Lower Monumental and John Day 2008, Little Goose 2009, and the corner collector 2004 (Bonneville Power Administration, 2010). Two inputs are not public and were tested: Bonneville's split of flow between its two powerhouses (varying it from 20% to 60% changed PITPH by up to 0.19, typically about 0.1; 40% was used) and The Dalles Chinook Salmon intercept, printed as 1.00 (0.995 was used). The results reproduce the CSS 2026 averages for its four operating regimes ({{pitph_2001}} against 7.7 in 2001; {{pitph_e1}} against 3.2 in 1998–2006; {{pitph_e2}} against 2.0 in 2007–2019; {{pitph_e3}} against 0.6 in 2020–2025).

## Statistical analysis

Survival behaves multiplicatively: each factor scales the odds of a smolt returning, so the effects add on the log scale, and that is how both models are built. A forecast should start in April of the migration year and sharpen as each new piece of data posts, ending with the full model in winter, one to three years before the adults return.

Correlations are Pearson r between each measure and the natural log of SAR, by smolt year. "Change per 1 SD" is exp(|slope| × SD) − 1 from a one-variable fit.

Models are ordinary least squares on ln(SAR%). Out-of-sample skill is leave-one-year-out R². With about 26 years, models are capped at two inputs. Forecasts are reported as medians, exp(prediction), rather than means, exp(prediction + σ²/2), which run about {{mean_med_pct}} higher. We chose the median because survival is strongly right-skewed, because CSS and NOAA summarize SAR as geometric means, and because it did better when each year was held out: actual survival landed above the median forecast in {{ch_above_med}} (Chinook Salmon) and {{st_above_med}} (steelhead) of years, against {{ch_above_mean}} and {{st_above_mean}} for the mean forecast. A stricter test that re-chooses the inputs inside each held-out fold, from ten candidate indicators, is reported in Results.

Transport ratios (TIR) are CSS estimates of barged ÷ in-river SAR for wild fish (Fish Passage Center, 2026, Tables A.46 and A.57). Flow groups use DART Lower Granite flow, April 15–June 15.

## Model A: natural conditions

Model A represents expected survival from ocean and river conditions under the mix of operations used historically (on average about half of fish barged: {{ch_pt_mean}} for Chinook Salmon and {{st_pt_mean}} for steelhead, with spill around a third of flow).

Its form is *SAR% = exp(a + b₁·x₁ + b₂·x₂)*. Use the highest tier whose inputs have been posted for that smolt year. The forecast is the median (geometric-mean) survival. The range is ±1 residual SD on the log scale, which covered about two years in three both in the fit and when each year was held out.

Inputs post on a fixed schedule, so Model A is run in tiers: Tier 1 in April (winter PDO), Tier 2 in mid-June (adding spring river temperature), Tier 3 in July (adding the June juvenile catch) and Tier 4, the final model, in winter (adding the May–September copepod anomaly).

## Model B: managed barging and spill

Model B uses the CSS split of each year's survival into stages (Fish Passage Center, 2026, Tables B.132 and B.133; Chinook Salmon 1994–2023, steelhead 1997–2023). Survival through the dams is the part managers control; survival in the ocean and on the adult migration is not. **SAR = S × Soa**, where system survival **S = pT × 0.98 × D + (1 − pT) × SR**.

-   pT = share of the run barged (management)

-   SR = survival of fish left in the river, Lower Granite to Bonneville (depends on water temperature, flow and powerhouse passages)

-   D = survival of barged fish after release relative to in-river fish (delayed barging mortality); 0.98 = survival on the barge

-   Soa = survival from below Bonneville back to Lower Granite as adults (ocean and adult migration)

SR is modeled on the logit scale, D and Soa on the log scale. D is summarized on the log scale, so its average is the geometric mean ({{ch_d_gm}} Chinook Salmon, {{st_d_gm}} steelhead); arithmetic means ({{ch_d_mean}} and {{st_d_mean}}) are pulled up by a few extreme years such as 2001. Model B uses only ratios of system survival, so differences between CSS's life-cycle SAR and the survival series above cancel. Model B inputs were: T = Lower Granite water temperature, April 15–June 15 (°C); Flow = Lower Granite flow, same window (kcfs); PITPH = powerhouse passages (above); J = NOAA June juvenile catch. A spill scenario means that spill percentage at every dam, converted to PITPH with that year's flows. With operations set to what actually happened, the assembled model reproduces CSS survival with R² {{ch_b_r2}} for Chinook Salmon and {{st_b_r2}} for steelhead. All model inputs are listed year by year in Supplement S1, and the validation details are in Supplement S2.

Model B was applied in three steps:

1.  Compute system survival S under three operating modes: average operations (pT {{ch_avg_pt}} Chinook Salmon / {{st_avg_pt}} steelhead, PITPH at its 1994–2023 average); barge mode (pT 0.95, spill 15% at every dam); and in-river mode (pT 0.10, spill 40% at every dam).

2.  Management multiplier = S(best mode) ÷ S(average operations). It depends only on river conditions, because ocean survival cancels out.

3.  Model B forecast = Model A forecast × management multiplier. The poor-operations bound uses pT 0.05 and spill 10%.

Flex spill (about 60% at every dam, 2020 onward) corresponds to about 0.6 powerhouse passages, inside the range of the fit data (lowest fitted PITPH {{ch_pitph_min}} for Chinook Salmon and {{st_pitph_min}} for steelhead), so it is no longer an extrapolation as it was in version 1.

The public forecast application runs a finer version of the same model: it searches spill from 0% to 60% in 5-point steps, compares barging every collected fish with returning them to the river, caps the barged share at what the dams can collect at that spill (from the same CSS equations), and keeps the search inside the 1994–2023 range of powerhouse passages.

## Barging through the season

Model B works with whole seasons. To see how the benefit of barging changes within a season, PIT-tag records for wild fish tagged above Lower Granite were analyzed for smolt years 2019–2023 (PTAGIS, Pacific States Marine Fisheries Commission, 2026): 18,882 wild Chinook Salmon (208 returning adults) and 11,181 wild steelhead (152 adults) first detected at the Lower Granite juvenile facility and then either barged or returned to the river. Routes followed a simplified version of the DART PIT-tag transportation filter, with Fish Passage Center daily transport records (Columbia Basin Research, 2026d). Adult return (Chinook Salmon without jacks) was modeled by logistic regression with migration-year fixed effects, so ocean conditions and anything else shared by a year's fish are absorbed; the terms were route × (passage date, spill and flow on the passage day) plus date². Ranges come from 300 refits resampling whole passage days within each year. The comparison group is fish collected and returned to the river, not the CSS never-collected group, so levels differ somewhat from the CSS transport ratio; the seasonal pattern is the result of interest. As a check, each year's barged ÷ collected-and-returned ratio fell inside the CSS 2026 90% interval for the transport ratio in 9 of 10 species-years (the exception, steelhead 2020, was higher; the 2023 steelhead CSS value is marked incomplete).

## Wild fall Chinook Salmon

Wild Snake River fall Chinook Salmon migrate as subyearlings in summer, not spring, so they are treated separately and only on their own data. The CSS 2026 report gives wild fall Chinook Salmon SAR for four migration years (Table B.54: 2006, 2008, 2009, 2011), in-river survival for three (Table A.8) and the transport ratio for two (Table A.70). Summer river conditions were averaged over May 20–July 15, the CSS window for subyearlings, and summer powerhouse passages were computed with the CSS subyearling equations (McCann et al., 2023, Table 8.4) as the mean of daily values; this method gives {{fc_2025_ours}} for 2025, against the {{fc_2025_css}} that CSS reports (a seasonal average of flow and spill gives {{fc_2025_seasonal}}). Four years cannot support a forecast, so no model was fitted.

## From survival to returning adults

Adults returning in year R were computed as the sum over ocean ages k of (wild smolts reaching Lower Granite in year R−k) × SAR(that smolt year) × (share returning at ocean age k).

-   Ocean-age split of adults, DART 2002–2021: Chinook Salmon {{ch_age1}} after 1 year at sea (jacks), {{ch_age2}} after 2, {{ch_age3}} after 3. Steelhead {{st_age1}} after 1 year, {{st_age2}} after 2, {{st_age3}} after 3.

-   So, an adult return year mixes two or three smolt years. A Chinook Salmon return is mostly set by survival two years earlier; a steelhead return is split between one and two years earlier.

-   Smolt numbers come from the annual estimate of wild smolts arriving at Lower Granite. Multiply by the forecast SAR and the age shares, then add the smolt years together.

## Validation against historical outcomes

The forecast application (see below) was run over every historical year and its outputs compared with what actually happened. Model A is checked against measured survival (SAR) for 1994–2023. Model B is checked against CSS's measured system survival under the operations actually used each year (with that year's dam flows, surface weirs and powerhouse passages), and against CSS's measured transport ratio (TIR): the return rate of barged fish divided by that of fish left in the river, the direct year-by-year record of how managed and unmanaged fish fared.

Each check is shown two ways. Full fit is the app as published, with every year inside the fit. Held out refits the model without the year being predicted (leave one year out), so the prediction never saw the outcome; this is the honest measure of forecast error. A typical miss of ×/÷ 1.5 means measured survival was usually within a factor of 1.5 of the forecast, above or below.

## Decision timing

The operating-mode decision must be made between late April and mid-May, before most smolts reach Lower Granite Dam and pass the seven dams below it. To test whether it can be made that early, spring flow was projected from NOAA Northwest River Forecast Center April–September water-supply forecasts for Lower Granite Dam (NOAA Northwest River Forecast Center, n.d.), issued by April 15, May 1 and May 15, and spring temperature from the average to date plus the average rise to the full April 15–June 15 window. Model B's own choice between barge mode and in-river mode, including powerhouse passages at all eight dams, was then made from these projections and compared with the choice made from full-season data.

## Forecast application

The models in this paper run as a public web application at [[salmon.rifflecompass.com/app]{.underline}](https://salmon.rifflecompass.com/app/). Each day it pulls the inputs from their public sources (NOAA NCEI for the PDO, the NOAA Northwest River Forecast Center for the Lower Granite water-supply forecast, DART for flow, spill and temperature, and NOAA CCIEA for copepods and the June juvenile survey), records when each posted, and marks it final, projected or pending. Users can enter their own flow and temperature, as a forecast or an actual value.

For the coming spring it shows the Model A forecast from the highest tier available; the best operation for Chinook Salmon, steelhead or both species together (with a choice of how to balance them and a lowest allowed spill); the result for each species under that operation; the chance that the choice stays best given the uncertainty in projected flow and temperature; and the within-season timing curve. A separate page shows the wild fall Chinook Salmon record. The app's code is checked against the study on every change: it reproduces the Model A and Model B results in this study for every year and species. The app makes forecasts; it does not direct dam operations.

## Use of artificial intelligence

Data assembly, statistical analysis, charts and first drafts of the text were done with the help of an AI assistant (Claude, Anthropic). The author directed the work, reviewed the results, edited the manuscript and is responsible for its content.

# Results

## Survival varies widely and seldom reaches the recovery goal

Survival of wild Snake River fish varied about {{ch_fold}}-fold for Chinook Salmon and {{st_fold}}-fold for steelhead between the best and worst years (Chinook Salmon {{ch_min}}–{{ch_max}}%, median {{ch_med}}%; steelhead {{st_min}}–{{st_max}}%, median {{st_med}}%; Figure 1). Chinook Salmon reached the 2% recovery floor in {{ch_ge2}} of {{ch_n}} years and steelhead in {{st_ge2}} of {{st_n}}.

{{FIG:1}}

## Environmental drivers

Table 2 ranks factors by how much of the year-to-year swing in survival each factor explains on its own. "Change per 1 SD" is how much survival moves when the factor shifts by one typical year's worth.

**Table 2.** Factors ranked by how much of the year-to-year swing in survival each explains on its own. r = correlation with ln(SAR); change per 1 SD = how much survival moves when the factor shifts by one standard deviation. Row 9 gives standardized coefficients from the CSS cohort-level model (Fish Passage Center, 2026, Table 2.6), which are not on the same scale.

{{TABLE:T2}}

### The ocean is the largest driver

The strongest single signal is what the young fish eat in their first summer at sea. When warm-water copepods dominate off Oregon (lean, small species), survival falls (Figure 2). Across {{ch_n_cop}} years for Chinook Salmon and {{st_n_cop}} for steelhead, years with more warm-water copepods had lower survival (correlation {{ch_r_cop}} for Chinook Salmon and {{st_r_cop}} for steelhead, where −1 would mean a perfect opposite relationship). Copepods alone line up with about a third of the year-to-year swings in Chinook Salmon survival and about half for steelhead. One standard deviation of change moves Chinook Salmon survival about {{ch_sd_cop}} and steelhead about {{st_sd_cop}}. NOAA's June trawl, which counts how many young Chinook Salmon are alive a few weeks after reaching the ocean, is the most direct check: {{ch_r_jc}} for Chinook Salmon. Broader temperature indices point the same way but more weakly: winter PDO {{ch_r_pdo}} / {{st_r_pdo}}, cool-water habitat {{ch_r_hab}} / {{st_r_hab}}. They measure the conditions that create good or poor food, rather than the food itself.

Evidence across years:

-   1998 (strong El Niño, warm copepods): steelhead {{st1998}}%, among the worst.

-   1999–2000 (ocean flips to a cold regime): Chinook Salmon {{ch1999}}% and {{ch2000}}%, steelhead {{st1999}}% and {{st2000}}%.

-   2008 (the most food-rich ocean in the record: the fewest warm-water copepods and a record June catch): the best survival for both species.

-   2014–2017 ("Blob" marine heatwave, southern copepods dominate): Chinook Salmon {{ch2017}}–{{ch2014}}%, steelhead as low as {{st2015}}%.

Marine heatwave area on its own is now a weak signal ({{ch_r_mhw}} Chinook Salmon, {{st_r_mhw}} steelhead). Once offshore events are counted, large heatwaves occurred in most years after 2013, including good ones, so area alone does not separate good years from bad. The 2015 heatwave (Bond et al., 2015) and the large 2019 offshore event ({{hw2019}} million km²; Amaya et al., 2020) are both in the record.

Coastal upwelling adds little for Snake River Chinook Salmon ({{ch_r_upw}}). For steelhead, spring upwelling (April–June, 45°N) shows a strong negative correlation ({{st_r_upw}}): more upwelling, lower survival. That runs opposite to the expected direction and to Petrosky and Schaller (2010) and moves with warm river years. We have no mechanism for it, so it is reported here and left out of the models. The same ocean pattern, survival falling when warm-water copepods dominate and rising when cool-water habitat expands, shows up in every Columbia Basin Chinook Salmon and steelhead stock DART tracks. The one exception is Mid-Columbia Coho Salmon *O. kisutch*. Their survival shows no relationship to any of these signals (all correlations within ±{{coho_rmax}}). The likely reasons are that this is a young, mostly hatchery reintroduction program whose own changes outweigh the ocean signal, that Coho Salmon spend less time at sea and feed farther south than where these indicators are measured, and that NOAA's catch index tracks young Chinook Salmon rather than Coho Salmon.

{{FIG:2}}

### The river: temperature first, then powerhouses and travel time

Spring water temperature at Lower Granite is the strongest river signal. It is {{st_r_temp}} for steelhead, about as strong as the winter PDO, and {{ch_r_temp}} for Chinook Salmon. For Chinook Salmon, river temperature adds little once the ocean measures are in the model, because warm springs and warm oceans tend to arrive together. For steelhead it remains in the best model after accounting for ocean food: each 1°C of extra spring warmth cuts survival by about {{st_temp_cut}}, though with {{st_temp_n}} years the 95% range runs from about a {{st_temp_cut_lo}} cut to a small increase, so the size of the effect is not pinned down. Warmer water speeds up predators, raises disease and stress, and drains the smolts' energy before they reach salt water.

The CSS 2026 cohort-level analysis, which uses two-week groups of tagged fish from 1998 to 2025 and so has far more data points than an annual record, isolates two hydrosystem effects (Fish Passage Center, 2026, Tables 2.3, 2.6–2.8). Fewer powerhouse passages raise juvenile in-river survival (standardized coefficient −0.12 for Chinook Salmon, −0.40 for steelhead), raise SAR (−0.35 and −0.41) and shrink the advantage of barging (TIR coefficient +0.22 and +0.50); for Chinook Salmon they also raise ocean survival (−0.27), a delayed effect of passage. Shorter water travel time works the same way. All of these 95% intervals exclude zero.

In this study's annual data the picture differs by species (Figure 8). In Model B, steelhead in-river survival falls as powerhouse passages rise ({{st_sr_pitph_b}} on the logit scale per powerhouse, t = −4.1), and using PITPH in place of Lower Granite spill raised the out-of-sample skill of the steelhead in-river model from 0.36 to 0.47. That steelhead result depends mostly on one year, 2001 (drought, no spill, 7.7 powerhouse passages): refit without 2001, the coefficient falls to −0.08 (t = −0.9). 2001 is kept, as every complete year is, but the annual record alone does not establish the spill effect for steelhead; the CSS cohort-level analysis does. For Chinook Salmon the coefficients point the same way as CSS for in-river survival, the transport ratio, ocean survival and the barging after-effect, but none is significant in 29 annual values, and without 2001 the in-river coefficient turns positive (t = 2.0); in CSS's own regime comparison, Chinook Salmon juvenile survival at average conditions was flat across operating eras (0.55–0.56). Spill at a single dam, the measure used in version 1, does not show these effects at all: correlation with ln(SAR) {{ch_r_lgrspill}} (Chinook Salmon) and {{st_r_lgrspill}} (steelhead) for Lower Granite spill, and {{ch_r_bonspill}} and {{st_r_bonspill}} for Bonneville spill, whose highest pre-2020 levels (an average of {{bon_spill_1419}}% in 2014–2019) came during the warm-ocean years. Version 1's conclusion that spill had little effect came from that crude measure; the CSS cohort-level results show it does not hold for steelhead.

Timing within the season matters too. Scheuerell et al. (2009), working with more than 40,000 tagged fish, found smolts reaching the estuary in early to mid-May survived to adulthood 4 to 50 times better than those arriving in mid-June. At the year level, median arrival date ran the other way for Chinook Salmon (later years had higher survival, r {{ch_r_arr}}) and showed nothing for steelhead (r {{st_r_arr}}), because cold years both slow migration and bring good oceans.

### Flow: weak alone, decisive in combination

Spring flow by itself barely correlates with overall survival (Chinook Salmon {{ch_r_flow}}, steelhead {{st_r_flow}}), yet it clearly helps fish that migrate in the river: survival from Lower Granite to Bonneville rises with flow (correlation {{st_r_srflow}} for steelhead and {{ch_r_srflow}} for Chinook Salmon, CSS 2026 stage estimates). Two things hide that effect in the overall numbers. First, ocean conditions swing far more from year to year than flow does, and independently of it (flow and the ocean indicators are essentially uncorrelated, {{r_flow_ocean_lo}} to {{r_flow_ocean_hi}}), so the ocean's larger swings mask flow's smaller effect. Second, in low-flow years fish that are barged fare relatively better than fish left in the river, which partly offsets the river losses. The low-flow years show how these factors combine (Table 3):

**Table 3.** Low-flow springs at Lower Granite Dam and the conditions that came with them.

| **Spring** | **Flow at Lower Granite** | **Other conditions** | **Chinook SAR** | **Steelhead SAR** |
|------------|------------------|------------------------------------------------|------------|------------|
| 1994 | {{flow1994}} kcfs | Hottest spring river of the 1994–2023 record ({{temp1994}}°C), warm ocean | {{ch1994}}% | not measured |
| 2001 | {{flow2001}} kcfs | No spill, near-total barging ({{pt2001}} of Chinook Salmon), cool ocean with good habitat | {{ch2001}}% | {{st2001}}% |
| 2015 | {{flow2015}} kcfs | Hot river ({{temp2015}}°C), "Blob" marine heatwave; only {{pt2015}} of Chinook Salmon barged | {{ch2015}}% | {{st2015}}% |
| 2021 | {{flow2021}} kcfs | Average-to-good ocean, slightly warm river (McNary {{mcn2021}}°C vs. a typical {{mcn_mean}}°C; Lower Granite temperature missing) | {{ch2021}}% | {{st2021}}% |

Low flow is dangerous when it comes with a hot river and a warm ocean, as in 1994 and 2015, when Chinook Salmon survival fell to {{ch1994}}% and {{ch2015}}%. It matters much less when the ocean is good and most fish are barged around the river, as in 2001, when survival held at {{ch2001}}% for Chinook Salmon and {{st2001}}% for steelhead despite the lowest flow in the table. 2021 sits in between: low flow and a slightly warm river with a good ocean gave Chinook Salmon survival near the median ({{ch2021}}%) and steelhead well below it ({{st2021}}%). At the other end, 1997's record flow ({{flow1997}} kcfs) gave Chinook Salmon a survival of {{ch1997}}%, more than twice the median, in the year with the worst cool-water ocean habitat in our 42-year record. That is the clearest sign in the record that big water can partly offset a bad ocean, at least for Chinook Salmon. It is one year, so it is a hint, not a rule.

### Compounding and offsetting events

Because survival multiplies through each life stage, bad conditions in the river and the ocean compound, and good conditions in one can partly cancel bad conditions in the other (Figures 3, 4).

-   **Compounding, worst outcomes:** 2015 (drought at {{flow2015}} kcfs + hot river at {{temp2015}}°C + the "Blob" marine heatwave) produced the lowest steelhead survival of the 1997–2023 record, {{st2015}}%, and Chinook Salmon at {{ch2015}}%. 1994 ({{flow1994}} kcfs, the hottest spring river of the record at {{temp1994}}°C, warm ocean) gave Chinook Salmon {{ch1994}}%. 2005 (poor ocean, below-average flow) gave Chinook Salmon {{ch2005}}%. The lowest Chinook Salmon survival of the record, {{ch2017}}% in 2017, came after the heatwave years despite high flow ({{flow2017}} kcfs).

-   **Compounding, best outcomes:** 2008 (cold, food-rich ocean + cool river) gave the record highs: {{ch2008}}% Chinook Salmon and {{st2008}}% steelhead. 1999–2000 (ocean regime flips cold) were close behind.

-   **Offsetting, river rescues a bad ocean:** 1997 had the largest spring flow in the record ({{flow1997}} kcfs) and the worst cool-water ocean habitat in the 42-year record (1985–2026), yet Chinook Salmon survival was {{ch1997}}%, more than double the median. Steelhead did not get the same lift ({{st1997}}%, below median).

-   **Offsetting, ocean and barging rescue a drought:** 2001 was the lowest-flow spring of the record ({{flow2001}} kcfs) with no spill, but a cold, productive ocean and near-total barging produced {{ch2001}}% Chinook Salmon and {{st2001}}% steelhead. Barged fish survived {{ch_tir2001}}× (Chinook Salmon) and {{st_tir2001}}× (steelhead) better than fish left in the river that year.

-   **Offsetting, a good ocean cannot fully carry a hot, low river:** 2021 had a cool PDO and plentiful ocean food, but low flow ({{flow2021}} kcfs) and a warm river; steelhead survival fell to {{st2021}}%. In 2022 the good ocean held and the river ran cool ({{temp2022}}°C): steelhead reached {{st2022}}%, well above median, while Chinook Salmon stayed below median ({{ch2022}}%), in line with an average June juvenile catch.

{{FIG:3}}

{{FIG:4}}

### Across the Columbia Basin

Table 4 compares the Snake River stocks with other Columbia Basin stocks tracked by DART.

**Table 4.** Median survival and strongest signals by Columbia Basin stock. Snake spring–summer Chinook Salmon and steelhead use the CSS 2026 record; other stocks use DART estimates. The Snake fall Chinook row combines wild and hatchery fish and is not the wild-only record described under Wild fall Chinook Salmon.

{{TABLE:T4}}

Every Chinook Salmon and steelhead stock responds to the same ocean indicators, and spring river temperature hurts every steelhead stock. Stocks with a shorter river migration (Middle and Lower Columbia) survive at higher rates than Snake and Upper Columbia stocks, which pass eight and up to nine dams respectively.

Hatchery and wild survival also move together (Figure 5), pointing to the conditions all fish share.

{{FIG:5}}

## Model A: natural-conditions forecast

Table 5 gives the Model A equations, and Figure 6 shows the final-tier forecasts against measured survival.

**Table 5.** Model A equations by tier. Use the highest tier whose inputs have posted for that smolt year.

{{TABLE:T5}}

"Out-of-sample skill" is the share of the year-to-year swing predicted when each year is held out and forecast from the others. The final steelhead model explains about half the swing out of sample and gets above/below median right in about three years of four ({{st_t4_hit}}). Chinook Salmon is harder: about 30% of the swing ({{ch_t3_loo}} for the July tier, {{ch_t4_loo}} for the winter tier, effectively the same), and the right side of the median about two years in three. These scores are somewhat optimistic, because the inputs were chosen after looking at the full record. When the choice of inputs is also repeated inside each held-out test (the best one or two of ten candidate indicators, picked by fit alone), skill is {{ch_loo_sel}} for Chinook Salmon and {{st_loo_sel}} for steelhead. For steelhead the blind search does slightly better only by picking upwelling, which runs against the expected direction; for Chinook Salmon it tends to swap in a near-duplicate of the PDO. We keep the chosen inputs because they were not found by search: copepods, the June catch and the PDO were established salmon indicators in NOAA's annual outlook before this study. Read the true skill as about 0.2–0.3 for Chinook Salmon and 0.4–0.5 for steelhead.

{{FIG:6}}

## Management levers

Managers can't change the ocean. They can change the river, half of the equation, and in bad years they can take fish out of the river entirely. Ranked by the size of the effect in the historical record (Table 6):

**Table 6.** Management levers ranked by the size of their effect in the historical record.

| **#** | **Lever** | **Measured effect** | **When it works best** |
|------|------------------------|------------------------------------------------|------------------------------|
| 1 | Barging (juvenile transport) | Barged fish survived {{ch_tir_low}}× (Chinook) and {{st_tir_low}}× (steelhead) better than in-river fish in low-flow springs; up to {{ch_tir2001}}× and {{st_tir2001}}× in 2001 | Spring flow below ~75 kcfs or water above ~12 °C; steelhead in most years; Chinook passing after mid-May |
| 2 | Spill and surface passage (fewer powerhouse passages) | Higher in-river survival for steelhead (CSS; in this study's annual data the pattern rests mostly on 2001); small for Chinook. CSS: SAR coefficient −0.35 (Chinook) and −0.41 (steelhead) per standardized unit of PITPH | When fish stay in the river; flex spill cut powerhouse passages from about 2 to about 0.6 |
| 3 | Migration timing (flow pulses, release timing, barging by date) | Smolts reaching the estuary in early to mid-May survived 4–50× better than mid-June arrivals; barging gains rise through the season | Below-average water years; late-season migrants |
| 4 | Adult passage cooling | Adults took 23.7 days Bonneville→McNary above 72 °F (22.2 °C) vs 5.0 days at 63–66 °F (17.2–18.9 °C) | Hot summers, river nearing 70 °F (21.1 °C) |
| 5 | Hatcheries | Add numbers, but hatchery survival tracks wild (r {{hat_r_ch}}–{{hat_r_st}}); can't offset a bad ocean | Larger smolts released to reach the estuary early to mid-May |

Barging and spill are not independent levers. Spill carries fish over the spillways and away from the collection systems at Lower Granite, Little Goose and Lower Monumental, so fewer fish are collected and fewer can be barged. Running high spill means barging fewer fish; barging the most fish means less spill. The real question each spring is which route is better for the fish under that spring's conditions.

### Barging

CSS measures the transport ratio (TIR): survival of barged fish divided by survival of comparable fish left in the river. Across all years it averages {{ch_tir_gm}}× for wild Chinook Salmon ({{ch_tir_y0}}–{{ch_tir_y1}}) and {{st_tir_gm}}× for wild steelhead ({{st_tir_y0}}–{{st_tir_y1}}), so barging helps steelhead much more. The benefit depends on river conditions (Figures 7, 9). In springs with flows below 75 kcfs at Lower Granite ({{ch_tir_low_years}}), barged Chinook Salmon survived {{ch_tir_low}}× better and steelhead {{st_tir_low}}×. In springs above 100 kcfs, Chinook Salmon gained nothing ({{ch_tir_hi}}×) and steelhead gained modestly ({{st_tir_hi}}×). In the warmest springs (above 12°C), the Chinook Salmon ratio averaged {{ch_tir_hot}}×.

The extreme case is 2001: the lowest flow of the record ({{flow2001}} kcfs), no spill and near-total barging. Barged Chinook Salmon survived {{ch_tir2001}}× better than the few left in the river, and steelhead {{st_tir2001}}×. Combined with a cold ocean, that produced above-median survival for both species in a drought year. Barged fish do carry a cost after release. CSS's D, which compares post-Bonneville survival of barged against in-river fish, has a geometric mean of {{ch_d_gm}} for Chinook Salmon and {{st_d_gm}} for steelhead. Barged Chinook Salmon die faster in the estuary and ocean, so barging loses for Chinook Salmon once in-river survival from Lower Granite to Bonneville rises above about 0.98 × D = {{ch_breakeven}}. Barged steelhead show no added mortality after release on average (D above 1), so for steelhead barging comes out ahead whenever survival on the barge exceeds survival in the river, which it does in every year of the record.

{{FIG:7}}

### Spill and the operating eras

Operations changed through the record, and powerhouse passages fell from about 3 in 1998–2006 to about 2 in 2007–2019 and about 0.6 under flex spill (Table 7). The CSS cohort-level model gives the cleanest comparison of eras, because it holds travel time, date and other conditions at their averages.

**Table 7.** Operating regimes: spill, powerhouse passages, and juvenile survival and barging ratio at average conditions. Juvenile survival and TIR at average conditions are CSS 2026 estimated marginal means with 95% intervals (Fish Passage Center, 2026, Tables 2.10 and 2.13); powerhouse passages are this study's values (mean of the two species) with the CSS regime averages. Observed TIR is the geometric mean of CSS annual values in this study's record (steelhead 2023 excluded as incomplete).

{{TABLE:T7}}

For steelhead, in-river survival rose as powerhouse passages fell, and barging's advantage at average conditions shrank from about 2.6× to about 1.25× under flex spill, with a wide interval (0.66–2.40). For Chinook Salmon, juvenile survival at average conditions was flat across eras and barged fish returned at higher rates in every era, including flex spill (1.38–1.68×). The annual observed ratios are noisier, because they mix in flow, temperature and timing: steelhead's fell from the early era to 2007–2019 as in CSS, but its three flex-spill years include the low-flow 2021 (6.25×), and the Chinook Salmon early-era average is pulled below 1 by several high-flow years.

CSS also found no detrimental effect of total dissolved gas on juvenile mortality rates across the wide range of gas levels in its data (Fish Passage Center, 2026). Water plunging over spillways traps extra air, which can supersaturate the river below a dam and give fish gas bubble trauma; spill is capped by the gas it adds (120% of saturation in dam tailraces before 2020, 125% under flex spill).

{{FIG:8}}

### Flow and migration timing

More flow means faster travel, fewer days in reservoirs, and earlier ocean arrival. Scheuerell et al. (2009), tracking more than 40,000 tagged fish, found that early-to-mid-May estuary arrivals survived 4–50× better than mid-June arrivals. The 1997 record-flow year more than doubled Chinook Salmon survival despite the worst cool-water ocean habitat in the 42-year record, consistent with fast, cool water carrying fish through. Flow pulses from upstream storage in late April and May are the lever, and they matter most in below-average years.

{{FIG:9}}

### Barging through the season

Within a season the benefit of barging changes sharply for Chinook Salmon (Table 14; data-limited to smolt years 2019–2023, all high-spill years). Barged fish passing Lower Granite in mid-April returned at about half the rate of in-river fish ({{tw_ch_apr15}}×) and at {{tw_ch_apr29}}× by the end of April, though both ranges include 1. Break-even came in the first week of May ({{tw_ch_may06}}×). From mid-May barging was clearly better: {{tw_ch_may20}}× on May 20 and {{tw_ch_jun10}}× by June 10. The rise through the season was statistically clear (route × date, p = 0.01). For steelhead, barged fish returned at {{tw_st_lo}}–{{tw_st_hi}}× the in-river rate across the whole season, clearly better from late April on, with no clear trend by date. Spill on the day of passage at Lower Granite had no measurable effect on in-river fish within a year, but that is spill at one dam on one day, not the spill each fish met downstream, so it does not test the season-long spill effect above.

**Table 14.** Barged ÷ in-river adult return by week of passage at Lower Granite, wild fish, smolt years 2019–2023, at median spill and flow, with 95% ranges from 300 refits. Data-limited; to be updated as smolt years 2024–2026 return as adults (2027–2029).

{{TABLE:T14}}

{{FIG:10}}

### Adult passage

Heat slows adults on their way upstream. In DART tag data for 98,808 PIT-tagged adults of all species detected at both Bonneville and McNary (2016–2026), the median trip between the two dams took 5.0 days when the river was 63–66 °F (17.2–18.9 °C), but 23.7 days when it was above 72 °F (22.2 °C). Those hot-water fish all passed in July–October, mostly summer steelhead and fall Chinook Salmon. Heat also lowers survival directly: CSS estimates that summer Chinook Salmon survival from Bonneville to Lower Granite ranged from 52% in the hot summer of 2015 to 87% in 2023, with nearly all of the loss between Bonneville and McNary (Fish Passage Center, 2026). Cold-water releases and ladder cooling in hot summers can protect adults that have already survived the ocean.

### Hatcheries

Hatchery and wild survival move together: r {{hat_r_ch}} for Snake spring–summer Chinook Salmon and {{hat_r_st}} for Snake steelhead (DART, Bonneville to Bonneville, 2002–2023), with similar medians (about {{hat_med_ch}}% and {{hat_med_st}}% for hatchery fish). Hatcheries add fish but share the same ocean and river. A Columbia Basin hatchery study (Bosch et al., 2023) found larger smolts and earlier emigrants returned at higher rates, with survival falling through the season, so size and release timing are where hatchery management can add survival. That study covers one Yakima River spring Chinook Salmon hatchery, not Snake River fish, so the direction is likely general but the size of the effect may differ.

## Model B: managed forecast

Table 8 gives the fitted stage models.

**Table 8.** Model B stage models fit to CSS 2026 life-stage survival (Fish Passage Center, 2026, Tables B.132 and B.133).

{{TABLE:T8}}

The steelhead in-river model is strong (out-of-sample skill {{st_sr_loo}}), with flow, temperature and powerhouse passages all in the expected direction; its powerhouse-passage term rests mostly on 2001 (see Results), so Model B's steelhead spill effects are consistent with CSS rather than independently confirmed by the annual record. The Chinook Salmon in-river model is weak: CSS 2026 revised the early in-river survival estimates upward and flattened the series, and neither temperature nor powerhouse passages predicts the year-to-year swings out of sample (skill {{ch_sr_loo}}, worse than using the average). That is consistent with CSS's finding that Chinook Salmon juvenile survival at average conditions has barely changed across operating eras. Model B's Chinook Salmon results therefore rest mainly on the barging after-effect, which falls as flow rises, rather than on in-river survival. With operations set to what actually happened, the assembled model reproduces CSS survival with R² {{ch_b_r2}} for Chinook Salmon and {{st_b_r2}} for steelhead. Table 9 gives the management multipliers over 1994–2026, and Figure 11 lays both forecasts over the record.

**Table 9.** Model B management multipliers relative to average operations, 1994–2026.

{{TABLE:T9}}

Barge mode gave the higher system survival for steelhead in every year from 1994 to 2026, and for Chinook Salmon in {{ch_years_n_barge}} of {{ch_years_n}} years. The Chinook Salmon exceptions, where in-river mode came out ahead, were the six cool, big-water springs {{ch_river_years}} (flow {{ch_river_flow_min}} kcfs or more, temperature {{ch_river_temp_max}}°C or less), and the margin was small (at most {{ch_river_gain_max}}). Run at 60% spill at every dam, with few fish barged, Model B gives the warm 2024–2026 springs {{ch_flex_lo}}–{{ch_flex_hi}}× average operations for Chinook Salmon and {{st_flex_lo}}–{{st_flex_hi}}× for steelhead, below the barge mode's +{{ch_b2426_lo_n}}–{{ch_b2426_hi}} and +{{st_b2426_lo_n}}–{{st_b2426_hi}}: in warm springs, high spill helps the fish left in the river but does not make up for barging fewer of them.

{{FIG:11}}

## Validation against historical outcomes

Held out, Model A missed measured survival by a typical factor of {{ch_ho_factor}} for Chinook Salmon and {{st_ho_factor}} for steelhead, with little bias ({{ch_ho_bias}} and {{st_ho_bias}}), and {{ch_ho_2sd}} and {{st_ho_2sd}} of years fell within its ±2 SD range (Table 10). Two years fell outside the ±2 SD range when held out: Chinook Salmon in {{ch_out2sd}} and steelhead in {{st_out2sd}} (Supplement S2). With the CSS 2026 record, the 2019 and 2020 misses of version 1 are no longer outside the range. For Model B, steelhead in-river survival was predicted well (correlation {{st_tir_srlog}} on the log scale), and the year-to-year swings in the barging after-effect (D), which cannot be predicted, carried most of the error in system survival and the transport ratio (Supplement S2).

**Table 10.** Model A forecast versus measured survival, 1994–2023. Each year uses the highest tier whose inputs exist for that year (Tier 1 before the June survey and copepod records begin). Bias is the geometric-mean ratio of measured to forecast survival, minus one.

{{TABLE:T10}}

The measured transport ratio (TIR) is the direct year-by-year record of how barged and in-river fish fared (Table 11).

**Table 11.** Managed versus unmanaged: measured transport ratio by spring type, CSS 2026 (Chinook Salmon 1994–2023, steelhead 1997–2022). TIR above 1 means barged fish returned at a higher rate than in-river fish that year.

{{TABLE:T11}}

In hot, low-water springs the measured gain from barging ({{ch_obs_lowhot}}× Chinook Salmon, {{st_obs_lowhot}}× steelhead) is larger than Model B estimates: in 2001 the measured TIR was {{ch_tir2001}} (Chinook Salmon) and {{st_tir2001}} (steelhead), against held-out estimates of {{ch_tir2001_held}} and {{st_tir2001_held}}. In the years Model B favors keeping Chinook Salmon in the river, barged fish did better in only a third of years (geometric-mean TIR 0.86), so the in-river call there is supported by the record, though the margin is small. Held out, Model B picked the route that actually did better in {{ch_mode_agree}} of {{ch_mode_n}} Chinook Salmon years and {{st_mode_agree}} of {{st_mode_n}} steelhead years. That is the same score as always barging ({{ch_barge_better}} and {{st_barge_better}} years in which barged fish did better), so year-by-year mode calls add little beyond the overall pattern that barging usually wins; the value of Model B lies more in the size of the gain, which is largest in hot, low-water springs, than in calling individual close years. TIR and D both come from CSS, so this check is not fully independent of the fit; the held-out refits limit that overlap.

## Current outlook for Snake River wild fish

**Table 12.** Forecasts for smolt years 2024–2026. A = Model A (natural conditions, ±1 SD); B = Model B (best management).

{{TABLE:T12}}

All three coming smolt years had warm springs ({{temp2024}}–{{temp2026}}°C) and below-average flow ({{flow2026}}–{{flow2024}} kcfs), so both species favor barging.

Model A uses Tier 4 for 2024–2025, and {{ch_tier2026}} (Chinook Salmon) or {{st_tier2026}} (steelhead) for 2026 until the 2026 copepod series posts. Under poor operations the same years would fall to {{ch_poor2426_lo}}–{{ch_poor2426_hi}}% for Chinook Salmon and {{st_poor2426_lo}}–{{st_poor2426_hi}}% for steelhead.

The Model B column assumes about 95% of fish could actually be collected and barged. Its gains (+{{ch_gain2426_lo_n}}–{{ch_gain2426_hi}} for Chinook Salmon, +{{st_gain2426_lo_n}}–{{st_gain2426_hi}} for steelhead) carry the year-to-year uncertainty in post-release survival of barged fish. Read Model B as the direction and rough size of what better operations would add, not a guaranteed result.

Medians for comparison: Chinook Salmon {{ch_med}}%, steelhead {{st_med}}%. The 2025 smolts had favorable ocean food that offset a warm spring river ({{temp2025}}°C). The 2026 smolts face a below-average June catch and a warm ({{temp2026}}°C), low-flow ({{flow2026}} kcfs) spring.

## Wild fall Chinook Salmon

The wild fall Chinook Salmon record is short (Table 15). SAR ranged from {{fc_sar_lo}}% ({{fc_sar_lo_y}}) to {{fc_sar_hi}}% ({{fc_sar_hi_y}}), with a CSS geometric mean of 0.67%. The tagged groups were small ({{fc_n_lo}}–{{fc_n_hi}} fish reaching Lower Granite), so each year's 90% range is wide. The transport ratio was 0.62 in 2006 and 3.29 in 2009, but both 90% ranges include 1, so the record cannot say whether barging helps or hurts wild fall Chinook Salmon. The best return (2008) came after a cool winter PDO and the lowest (2006) after a warm one, the same direction as for spring–summer fish, but four years cannot test this. All four years had about the same summer powerhouse passages ({{fc_ph_lo}}–{{fc_ph_hi}}); since 2021 summer passages have been {{fc_ph_rec_lo}}–{{fc_ph_rec_hi}}, outside the years with survival estimates, so the record says little about current operations. This separate model will be updated in the remaining years of the study's future work (2027–2029) as CSS publishes more wild fall Chinook Salmon estimates.

**Table 15.** Wild Snake River subyearling fall Chinook Salmon: CSS 2026 survival record (Fish Passage Center, 2026, Tables B.54, A.8 and A.70) and summer river conditions at Lower Granite, May 20–July 15. 2007: too few tagged fish; 2010: not reported because of high holdover; 2008: no barged adults returned, so no TIR; 2011: SAR uses all tagged fish released, and all were routed in-river, so no TIR.

{{TABLE:T15}}

# Discussion

Combining our 30-year analysis with the Comparative Survival Study's powerhouse-passage results gives a consistent picture that differs by species. For steelhead, reducing the number of powerhouses juveniles pass through, through spill and surface weirs, clearly improves in-river survival. As that happened, barging's advantage shrank from about 2.6× to about 1.25× in recent high-spill years (95% CI 0.66–2.40). For spring–summer Chinook Salmon, barged fish returned at higher rates than in-river fish on average in every operating era, including today's high-spill operations (about 1.4–1.7×), while the survival gain from reduced powerhouse passage is real but small. Barging's advantage is concentrated in low-flow, warm springs and in fish passing after mid-May, and largely disappears in cool, high-flow springs and for early migrants. Spill and barging trade off against each other, because spill carries fish away from the collection systems. The best operation depends on species, timing and that spring's conditions, not on one lever alone.

The ocean was the larger driver of survival. Of the swing the final models explain (about half for Chinook Salmon, nearly two-thirds for steelhead), ocean conditions account for all of it for Chinook Salmon and about {{st_lmg_ocean_share}} for steelhead, with spring river temperature carrying the rest. Roughly 35–50% of the year-to-year swing (about half for Chinook Salmon, about a third for steelhead) is not explained by any measured factor. Flow on its own predicts little, but very low flow combined with heat is among the most damaging conditions the fish face, and barging changes the outcome in those years.

Management matters most when nature is worst. The biggest gains come in hot, low-water springs ({{hotlow_years}}: Chinook Salmon +{{ch_hotlow_lo_n}}–{{ch_hotlow_hi}}, steelhead +{{st_hotlow_lo_n}}–{{st_hotlow_hi}} over average operations), and 2026 is one of them. In 1994 and 2015 a warm ocean compounded the river losses; in 2001 a cold ocean and near-total barging carried the year.

Management moves survival within a year. Compared with average operations, the best operating choice that year raises survival by up to {{ch_best_hi}} for Chinook Salmon (median {{ch_best_med}}) and {{st_best_lo_n}}–{{st_best_hi}} for steelhead (median {{st_best_med}}). Compared with poor operations (little barging and low spill), the gap is much larger: in a typical year the best choice returns about {{ch_bp_med}} times as many Chinook Salmon and {{st_bp_med}} times as many steelhead, and in the hot, low-water spring of 2015 about {{ch_bp_max}} and {{st_bp_max}} times as many. The steelhead numbers are large because poor operations leave steelhead in a river with many powerhouse passages, where in-river survival is lowest.

On which operating mode wins: for steelhead, barging comes out ahead in every year from 1994 to 2026, because barged steelhead show no added mortality after release on average (CSS D geometric mean {{st_d_gm}}). That margin is smallest in cool, big-water springs and under today's high spill, where the CSS estimate of barging's advantage (1.25×) is no longer clearly above 1. For Chinook Salmon, barging wins in most springs; in cool, big-water springs (flow above about {{ch_river_flow_min}} kcfs with water below about 12°C) the river is favored by a small margin, and measured returns of barged and in-river fish there were about equal or favored the river (TIR {{ch_obs_cool}} over {{ch_obs_cool_n}} years). Within any spring, Chinook Salmon passing before early May do at least as well in the river, and those passing after mid-May do clearly better barged.

The weakest part of Model B is how barged fish fare after release (D). Its average is well measured, but it swings widely from year to year (Chinook Salmon {{ch_d_min}}–{{ch_d_max}}, steelhead {{st_d_min}}–{{st_d_max}}) and can't be predicted beyond the Chinook Salmon flow effect. Barged and in-river fish enter the same ocean, so ocean conditions affect both and are already carried in the ocean stage of the model. Any one year's barging gain therefore stays uncertain.

Against history, run back over every past year with each year held out (Tables 10 and 11), Model A missed measured survival by a typical factor of {{ch_ho_factor}} for Chinook Salmon and {{st_ho_factor}} for steelhead, with little bias. In hot, low-water springs barged fish actually returned at {{ch_obs_lowhot}} times the rate of in-river fish for Chinook Salmon and {{st_obs_lowhot}} times for steelhead, more than Model B estimates, so its management gains in bad years are conservative.

## Management recommendations by environmental circumstance

Choose the operating mode between late April and mid-May, before most smolts reach Lower Granite. Use the projected spring flow (from NOAA's April–September water-supply forecast for Lower Granite) and the spring temperature to date plus the average rise to the full April 15–June 15 window (by May 15, plus {{toff}}°C, ±{{toff_sd}}°C), and run Model B with powerhouse passages at all eight dams. Tested with the forecasts NOAA actually issued (archived for 2005–2026), this early read picked the same Chinook Salmon mode as the full-season data in {{dt_0415}} years by April 15, {{dt_0501}} by May 1 and {{dt_0515}} by May 15; the misses ({{dt_miss}}) were springs where Model B's two modes differed by less than 2%. With the observed season flow in place of the forecast and the May 15 temperature projection, it agreed in {{dt_obs}} years (1994–2026). The projected spring flow is within about ±{{fsd_0415}} kcfs (one standard deviation) by April 15, ±{{fsd_0501}} kcfs by May 1 and ±{{fsd_0515}} kcfs by May 15. Steelhead favor barging in every year, so their choice does not depend on the projection. Barging and spill are alternatives: barge in hot, low-water springs and late in the season; keep fish in a fast, spilled river in cool, big-water springs and early in the season (Table 13; Figure 10).

**Table 13.** Recommended operating mode by spring conditions at Lower Granite Dam, with Model B gains over average operations and the measured record.

{{TABLE:T13}}

### Conditions for maximum impact

-   **Barging:** most valuable below ~75 kcfs or above ~12°C ({{ch_tir_low}}× Chinook Salmon, {{st_tir_low}}× steelhead in low-flow springs; up to {{ch_tir2001}}× and {{st_tir2001}}× in 2001), and for Chinook Salmon passing Lower Granite after about mid-May. For Chinook Salmon passing before early May, and in cool, big-water springs, the river is at least as good.

-   **Spill and surface passage:** whenever fish are left in the river, keep powerhouse passages low with spill to the dissolved-gas limit and surface weirs in service; reservoirs at minimum operating pool shorten travel time. This matters most for steelhead, whose in-river survival rose across operating eras as powerhouse passages fell (CSS).

-   **Flow pulses:** shape upstream storage into late-April and May pulses in below-average water years, so smolts reach the estuary in early to mid-May (4–50× better than mid-June).

-   **Adults:** cold-water releases and ladder cooling when the river approaches 70°F (21.1°C); adults slow from 5 to 24 days between Bonneville and McNary above 72°F (22.2°C).

-   **Hatcheries:** release larger smolts timed to reach the estuary in early to mid-May; avoid late releases into warm, low-flow rivers. Plan hatchery numbers expecting the same ocean-driven swings as wild fish.

-   **Pair with the forecast:** when the Tier 1–2 forecast is below median and the spring is low and hot (the 2015 pattern), every river lever matters more, because ocean losses compound river losses.

### Applying the forecasts each year

1.  April: post the winter PDO. Run Tier 1 for that spring's smolts.

2.  Late April to mid-May: choose the operating mode. Project the April 15–June 15 Lower Granite flow from NOAA's April–September water-supply forecast and the spring temperature from the average to date plus the average rise, then run Model B (see above).

3.  Mid-June: add the full-window Lower Granite spring temperature. Run Tier 2 for steelhead (Chinook Salmon stays on Tier 1 until July). Recheck the operating mode for late migrants.

4.  July: add NOAA's June juvenile survey. Run Tier 3 for Chinook Salmon.

5.  Winter: add the May–September copepod anomaly. Run Tier 4 (final) for both species.

6.  Report both numbers: Model A (natural) and Model B (best management), with the gap.

7.  Each year, once a smolt year has fully returned and CSS has published it, add it to the record and refit the coefficients.

### Caveats

-   **Thresholds are approximate.** The 75 kcfs and 12°C break points and the big-water boundary come from 30 years of CSS estimates grouped by flow and temperature and fit in Model B. They mark where the benefit changes, not tested operating rules.

-   **The Chinook Salmon in-river model is weak.** CSS 2026 flattened the early in-river survival series, and annual temperature and powerhouse passages do not predict it out of sample. The Chinook Salmon spill effect is taken from CSS's cohort-level analysis, where it is real but small.

-   **The steelhead spill effect in this study's annual data rests on one year.** Without 2001 the powerhouse-passage coefficient is not significant; the effect is established by the CSS cohort-level analysis, not by the annual record alone.

-   **The within-season result rests on five years.** The timing curve uses smolt years 2019–2023, all high-spill years, and compares barged fish with collected-and-returned fish rather than the CSS never-collected group. It will be updated as the 2024–2026 smolts return (2027–2029).

-   **The barging after-effect is uncertain year to year.** Model B's barging gains rest on CSS's post-release survival of barged fish (D). Individual years ranged from {{ch_d_min}} to {{ch_d_max}} (Chinook Salmon) and {{st_d_min}} to {{st_d_max}} (steelhead) and can't be predicted, so a barging year can come out better or worse than modeled. Steelhead's "barge in every year" result depends on the average D being above 1.

-   **Operations are simplified in the paper.** Model B compares fixed modes (95% barged at low spill, or 10% barged with 40% spill). Real collection depends on flow, spill and fish guidance; the forecast application caps barging at what can be collected at each spill level. Flow-pulse and hatchery gains are not in the model.

-   **Hatchery release advice rests on one population.** Bosch et al. (2023) studied a single Yakima River spring Chinook Salmon hatchery.

-   **The forecast is directional.** Combine these recommendations with the above/near/below-normal read from the current outlook (Table 12), not an exact count.

## Limits of the models

For Model B, the barging after-effect (D) is the weakest piece, with little predictive skill, so barging gains in a given year carry some uncertainty. Spill and barging interact physically: more spill means fewer fish reach the collection systems, which is why the modes are treated as alternatives. Model B does not capture flow-pulse or hatchery gains, so total achievable gains could be larger. Checked against CSS's measured transport ratios (Table 11), Model B gets the direction right in hot, low-water springs but understates the size of the barging gain there.

For Model A, about 26 years of data support two inputs per model; more inputs overfit. Extremes (1998 for Chinook Salmon, 2015 for steelhead) fall outside the ±2 SD band when held out. Read the forecast as above, near or below normal, with the range, not as an exact count. Large offshore marine heatwaves are not among Model A's inputs; whether an offshore heatwave term improves the steelhead forecast is being evaluated for a later version. For Columbia stocks outside the Snake, the same structure works using cool-water habitat and river temperature, but skill is lower.

Wild fall Chinook Salmon have only four years of CSS survival estimates, too few for a forecast; that model is descriptive and will be updated in 2027–2029.

## Conclusion

Two forecasts come out of this work. Model A says what survival will look like given natural conditions. Model B says how much better it can be under those same conditions with barging and spill set correctly.

Nature sets the range of survival; operations move survival within that range, most in hot, low-water springs when nature is worst. The best operation depends on species, timing within the season and that spring's conditions: barging for steelhead and for late-migrating Chinook Salmon, low powerhouse passage for fish left in the river, and the river for early Chinook Salmon migrants and in cool, big-water springs. Reported side by side each year, with the gap between them, the two forecasts give managers the direction and rough size of what better operations would add before the smolts migrate, one to three years before the adults return.

# Acknowledgments

This study relies entirely on public data. I thank the Fish Passage Center and the Comparative Survival Study oversight committee, Columbia Basin Research at the University of Washington (DART), the Pacific States Marine Fisheries Commission (PTAGIS), NOAA's Northwest Fisheries Science Center and California Current Integrated Ecosystem Assessment, NOAA NCEI, the NOAA Physical Sciences Laboratory and Pacific Fisheries Environmental Laboratory, and the NOAA Northwest River Forecast Center for collecting and publishing the records used here. AI assistance is described in Methods.

# Conflicts of Interest

The author operates Fish4Cast (Caddis Holding Company, LLC), which publishes fishing forecasts. The forecast application described here is free and public, and Fish4Cast has no financial interest in any dam operation or management outcome discussed.

# Data Availability

All inputs are public (see References). The survival record, model inputs and outputs, analysis and validation scripts, and the forecast application code are archived on Zenodo (https://doi.org/10.5281/zenodo.25533998) and maintained at https://github.com/Fish4Cast/salmon-survival-study. Raw PTAGIS exports are not redistributed; the queries are described in the archive. The live forecast application is at https://salmon.rifflecompass.com/app/. Supplementary tables S1 and S2 accompany this preprint.

# Ethics Statement

This study used only publicly available data. No fish were captured, handled or tagged for this work, so no animal care approval or permits were required.

# Funding

None declared. The work was carried out by the author's company, Fish4Cast, without outside funding.

# References

Amaya, D. J., Miller, A. J., Xie, S.-P., & Kosaka, Y. (2020). Physical drivers of the summer 2019 North Pacific marine heatwave. *Nature Communications, 11*, Article 1903. https://doi.org/10.1038/s41467-020-15820-w

Bond, N. A., Cronin, M. F., Freeland, H., & Mantua, N. (2015). Causes and impacts of the 2014 warm anomaly in the NE Pacific. *Geophysical Research Letters, 42*. https://doi.org/10.1002/2015GL063306

Bonneville Power Administration. (2010). *Managing the Columbia River system for fish*. https://webarchive.library.unt.edu/web/20120927222754/http:/www.bpa.gov/corporate/pubs/Managing_the_Columbia_River_system_for_fish_-_Sept_2010.pdf

Bosch, W. J., Pandit, S. N., Sandford, B. P., Temple, G. M., Johnston, M. V., & Larsen, D. A. (2023). Effects of volitional emigration timing and smolt size on survival and age-at-return in a Pacific salmon hatchery population. *Environmental Biology of Fishes, 106*(5), 1037–1059. https://doi.org/10.1007/s10641-023-01395-0

Burke, B. J., Peterson, W. T., Beckman, B. R., Morgan, C., Daly, E. A., & Litz, M. (2013). Multivariate models of adult Pacific salmon returns. *PLoS ONE, 8*(1), Article e54134. https://doi.org/10.1371/journal.pone.0054134

Columbia Basin Research. (2026a). *DART PIT tag smolt-to-adult return by ESU/DPS* [Data set]. University of Washington. https://www.cbr.washington.edu/dart/query/pit_sar_esu

Columbia Basin Research. (2026b). *DART river environment: Daily outflow, spill and temperature by project, 1985–2026* [Data set]. University of Washington. https://www.cbr.washington.edu/dart/query/river_daily

Columbia Basin Research. (2026c). *DART PIT tag observation detail* [Data set]. University of Washington. https://www.cbr.washington.edu/dart/query/pit_obs_detail

Columbia Basin Research. (2026d). *DART transportation daily totals (Fish Passage Center data)* [Data set]. University of Washington. https://www.cbr.washington.edu/dart/cs/php/rpt/transport_daily.php

Di Lorenzo, E. (n.d.). *North Pacific Gyre Oscillation index* [Data set]. http://www.o3d.org/npgo/data/NPGO.txt

Fish Passage Center. (2021). *Comparative Survival Study of PIT-tagged spring/summer/fall Chinook, summer steelhead, and sockeye: Draft 2021 annual report*. https://www.fpc.org/documents/CSS/DRAFT2021CSSAnnualReport.pdf

Fish Passage Center. (2026). *Comparative Survival Study of PIT-tagged spring/summer/fall Chinook, summer steelhead, and sockeye: 2026 draft annual report*. https://www.fpc.org/documents/CSS/2026%20Draft%20CSS%20Annual%20Report.pdf

McCann, J., Chockley, B., Cooper, E., Scheer, G., Tessier, R., Haeseker, S., Lessard, B., Copeland, T., Ebel, J., Storch, A., & Rawding, D. (2023). *Comparative Survival Study of PIT-tagged spring/summer/fall Chinook, summer steelhead, and sockeye: 2023 annual report*. Fish Passage Center. https://www.fpc.org/documents/CSS/CSS%20Annual%20Report%202023.pdf

NOAA California Current Integrated Ecosystem Assessment. (n.d.). *CCIEA indicators on ERDDAP: Newport copepod biomass anomalies, June juvenile salmon survey, habitat compression index, CUTI/BEUTI, spring transition, upwelling season and marine heatwaves* [Data set]. https://oceanview.pfeg.noaa.gov/erddap/

NOAA National Centers for Environmental Information. (n.d.). *Pacific Decadal Oscillation (ERSST v5)* [Data set]. https://www.ncei.noaa.gov/pub/data/cmb/ersst/v5/index/ersst.v5.pdo.dat

NOAA Northwest Fisheries Science Center. (n.d.). *Ocean ecosystem indicators of Pacific salmon marine survival in the northern California Current*. https://www.fisheries.noaa.gov/west-coast/science-data/ocean-ecosystem-indicators-pacific-salmon-marine-survival-northern

NOAA Northwest River Forecast Center. (n.d.). *ESP water-supply forecasts, Lower Granite Dam (LGDW1), April–September volume, archived 2005–2026* [Data set]. https://www.nwrfc.noaa.gov/water_supply/

NOAA Pacific Fisheries Environmental Laboratory. (n.d.). *Bakun upwelling index, 45°N, monthly (erdUI45mo)* [Data set]. https://oceanview.pfeg.noaa.gov/erddap/griddap/erdUI45mo.html

NOAA Physical Sciences Laboratory. (n.d.). *Oceanic Niño Index* [Data set]. https://psl.noaa.gov/data/correlation/oni.data

Pacific States Marine Fisheries Commission. (2026). *PTAGIS: Columbia Basin PIT Tag Information System* [Data set]. https://www.ptagis.org

Petrosky, C. E., & Schaller, H. A. (2010). Influence of river conditions during seaward migration and ocean conditions on survival rates of Snake River Chinook salmon and steelhead. *Ecology of Freshwater Fish, 19*(4), 520–536. https://doi.org/10.1111/j.1600-0633.2010.00425.x

Scheuerell, M. D., & Williams, J. G. (2005). Forecasting climate-induced changes in the survival of Snake River spring/summer Chinook salmon (*Oncorhynchus tshawytscha*). *Fisheries Oceanography, 14*(6), 448–457.

Scheuerell, M. D., Zabel, R. W., & Sandford, B. P. (2009). Relating juvenile migration timing and survival to adulthood in two species of threatened Pacific salmon (*Oncorhynchus* spp.). *Journal of Applied Ecology, 46*(5), 983–990. https://doi.org/10.1111/j.1365-2664.2009.01693.x

Stein, A. (2026). *Forecasting survival of wild Snake River Chinook salmon and steelhead and the gains available from barging and spill: Paper, data, code and forecast app* (Version 2.0.1) [Computer software and data set]. Zenodo. https://doi.org/10.5281/zenodo.25533998

# Supplementary Material

These tables accompany the preprint. For journal submission they would be provided as separate supplementary files. The same tables are available as CSV files in the Zenodo archive and at https://salmon.rifflecompass.com/.

## Supplement S1. Data tables

Every value used to fit and run the models, by smolt year, so that reviewers can reproduce the results. Blank means not measured or not yet available.

**Table S1.1.** Survival and environmental inputs by smolt year.

{{TABLE:S11}}

*SAR is CSS 2026 (Chinook Salmon Table B.1 without jacks; steelhead Table B.37), Lower Granite to Lower Granite. J is log₁₀(yearling Chinook per km + 1) from NOAA's June survey. Copepods are biomass anomalies off Newport. Cool-water habitat is the CCIEA habitat compression index (higher = more cool habitat). Marine heatwave area counts all CCIEA events active May–September. PITPH = powerhouse passages, Lower Granite to Bonneville, April 15–May 31 (CSS 2023 equations). Lower Granite temperature for 2021 is missing in DART.*

**Table S1.2.** CSS life-stage survival used by Model B (Fish Passage Center, 2026, Tables B.132, B.133, A.46 and A.57).

{{TABLE:S12}}

*SR = in-river survival, Lower Granite to Bonneville; pT = share barged; D = barging after-effect; S = system survival; Soa = CSS S.oa (LGR); TIR = CSS transport ratio (barged ÷ in-river SAR). Chinook Salmon 2024 is incomplete and not shown; steelhead 2023 TIR is incomplete and not shown. Geometric means: D {{ch_d_gm}} Chinook Salmon, {{st_d_gm}} steelhead; TIR {{ch_tir_gm}} and {{st_tir_gm}}.*

**Table S1.3.** Model A coefficients, ln(SAR%).

{{TABLE:S13}}

*Ordinary least squares on ln(SAR%). PDOᵂ = winter PDO (Dec–Mar); T = Lower Granite temperature, Apr 15–Jun 15 (°C); J = June juvenile catch; C = southern copepod anomaly. exp(prediction) is the median forecast. With inputs re-chosen inside each leave-one-out fold from ten candidates, Tier 4 skill is {{ch_loo_sel}} (Chinook Salmon) and {{st_loo_sel}} (steelhead).*

**Table S1.4.** Model B stage models.

{{TABLE:S14}}

*Operating modes: average operations pT {{ch_avg_pt}} (Chinook Salmon) / {{st_avg_pt}} (steelhead) at average powerhouse passages ({{ch_avg_pitph}} / {{st_avg_pitph}}); barge mode pT 0.95, spill 15% at every dam; in-river mode pT 0.10, spill 40% at every dam; poor operations pT 0.05, spill 10%. With actual operations, the assembled model reproduces CSS SAR with R² {{ch_b_r2}} (Chinook Salmon) and {{st_b_r2}} (steelhead). Steelhead D has no predictor; its model is the log-scale mean (D = {{st_d_gm}}).*

**Table S1.5.** Model B management multipliers by year, relative to average operations.

{{TABLE:S15}}

*In-river at 60% spill = pT 0.10 with 60% spill at every dam (flex spill), inside the range of powerhouse passages in the fit data. 2021 has no Lower Granite temperature, so it is left out.*

## Supplement S2. Validation details

**Table S2.1.** Years outside the ±2 SD range when held out.

{{TABLE:S21}}

**Table S2.2.** Model B stage survival versus CSS measurements.

{{TABLE:S22}}

*Chinook Salmon 29 years (1994–2023 less 2021), steelhead 26 years. r is the correlation on the log scale. Steelhead in-river survival is predicted well; the year-to-year swings in D, which cannot be predicted, carry most of the error in system survival and the transport ratio.*

**Table S2.3.** Year by year: measured versus held-out estimates.

{{TABLE:S23}}
