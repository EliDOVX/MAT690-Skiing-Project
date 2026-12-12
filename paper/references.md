# References (team bibliography, running list)

Every outside source the model uses, for the paper's reference list. Add new sources here when they enter `docs/ASSUMPTIONS.md` or `data/`. Each entry says what was taken from it and where it is used. Started 2026-12-11 by Claude (Evan's constants-research session) at Evan's request. The same sources, formatted in APA 7th edition, are listed at the end of docs/ASSUMPTIONS.md (2026-12-12).

## Problem and provided data

1. COMAP. *HiMCM 2017 Problem B: Wasatch Peaks Ranch.* https://www.contest.comap.com/highschool/contests/himcm/2017problems.html (problem statement, `docs/PROBLEM.md`; provided files `SkiSlopeComparison.xlsx`, `WasatchPeaksTopoMap.pdf`).

## Standards and design guidance

2. International Ski and Snowboard Federation (FIS). *The International Ski and Snowboard Competition Rules (ICR), Book IV: Joint Regulations for Alpine Skiing.* Oberhofen, Switzerland, November 2026 edition. https://assets.fis-ski.com/f/252177/x/aaa441df78/icr-17-11-2026.pdf. Arts. 701.1, 801.1, 802.1.1, 901.1, 1001.1, 1101: Olympic vertical-drop ranges and slalom slope gradient (A55).
3. SE Group. *Giants Ridge Mountain Operations Assessment.* Prepared for Giants Ridge / Minnesota Iron Range Resources and Rehabilitation (IRRR), October 2024. https://mn.gov/irrrb/assets/2024%20Giants%20Ridge%20Mountain%20Operations%20Assessment%20FINAL_tcm1047-767841.pdf. p. 7: consistent grade per run, fall-line alignment, lift pods (A48, A62); p. 13: east/northeast aspect (A62); p. 16: gradient by ability, maximum 80 % (A41).
4. Arapahoe Basin Ski Area. *Arapahoe Basin Ski Area Master Development Plan* (SE Group). USDA Forest Service, White River National Forest, 2025. https://www.fs.usda.gov/media/255839. p. 14: rating by sustained gradient (A48); p. 17: extreme terrain above 70 % (A41); p. 18: north/northeast aspect for snow retention (A62); p. 15: circulation space at lift terminal sites (A53).
5. Brent Harley and Associates. *Big White Ski Resort Master Plan (Draft), Section 4: Ski Resort Master Plan.* Province of British Columbia, Mountain Resorts Branch. https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/natural-resource-use/all-seasons-resorts/big-white-project-review/big_white_ski_resort_master_plan_draft_section_4.pdf. p. 4-3: beginner terrain near staging areas; p. 4-9: north-facing slopes and snowpack (A62).
6. New York State Department of Environmental Conservation / Adirondack Park Agency. *Management Guidance: Cross Country Ski Trail Design, Construction and Maintenance on Forest Preserve Lands in the Adirondack Park* (draft), October 2018. https://apa.ny.gov/meeting/2018/12/StateLand/SkiTrailDraftGuidance.pdf. p. 7: Nordic minimum turning radius, used only as a comparison (A43).

## Science

7. Föhn, P. M. B., and Meister, R. (1983). Distribution of snow drifts on ridge slopes: measurements and theoretical approximations. *Annals of Glaciology* 4, 52–57. https://doi.org/10.3189/S0260305500005231. Wind erodes snow from windward ridge crests and deposits it on lee slopes (A62).

## Resort data

8. Wikipedia. "Comparison of North American ski resorts." Retrieved 2026-11-30. Run counts, skiable acres and other resort figures (`data/resorts_wikipedia_comparison.csv`; A47, A62, ranking).
9. Master development plans with per-trail terrain tables (`data/trail_widths_7_resorts.csv`; A29, A32, A44, A64, A65, A66):
   - Aspen Mountain 2018 Master Development Plan, Table IV-2. U.S. Forest Service. https://www.fs.usda.gov/media/233276
   - Aspen Mountain 2018 Master Development Plan, Tables II-3 and IV-4 (skier densities by ability, for the problem Part 4 capacity check, A63). https://www.fs.usda.gov/media/233284 and https://www.fs.usda.gov/media/233288
   - Loveland Ski Area 2013 Master Plan, Table 4-2 (also Table 4-1, lift specifications, p. IV-3, for A32). https://skiloveland.com/wp-content/uploads/2015/07/Loveland-Ski-Area-2013-Master-Plan.pdf
   - Wolf Creek Ski Area 2012 Master Development Plan, Appendices, Table D-2 (also Tables D-1 and E-1, lift specifications, pp. 23 and 49–50, for A32). https://www.fs.usda.gov/sites/nfs/files/legacy-media/riogrande/WCSA%20MDP%20Appendices.pdf
   - Eldora Mountain Resort 2011 Master Plan, Table 4-2. https://files.skimap.org/k32v057cdjnm54pq97a24gzr15a4.pdf
   - Mount Sunapee 2020–2025 Master Development Plan, Table 3. https://www.nhstateparks.org/getmedia/329167c7-9ae7-444e-80ae-922a997b2a74/Mount-Sunapee_2020-2025-Master-Development-Plan_FINALpg1-55_1.pdf
   - Arctic Valley 2023 Master Plan, Table 2. https://arcticvalley.org/wp/wp-content/uploads/2024/11/231009-Arctic-Valley-Master-Plan-Final.pdf
   - Ecosign. Tahoe Donner report, 2018, Table II.4. https://www.tahoedonner.com/wp-content/uploads/2018/05/Ecosign-Report-for-Tahoe-Donner-2018-04-24.pdf

## Terrain data

10. U.S. Geological Survey, 3D Elevation Program, 1/3 arc-second DEM, tiles `USGS_13_n41w112_20260519.tif` and `USGS_13_n42w112_20240130.tif`. https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/ (candidate for A37; see `data/README.md`).
11. Mapzen / AWS Open Data. Terrain Tiles (USGS 3DEP source, Terrarium format). https://registry.opendata.aws/terrain-tiles/ (earlier 30 m elevation export, `data/wasatch_elevation_30m.csv`).

**To confirm before the paper:** page numbers and wording for references 3 and 4 were read through a summarizing web tool; check them against the PDFs.

## Lift design

12. USDA Forest Service, Uinta-Wasatch-Cache National Forest (with Cirrus Ecological Solutions). *Environmental Assessment: Alta Master Development Plan Improvement Projects.* April 2018. https://files.skimap.org/ak1tmtvddn0la5juasuq2cm9vlyi.pdf. p. 23 (Section 2.4.4.1): terminal disturbance footprint of a small fixed-grip lift, about 110 × 75 ft (A53).

## Statistics

13. Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. *Biometrics* 10(4), 417–451. https://doi.org/10.2307/3001616. p. 420: expected count of at least 5 in at least 80 % of bins; used for the number of length bins $B$ and the revert rule (A46).
14. Dormann, C. F., et al. (2013). Collinearity: a review of methods to deal with it and a simulation study evaluating their performance. *Ecography* 36(1), 27–46. https://doi.org/10.1111/j.1600-0587.2012.07348.x. Pairwise $|r| \ge 0.7$ as the point where collinearity starts to distort estimates; used for the redundancy threshold (A50).

## Methods

15. Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. *Science, 220*(4598), 671–680. https://doi.org/10.1126/science.220.4598.671. The original description of simulated annealing; cited in the paper draft, Section 5.6 (docs/plan/2_optimization.md, Section 6).

16. Jaccard, P. (1912). The distribution of the flora in the alpine zone. *New Phytologist, 11*(2), 37–50. https://doi.org/10.1111/j.1469-8137.1912.tb05611.x. The Jaccard similarity index; used for map similarity in the medoid step (paper Section 5.8).

17. Kaufman, L., & Rousseeuw, P. J. (1990). *Finding groups in data: An introduction to cluster analysis*. Wiley. https://doi.org/10.1002/9780470316801. Defines the medoid; used in paper Section 5.8.
