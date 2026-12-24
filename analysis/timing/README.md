# Within-season timing curve (barged vs in-river, by date of passage at Lower Granite)

**Data-limited: smolt years 2019-2023 only.** It will be updated as smolt years 2024-2026 return as
adults (2027-2029).

- Fish: wild spring/summer Chinook and wild steelhead PIT-tagged in the 23 Snake River HUCs above
  Lower Granite (PTAGIS Tagging Detail and Interrogation Summary, queried Dec 24, 2026). Raw PTAGIS
  exports are not redistributed here; the queries are described in `ptagis_routes_v2.py`.
- Route per fish: simplified DART PIT Tag Transportation Filter. FPC daily transport records come via
  DART Transportation Daily Totals.
  - T = barged.
  - C1 = collected at a Snake River dam and returned to the river.
- Model (`mix_glm.py`): logistic regression of adult return (Chinook without jacks) on route x
  (date, spill, flow) with migration-year fixed effects.
- Uncertainty (`boot_weekly.py`): 300 refits resampling passage days within year.
- `season_ratio_weekly.csv` gives barged/in-river odds ratio by week, 95% range and P(barged better),
  at median spill and flow.
- Note: the comparison group is C1 (bypassed) fish, not the CSS C0 group, so levels differ somewhat
  from CSS TIR. The seasonal pattern is the point.
