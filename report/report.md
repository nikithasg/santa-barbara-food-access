TITLE: Robust to What? Food-Access Definitions, Compromise Priority Lists, and Rural Exclusion in Santa Barbara County, California
AUTHOR: [Author name]
AFFILIATION: [Department, institution]
DATE: November 2026

ABSTRACT: Federal food-access estimates are now published under both straight-line and driving distance, so any agency that ranks places must choose a definition. This report compares six published definitions for the 108 census tracts of Santa Barbara County, California, after correcting an error in the source file: the low-income population field holds residents at or above, not below, 200 percent of the poverty threshold. With corrected counts, a list of twenty-seven priority tracts built under one definition misses up to 47.9 percent of the low-income, low-access population attainable under another, and only eight tracts appear on all six lists. A compromise list that minimizes the largest shortfall limits it to 11.3 percent, against 27.6 percent for the best single-definition list. That advantage survives sampling uncertainty in the income estimates, but the list itself does not: only nine tracts are selected in at least 95 percent of simulations. Every compromise list of twenty-seven tracts is entirely urban, because the federal rural thresholds assign the county's remote communities almost no measurable burden. A list that is robust across definitions therefore reproduces what the definitions jointly omit. Shortlists should travel with their definition, their contested members, and the places that no definition can see.

KEYWORDS: food access; geographic prioritization; minimax regret; rural exclusion; sensitivity analysis; data quality

# 1 Introduction

In July 2026 the U.S. Department of Agriculture Economic Research Service (USDA ERS) began publishing its tract-level food-access estimates for retailers authorized under the Supplemental Nutrition Assistance Program (SNAP) under both straight-line and driving distance (USDA ERS 2026a). In Santa Barbara County, at the standard thresholds of one mile in urban areas and ten miles in rural areas, the driving version counts 2.6 times as many residents far from a SNAP retailer as the straight-line version. An agency, food bank, or researcher that ranks places with these data must now choose a definition, and the choice is rarely neutral. This report asks how much that choice changes which places rise to the top of a priority list, and whether a single list can be defended across definitions.

The report makes three contributions. First, it states disagreement among definitions in the unit that a screening exercise cares about: the share of one definition's attainable burden that a list built under another definition fails to include. Second, it constructs a compromise list that minimizes the largest such shortfall, applying the minimax relative-regret criterion (Kouvelis and Yu 1997) to a fixed-size selection problem (Averbakh 2001; Conde 2004; Kasperski, Kurpisz, and Zieliński 2013). The method is established; the contribution is its geographic reading. Third, it shows that a compromise across definitions inherits what those definitions share. All six apply ten- or twenty-mile rural thresholds and count residents, so all six agree that remote places do not rank.

In preparing the analysis I found that the low-income population field in the 2025 release holds the complement of its documented definition. Section 4.2 reports the evidence, which holds in every comparable tract in the United States, and the correction applied here. All results in the main text use corrected counts; results under the field as published are reported in Appendix A for comparison.

# 2 Background

Research on food-access measurement reports both agreement and sensitivity. Sparks, Bania, and Leete (2011) found similar relative patterns across distance and aggregation approaches in Portland, Oregon, and Burgoine, Alvanides, and Lake (2013) found food-environment metrics largely comparable, with exceptions. In Tucson, Bao and Tong (2017) showed that spatial scale and aggregation can change assessments. Nori-Sarma et al. (2023) found notable differences among three distance methods for grocery access in Atlanta, implying potential misclassification. Liese et al. (2014) applied two policy-relevant classifications to a common field-verified retailer inventory in South Carolina; 71 percent of tracts were designated consistently, leaving roughly three in ten classified differently. A review of the food-desert literature by Walker, Keane, and Burke (2010) had already noted how many distinct access measures were in use. Overall agreement and consequences at a decision threshold are therefore different questions, and most of this literature answers the first.

Residential distance also omits dimensions examined through comparisons of automobile and transit travel (Widener 2017), store opening hours (Chen and Clark 2016), and individual activity spaces (Li and Kim 2018). Emergency and charitable food providers have their own temporal constraints (Mikelbank 2021) and spatial distribution (Rao et al. 2026). More fundamentally, geographers have questioned the food-desert construct itself. Shannon (2014) argues that food-desert research confines diet-related health problems within low-income places and treats them as matters of supermarket supply, and Widener (2018) argues that the metaphor's simplicity limits its usefulness and calls for measures that incorporate transportation, economic factors, and time use. In rural California, food insecurity among farmworkers persists amid highly productive agriculture and is tied to wages, immigration status, and labor conditions rather than to distance alone (Minkoff-Zern 2014). This report does not resolve these critiques. It works within the federal measures that agencies actually use and asks what those measures, taken together, can and cannot show.

# 3 Study Area

Santa Barbara County had 448,229 residents in the 2020 Census. The Santa Ynez Mountains divide it into two settlement systems. The South Coast runs from Goleta through Santa Barbara and Montecito to Carpinteria and includes the University of California campus and Isla Vista; its 52 tracts hold 46.5 percent of the county's population. North County holds the Santa Maria Valley (32 tracts, 34.3 percent of the population, including Santa Maria, Orcutt, and Guadalupe), the Lompoc Valley and Vandenberg Space Force Base (15 tracts, 13.5 percent), the Santa Ynez Valley (7 tracts, 5.4 percent), and, in the northeast interior, the Cuyama Valley, which is a single tract of 1,120 residents. Subregions here are defined from tract centers of population (Appendix B).

According to the 2020–2024 American Community Survey (ACS), 31.0 percent of county residents for whom poverty status is determined live below twice the federal poverty threshold. The share is 26.3 percent on the South Coast and 38.3 percent in the Santa Maria Valley, and it reaches 53.9 percent in the tract that contains the city of Guadalupe (U.S. Census Bureau 2026). Earlier ethnographic research documented food insecurity and coping strategies in three low-income, predominantly Latino communities in the county (Carney 2012). Ninety-four of the county's 108 tracts are classified as urban and fourteen as rural in the USDA data; rural tracts hold 7.9 percent of the population.

# 4 Data and Methods

## 4.1 Published access measures

The analysis uses the 108 Santa Barbara County tracts in the 2025 SNAP-authorized Retailer Access Map (SRAM). The release combines June 2025 SNAP-authorized retailer records, the 2020 Census, LandScan USA 2020 population patterns, 2020–2024 ACS characteristics, and a 2026 road network for driving distances (USDA ERS 2026b, 2026c). I compare straight-line (SD) and driving-distance (DD) estimates at the three published urban–rural threshold pairs: one and ten miles (1.6 and 16.1 km), one-half and ten miles (0.8 and 16.1 km), and one and twenty miles (1.6 and 32.2 km). The six definitions are labeled SD 1/10, DD 1/10, SD 0.5/10, DD 0.5/10, SD 1/20, and DD 1/20 (Table 1).

For urban tracts the ten- and twenty-mile variants are identical, because only the rural threshold differs. The six definitions are therefore four distinct urban definitions, and they share data sources throughout. I treat none of them as correct. For each tract and definition the quantity of interest, called the burden, is the number of low-income residents living beyond the definition's distance threshold from the nearest SNAP-authorized retailer.

## 4.2 An error in the published low-income field, and its correction

USDA defines low income as family income at or below 200 percent of the federal poverty threshold, and documents the tract variable TractLOWI as the number of low-income people in the tract (USDA ERS 2026b). In the released file, TractLOWI instead equals the ACS 2020–2024 estimate of residents whose income is at or above twice the poverty level, the final row (C17002_008) of table C17002 (U.S. Census Bureau 2026). The two values are identical in all 108 county tracts (Figure 1A). Nationally they are identical in 84,105 of the file's 84,119 tracts, with no mismatches; the remaining fourteen, all in Suffolk County, New York, have no published value. Connecticut tracts were matched on their six-digit tract code, because the ACS now uses the state's planning regions as county equivalents. In Santa Barbara County the published total is 291,867, against a true under-200-percent population of 131,431 (31.0 percent of the poverty universe). The published field accordingly falls as tract poverty rises (correlation −0.75), whereas the share below 200 percent of poverty rises with it (+0.75; Figure 1B). As of 16 November 2026 the USDA documentation and revision history listed no correction to this variable.

[[FIGURE:1]]

The published low-income, low-access counts inherit the error. In the county they equal the low-access population multiplied by TractLOWI and divided by the 2020 population, to within about two residents. This is consistent with the allocation USDA describes, in which subgroups are distributed within a tract in proportion to total population (USDA ERS 2026c). I therefore rebuilt the burden from the census table. For tract *i* and definition *s*,

[[EQ:burden]]

where *A*<sub>*i*</sub>(*s*) is the published low-access population, *U*<sub>*i*</sub> the ACS count below 200 percent of poverty, and *P*<sub>*i*</sub> the 2020 population. This keeps USDA's method and replaces only the faulty count. The cap binds in a single island tract with three residents. Dividing instead by the ACS poverty universe gives the same eight persistent tracts and twenty-three of the same twenty-seven compromise tracts, but larger burdens where dormitory or institutional populations are large (Appendix Table A1). The official low-income, low-access tract designations in Table 1 rest on a separate tract-level income flag and are reported as published.

## 4.3 Priority lists and shortfall

I rank tracts by *B*<sub>*i*</sub>(*s*) and take the *k* highest under each definition, breaking ties by tract identifier. I feature *k* = 27, one quarter of the county's tracts, and repeat the analysis at *k* = 10, 20, and 40. A tract on all six lists is called *persistent*. Let *O*<sub>*e*</sub>(*k*) be the sum of the *k* largest burdens under evaluation definition *e*. For any list *S* of *k* tracts, the shortfall is

[[EQ:shortfall]]

the percentage of the attainable burden under *e* that *S* misses. This is relative regret in the terminology of robust optimization (Kouvelis and Yu 1997).

## 4.4 The compromise list

The compromise list minimizes the largest shortfall across the six definitions:

[[EQ:minimax]]

where *x*<sub>*i*</sub> = 1 if tract *i* is selected. Scaling by *O*<sub>*e*</sub>(*k*) is a weighting choice: it treats a given percentage shortfall as equally serious under a definition that counts 4,000 residents and one that counts 42,000. Because each single-definition list is a feasible solution, the compromise list can never have a larger worst shortfall than the best of them. The empirical questions are the size of the improvement, which tracts change, and what the compromise costs under each definition. As a simple baseline I also rank tracts by the sum of their six burdens.

I solved each model exactly with the HiGHS solver through SciPy (Huangfu and Hall 2018; Virtanen et al. 2020), with zero optimality gap. To test dependence on the set of definitions, I omitted each definition in turn, re-optimized, and evaluated the result against all six. To find alternatives, I excluded the optimum and re-optimized, and I found the list that replaces the most tracts while allowing a stated increase in the worst shortfall.

## 4.5 Uncertainty and further checks

The ACS counts are sample estimates. I redrew each tract's under-200-percent count from a normal distribution centered on its estimate, with a standard error derived from the published margins of error of the six table cells below 2.00 (root sum of squares, divided by 1.645). I then recomputed burdens, single-definition lists, and the compromise list in each of 500 draws. Draws are independent across tracts and hold the low-access population fixed, so the exercise shows sensitivity to income sampling error only. The median relative standard error of a tract's under-200-percent count is 25 percent.

Further checks cover a rate-based objective (burden per resident), a reduced universe that excludes tracts where USDA flags at least 67 percent of residents as living in group quarters, together with tracts of fewer than 100 residents, and persistence at other list sizes (Appendix Table A2). Each tract is assigned to the 2020 Census place that contains its 2020 center of population (U.S. Census Bureau 2021a, 2021b).

## 4.6 Reproducibility

All steps, from the raw USDA and Census downloads to every number, table, and figure in this report, are scripted in Python 3.11 with NumPy 2.4.6, SciPy 1.17.1, and Matplotlib 3.11.2. The uncertainty simulation uses a fixed random seed. The raw inputs, scripts, and outputs are in the project repository described under Data and Code Availability.

# 5 Results

## 5.1 Definitions change the burden

Corrected countywide burdens range from 3,849 residents under SD 1/20 to 42,486 under DD 0.5/10, a factor of 11.0 (Table 1). At one and ten miles, the burden rises from 3,992 under straight-line distance to 12,071 under driving distance, a ratio of 3.0. Low-income residents make up 14 to 22 percent of the low-access population, depending on the definition. Under the field as published that share was 69 to 72 percent under every definition, which is the simplest visible sign of the error. Rural tracts contribute between 3 and 487 residents.

[[TABLE:t1]]

## 5.2 Lists built under one definition miss much of the burden under another

At one and ten miles the straight-line and driving lists share twenty of twenty-seven tracts. Evaluated under driving distance, the straight-line list contains 8,425 low-income, low-access residents and the driving list 9,856. The difference of 1,431 is a 14.5 percent shortfall. Seven tracts enter with a combined driving-distance burden of 2,079 and seven leave with 648; two of those leaving are rural, including the Cuyama Valley tract.

Across all pairs of definitions, rank correlations range from 0.28 to 0.98 and list overlaps from eight to twenty-six tracts. Figure 3 gives the full matrix. The largest shortfall is 47.9 percent: the DD 0.5/10 list contains 2,056 of the 3,948 residents attainable under SD 1/10. The reverse comparison is almost as large (47.6 percent). Every single-definition list has a worst shortfall of at least 27.6 percent (Table 2). No definition is a safe default.

Eight tracts are persistent and fifty appear on at least one list (Figure 2A). The persistent tracts are in Santa Maria (three), Montecito, Santa Barbara, the eastern Goleta Valley, the university campus area, and Santa Ynez (Table 3). Persistence depends on list size: two tracts are on every list of ten, three on every list of twenty, and sixteen on every list of forty.

[[FIGURE:2]]

[[FIGURE:3]]

## 5.3 A compromise list limits the largest shortfall

At *k* = 27 the compromise list has a worst shortfall of 11.3 percent, against 27.6 percent for DD 1/20, the best single-definition list on this criterion (Table 2). Four definitions are close to binding: DD 1/10 (11.3 percent), DD 0.5/10 (10.9), SD 1/10 (10.9), and DD 1/20 (10.5). The compromise is not free. Its mean shortfall across the six definitions (9.6 percent) is higher than that of the DD 1/20 list (8.9 percent), and under DD 1/20 it contains 1,022 fewer residents than that list. It protects against the worst case at some cost to the typical case.

[[TABLE:t2]]

The sum-of-six-burdens baseline reaches 14.3 percent at *k* = 27, so the optimization improves on the simplest rule by 3.0 percentage points. At *k* = 10, 20, and 40 the compromise list reaches 19.6, 15.5, and 6.3 percent, against 29.8, 29.1, and 9.7 percent for the best single-definition list (Figure 4A). The baseline is unreliable at small sizes: at *k* = 10 it is worse (38.7 percent) than the best single definition.

The compromise list shares twenty tracts with the DD 1/20 list. Relative to it, the compromise adds four tracts in the Santa Maria–Orcutt area (20.09 in Orcutt; 22.05, 22.10, and 24.09 in Santa Maria), one in Lompoc (28.02), and two on the South Coast (12.08 in Santa Barbara and 29.36 in Isla Vista). It removes seven South Coast tracts in Santa Barbara (1.02, 6, 12.03), Goleta (29.09, 29.34, 29.37), and the eastern Goleta Valley (30.07) (Figure 2B–D). The shift toward North County follows from the half-mile definitions, which count many more residents in compact Santa Maria tracts than the one-mile definitions do: tract 24.09 has 1 low-income, low-access resident under SD 1/10 and 1,044 under DD 0.5/10. The compromise list also includes the Guadalupe tract (25.04), where 53.9 percent of residents are below twice the poverty level, which appears on neither straight-line list at one mile. One persistent tract, 1.02, is not on the compromise list: it ranks between fourteenth and twenty-sixth under every definition, and the optimizer does better with tracts that rank high under some definitions.

[[TABLE:t3]]

## 5.4 The advantage is stable; the list is not

The margins between tracts near the cutoff are small. The twenty-seventh and twenty-eighth burdens differ by 3, 4, 9, 2, 0, and 18 residents across the six definitions in Table 1 order, and under SD 1/10 the twenty-seventh tract has ten residents.

Alternatives are close. The next-best list is 0.08 percentage points worse and differs by one tract. Allowing 0.5 or 2.0 points more shortfall permits three or seven replacements (Figure 4B). Omitting DD 0.5/10 from the optimization changes four tracts and raises the worst shortfall across all six definitions to 20.8 percent; omitting SD 1/10 changes one tract; omitting any other definition changes nothing (Appendix Table A3). The list is a compromise chiefly between the smallest and the largest definitions.

Under sampling uncertainty the comparison holds and the membership does not (Figure 4C). Across 500 draws the point-estimate compromise list has a median worst shortfall of 13.2 percent (5th to 95th percentile, 10.8 to 16.3), against 22.2 percent (15.8 to 28.1) for the best single-definition list, and it does better in 98.6 percent of draws. But the re-optimized list equals the point-estimate list in only 0.4 percent of draws, sharing on average 23.2 of its 27 tracts. Nine tracts are selected in at least 95 percent of draws: 1.01, 7, 15, 19.08, 20.11, 22.11, 23.07, 23.09, and 29.33. Twenty-nine are selected in between 5 and 95 percent. Six of the nine are also persistent. A defensible product is a stable core plus a contested set, not a single list of twenty-seven.

[[FIGURE:4]]

## 5.5 No list reaches the rural tracts

Every compromise list at *k* = 27 is entirely urban, both in the point estimates and in the stable core; at *k* = 40 a single rural tract enters. Three rural tracts appear on any single-definition list of twenty-seven: the Cuyama Valley (18), Vandenberg Space Force Base (9802), and a rural tract south of Lompoc (31.02). The largest rural burdens are 247 residents in tract 9802 and 124 in tract 18, both under driving distance at ten miles; at twenty miles they fall to 20 and 21. Rural tracts hold 7.9 percent of the county's population and at most 4.0 percent of any definition's burden.

This outcome is produced by the definitions. A rural resident counts only beyond ten or twenty miles, an urban resident beyond one-half or one mile, and the objective counts residents. A rate-based compromise list brings in one rural tract with a meaningful population, the Cuyama Valley, and the three-resident island tract (Appendix Table A2). Reweighting among the six federal definitions cannot change this much, because every one of them assigns rural tracts at most 4.0 percent of its burden.

# 6 Discussion

## 6.1 What a compromise across definitions can and cannot do

Rank correlation, list overlap, and shortfall answer different questions. Straight-line and driving distance at one and ten miles correlate at 0.71 and share twenty of twenty-seven tracts, yet a list built on one misses 14.5 percent of the other's attainable burden. Shortfall states the disagreement in the unit that a screening exercise cares about. This extends work that distinguishes overall agreement from misclassification (Nori-Sarma et al. 2023), which correlation-based comparisons (e.g., Burgoine, Alvanides, and Lake 2013) do not capture.

The compromise list is worth having when definitions disagree as much as they do here. No single definition keeps its worst shortfall below 27 percent; the compromise holds it near 11 percent, and that gap survives sampling error. Whether to accept the compromise is a substantive question. Minimax gives the half-mile definitions, which load on compact North County tracts, the same standing as the one-mile definitions, which load on lower-density South Coast tracts. An analyst who thinks walking-scale access matters more in one setting should weight accordingly.

Robustness across these definitions is robustness to their differences, not to what they share. All six apply long rural thresholds and count residents, so all six agree that remote places do not rank, and a list that performs well under all of them performs well at leaving those places out. An analyst who wants rural places considered must say so in the objective, through a rate, a rural quota, or a different threshold.

## 6.2 What the burden measures

A count of low-income residents beyond a distance threshold mixes need with settlement density. Two Montecito tracts are in the stable core. In tract 15, whose median family income is at the published top code of $250,000, only 16.6 percent of residents are below twice the poverty level, but almost all of them live more than a mile from a SNAP retailer, so the tract ranks high under every definition. Income-based poverty measures also ignore wealth. Conversely, the Guadalupe tract, where 53.9 percent of residents are below twice the poverty level, has no burden at all under straight-line distance at one mile because its residents live close to a store. Distance-based screening identifies where low-income residents are far from retailers, not where food insecurity is greatest, which is the critique that Shannon (2014) and Widener (2018) make of the food-desert construct. Within the logic of the federal measures, however, the corrected counts are a clear improvement. Under the published field, nine of the fifteen persistent tracts drop out after correction; in those nine, between 6.5 and 16.6 percent of residents are below twice the poverty level, against 31.0 percent countywide. They include tracts in Mission Canyon, Carpinteria, and Vandenberg Village (Appendix Table A1), selected largely because the field counted the residents who are not low income.

## 6.3 Implications for practice

A shortlist should be reported with the definition it was built on, its performance under the alternatives, a stable core, and the tracts that would replace its marginal members. Mohammadian Mosammam et al. (2017) weighted GIS-derived access measures and socioeconomic factors using importance scores elicited from neighborhood councils; contested tracts are the natural place for such local judgment.

The data error has a practical lesson of its own. The inverted field passed every arithmetic check, because the calculations were internally consistent. It was visible only in substance: low-income residents made up about 70 percent of the low-access population under every definition, and the highest-ranked tracts were not where local knowledge would place need. Users of the 2025 SRAM release should not use its low-income counts, or quantities derived from them, as published.

## 6.4 Limitations

The corrected burdens are a reconstruction, not a USDA product, and depend on the denominator choice described in Section 4.2. The uncertainty analysis covers income sampling error only; it does not cover error in the modeled low-access population or in USDA's proportional allocation, which can misplace low-income residents within a tract. Burdens are modeled counts of residents beyond a distance threshold from a SNAP-authorized retailer. They do not measure food insecurity, store quality, prices, opening hours, or travel by means other than driving. Student populations in Isla Vista and around the university campus affect the poverty counts in those tracts. The analysis covers one county and six related definitions; a half-mile urban and twenty-mile rural pair is not published. Equal treatment of tracts ignores differences in cost and in the usefulness of any intervention, and the analysis does not model a specific program or decision-maker.

# 7 Conclusion

Once an error in the federal source file is corrected, six published food-access definitions agree on eight of twenty-seven priority tracts in Santa Barbara County, and a list built under one definition can miss nearly half the burden under another. A compromise list limits the largest shortfall to 11.3 percent, against 27.6 percent for the best single definition, and that advantage survives uncertainty in the income estimates. The list itself does not: nine tracts are stable and twenty-nine are contested. No list of twenty-seven, single or compromise, reaches the county's remote rural communities in the Cuyama Valley or around Vandenberg. A shortlist should therefore travel with three things: the definition it was built on, the places that would replace its marginal members, and the places that no definition in the set can see.

# Data and Code Availability

The raw public inputs (the USDA SRAM 2025 release as downloaded on 8 November 2026, ACS table C17002 for Santa Barbara County and for all U.S. tracts, 2020 Census tract centers of population, tract boundaries, and place boundaries), the analysis scripts, and all outputs are available at https://github.com/nikithasg/santa-barbara-food-access. Running a single command reproduces every number, table, and figure in this report; Appendix B lists the steps.

# References

Averbakh, I. 2001. On the complexity of a class of combinatorial optimization problems with uncertainty. *Mathematical Programming* 90 (2):263–72. doi:10.1007/PL00011424.

Bao, K. Y., and D. Tong. 2017. The effects of spatial scale and aggregation on food access assessment: A case study of Tucson, Arizona. *The Professional Geographer* 69 (3):337–47. doi:10.1080/00330124.2016.1252271.

Burgoine, T., S. Alvanides, and A. A. Lake. 2013. Creating "obesogenic realities"; do our methodological choices make a difference when measuring the food environment? *International Journal of Health Geographics* 12:33. doi:10.1186/1476-072X-12-33.

Carney, M. 2012. Compounding crises of economic recession and food insecurity: A comparative study of three low-income communities in Santa Barbara County. *Agriculture and Human Values* 29 (2):185–201. doi:10.1007/s10460-011-9333-y.

Chen, X., and J. Clark. 2016. Measuring space–time access to food retailers: A case of temporal access disparity in Franklin County, Ohio. *The Professional Geographer* 68 (2):175–88. doi:10.1080/00330124.2015.1032876.

Conde, E. 2004. An improved algorithm for selecting *p* items with uncertain returns according to the minmax-regret criterion. *Mathematical Programming* 100 (2):345–53. doi:10.1007/s10107-003-0474-7.

Huangfu, Q., and J. A. J. Hall. 2018. Parallelizing the dual revised simplex method. *Mathematical Programming Computation* 10 (1):119–42. doi:10.1007/s12532-017-0130-5.

Kasperski, A., A. Kurpisz, and P. Zieliński. 2013. Approximating the min–max (regret) selecting items problem. *Information Processing Letters* 113 (1–2):23–29. doi:10.1016/j.ipl.2012.10.001.

Kouvelis, P., and G. Yu. 1997. *Robust discrete optimization and its applications*. Dordrecht, The Netherlands: Kluwer Academic Publishers. doi:10.1007/978-1-4757-2620-6.

Li, J., and C. Kim. 2018. Measuring individuals' spatial access to healthy foods by incorporating mobility, time, and mode: Activity space measures. *The Professional Geographer* 70 (2):198–208. doi:10.1080/00330124.2017.1338591.

Liese, A. D., J. D. Hibbert, X. Ma, B. A. Bell, and S. E. Battersby. 2014. Where are the food deserts? An evaluation of policy-relevant measures of community food access in South Carolina. *Journal of Hunger & Environmental Nutrition* 9 (1):16–32. doi:10.1080/19320248.2013.873009.

Mikelbank, B. A. 2021. Spatial, temporal, and transit access to emergency food providers. *The Professional Geographer* 73 (4):725–36. doi:10.1080/00330124.2021.1934881.

Minkoff-Zern, L.-A. 2014. Hunger amidst plenty: Farmworker food insecurity and coping strategies in California. *Local Environment* 19 (2):204–19. doi:10.1080/13549839.2012.729568.

Mohammadian Mosammam, H., M. Sarrafi, J. Tavakoli Nia, and A. Mohammadian Mosammam. 2017. Measuring food deserts via GIS-based multicriteria decision making: The case of Tehran. *The Professional Geographer* 69 (3):455–71. doi:10.1080/00330124.2016.1266949.

Nori-Sarma, A., K. R. Spangler, B. Wang, N. Cesare, K. A. Dukes, and K. J. Lane. 2023. Impacts of the choice of distance measurement method on estimates of access to point-based resources. *Journal of Exposure Science & Environmental Epidemiology* 33 (2):237–43. doi:10.1038/s41370-022-00414-z.

Rao, M., J. Shannon, J. S. Lee, A. Klinker, A. Borron, and A. Berg. 2026. Mapping disparities in charitable food access in Georgia. *The Professional Geographer* 78 (5):663–75. doi:10.1080/00330124.2026.2658658.

Shannon, J. 2014. Food deserts: Governing obesity in the neoliberal city. *Progress in Human Geography* 38 (2):248–66. doi:10.1177/0309132513484378.

Sparks, A. L., N. Bania, and L. Leete. 2011. Comparative approaches to measuring food access in urban areas: The case of Portland, Oregon. *Urban Studies* 48 (8):1715–37. doi:10.1177/0042098010375994.

U.S. Census Bureau. 2021a. Centers of population, 2020 Census: Census tracts, California. https://www2.census.gov/geo/docs/reference/cenpop2020/tract/ (last accessed 8 November 2026).

U.S. Census Bureau. 2021b. 2020 TIGER/Line shapefiles: Places, California. https://www2.census.gov/geo/tiger/TIGER2020/PLACE/ (last accessed 16 November 2026).

U.S. Census Bureau. 2026. American Community Survey 2020–2024 5-year estimates, table C17002: Ratio of income to poverty level in the past 12 months. https://data.census.gov/table/ACSDT5Y2024.C17002 (last accessed 15 November 2026).

U.S. Census Bureau. n.d. TIGERweb Census 2020 map service, census tracts layer. https://tigerweb.geo.census.gov/arcgis/rest/services/Census2020/tigerWMS_Census2020/MapServer/6 (last accessed 8 November 2026).

U.S. Department of Agriculture Economic Research Service (USDA ERS). 2026a. Food Access Research Atlas: Download the data (2025 SNAP-authorized Retailer Access Map data). https://www.ers.usda.gov/data-products/food-access-research-atlas/download-the-data (last accessed 16 November 2026).

U.S. Department of Agriculture Economic Research Service (USDA ERS). 2026b. Food Access Research Atlas: SNAP-authorized Retailer Access Map reference guide. https://www.ers.usda.gov/data-products/food-access-research-atlas/documentation/snap-authorized-retailer-access-map-reference-guide (last accessed 16 November 2026).

U.S. Department of Agriculture Economic Research Service (USDA ERS). 2026c. Food Access Research Atlas: SNAP-authorized Retailer Access Map data sources and technical methods. https://www.ers.usda.gov/data-products/food-access-research-atlas/documentation/snap-authorized-retailer-access-map-data-sources-and-technical-methods (last accessed 16 November 2026).

Virtanen, P., R. Gommers, T. E. Oliphant, M. Haberland, T. Reddy, D. Cournapeau, E. Burovski, et al. 2020. SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods* 17 (3):261–72. doi:10.1038/s41592-019-0686-2.

Walker, R. E., C. R. Keane, and J. G. Burke. 2010. Disparities and access to healthy food in the United States: A review of food deserts literature. *Health & Place* 16 (5):876–84. doi:10.1016/j.healthplace.2010.04.013.

Widener, M. J. 2017. Comparing measures of accessibility to urban supermarkets for transit and auto users. *The Professional Geographer* 69 (3):362–71. doi:10.1080/00330124.2016.1237293.

Widener, M. J. 2018. Spatial access to food: Retiring the food desert metaphor. *Physiology & Behavior* 193:257–60. doi:10.1016/j.physbeh.2018.02.032.

[[PAGEBREAK]]

# Appendix A. Supplementary Tables

Table A1 compares the main results under the low-income field as published, under the primary correction used in the main text, and under the alternative correction that divides by the ACS poverty universe. Table A2 reports persistence and the compromise list at other list sizes, the reduced tract universe, and the rate-based objective. Table A3 reports the dependence of the compromise list on individual definitions and its near-optimal alternatives. Table A4 lists the twenty-seven tracts of the compromise list with their places. Table A5 summarizes the subregions.

[[TABLE:a1]]

[[TABLE:a2]]

[[TABLE:a3]]

[[TABLE:a4]]

[[TABLE:a5]]

# Appendix B. Reproducing the Analysis

The repository contains the raw inputs under data/raw, with their sources, access dates, and SHA-256 checksums listed in data/SOURCES.md. Running python run_all.py from the repository root executes seven steps in order and takes about four minutes on a laptop:

1. scripts/01_build_tract_table.py extracts the 108 county tracts from the national SRAM files and joins ACS table C17002 and the 2020 tract centers of population.
2. scripts/02_check_lowincome_field.py compares TractLOWI with table C17002 for the county and for every U.S. tract (Section 4.2, Figure 1).
3. scripts/03_main_analysis.py computes burdens, lists, the shortfall matrix, and the compromise lists under the published field and both corrections (Tables 1, 2, A1).
4. scripts/04_sensitivity_analysis.py runs the sensitivity checks and the 500-draw uncertainty analysis (Tables A2, A3; Figure 4).
5. scripts/05_places_and_study_area.py assigns places and subregions and summarizes the study area (Section 3; Tables 3, A4, A5).
6. scripts/06_make_figures.py draws Figures 1 to 4.
7. report/build_report.py builds this report from report/report.md, filling every table directly from the results files, and report/check_numbers.py confirms that the numbers quoted in the text match the regenerated results.

Subregions are assigned from each tract's 2020 center of population: the Channel Islands lie south of 34.2° N; the South Coast lies south of 34.5° N; the Santa Maria Valley and the Cuyama Valley lie north of 34.8° N, west and east of 120.0° W; and the Lompoc Valley and the Santa Ynez Valley lie between, west and east of 120.3° W. Maps use an equirectangular projection scaled at 34.7° N, which is adequate at county scale.
