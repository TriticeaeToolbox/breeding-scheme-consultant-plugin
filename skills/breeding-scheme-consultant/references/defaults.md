# Defaults for wheat and oat

Use a value only when the breeder gives none, and list every one used under `defaults` with its "why" in plain words. "Basis" shows how far to trust it: **Published**, **Calculated** from published figures, **Breeder** (an oat and wheat breeder's own estimate) or **Judgment**. Tell the breeder when a Judgment value matters to the result. Figures are mostly from the United States.

## Crossing

| Item | Oat | Wheat | Basis |
|---|---|---|---|
| Hybrid seeds from each cross (Cross Yield) | 5 | 20 | Breeder |

Parents mate at random. No default for number of parents or crosses.

## Time for one generation, seed to seed

| Setting | Days | Basis |
|---|---|---|
| Spring oat, greenhouse | 120 | Calculated |
| Spring oat, speed breeding | 75 | Calculated |
| Winter oat, greenhouse, with cold treatment | 170 | Judgment: spring oat plus up to 50 days of cold |
| Spring wheat, greenhouse | 150 | Calculated |
| Spring wheat, speed breeding | 65 | Judgment |
| Winter wheat, greenhouse, with cold treatment | 180 | Judgment |

Doubled haploids, hybrid seed to doubled haploid seed: 12 months for spring wheat and 16 for winter wheat (Published), 12 for oat (Judgment). Oat gives very few: about 0.35 lines for every 100 florets pollinated, against about 3 lines from each wheat spike.

Winter types grown without cold flower late and unevenly. If a scheme skips cold treatment on purpose, to select against vernalization requirement, that is a valid choice; just confirm the time allowed.

## Usual field season, planting to harvest

| Crop | Usual days | Ask if shorter than | Ask if longer than |
|---|---|---|---|
| Spring oat | 97–125 | 80 | 150 |
| Winter oat | 215–290 | 160 | 350 |
| Spring wheat | 106–109 | 85 | 160 |
| Winter wheat | 256–321 | 215 | 365 |

The drawing script applies these limits. Check the time of year yourself, for the breeder's location. In the US, winter oat is usually planted from mid-September to early December and harvested from May to August, and northern sites are planted earliest and harvested latest.

## Seeds

| Item | Default | Basis |
|---|---|---|
| Seeds from one potted plant, several heads | 60 | Judgment |
| Seeds from one oat panicle | 20 | Published |
| Seeds from one crowded wheat plant, one spike | 19 spring, 40 winter | Published |
| Seeds from one doubled haploid plant | 60 | Oat Calculated, wheat Judgment |
| Seeds in a gram | 32 oat, 33 wheat | Calculated |
| Seeds to plant a headrow | 50 | Judgment |
| Seeds to plant a yield plot of 5 square metres | 1,500 | Judgment, about 300 for each square metre |
| Harvest from each square metre | 260 g oat, 340 g spring wheat, 350 g winter wheat | Published farm averages |

Seed harvested = area × harvest per square metre. A 1-metre headrow (0.3 square metres) of oat gives about 78 g, or 2,500 seeds: enough for one yield plot, not a trial at several locations. A single plant gives enough for a headrow, not a plot.

## Selection

| Item | Default |
|---|---|
| Selection Target | Breeding Value |
| Information Sharing | Markers if Candidates or their close relatives are genotyped, otherwise None |
| Data used | Everything available by the date of the Selection Event |
| Traits in the Selection Index | The Traits measured by then; ask how much each one matters |

No default for: number of Entries, locations, reps, number selected.

## Costs

This version does not add up costs. If the breeder gives a cost, record it in `cost_note`. Do not offer cost figures.
