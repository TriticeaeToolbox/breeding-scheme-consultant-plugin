# Recording a Breeding Scheme

Use this to decide what to capture for each Module and how to write `scheme.json`. The breeder never sees this file's field names.

## What to capture

All Modules: a short name, start and end dates, how many individuals or lines go in (`n_in`) and come out (`n_out`).

| Kind (`type`) | Also capture |
|---|---|
| `crossing` | `n_in` parents, `crosses`, `cross_yield`. Parents mate at random. Seeds out = crosses × Cross Yield, worked out for you. |
| `advancement` | `method`: `greenhouse`, `field` or `dh`; `selfed` true or false (false = seed increase only). One Module for each generation. |
| `trial` | `n_in` Entries, `unit` (plant, headrow, plot), `locations`, `reps`, `data_date`, `traits`, `setting`: `field` or `greenhouse`. Add `"harvested": false` when it is scored but not cut. Set `n_out` only if fewer Entries survive or are harvested. |
| `genotyping` | `n_in` samples, `markers`, `data_date`. One platform for each scheme. |
| `selection` | `n_in` Candidates, `n_out` selected, `purpose` (parents, more testing, release), `traits` in the Selection Index, `info` (None, Pedigree, Markers), `target` (Breeding Value unless told otherwise). Only a start date. |

Seed, where known: `seed_out` (seeds from each individual or Entry) and `seed_needed` (seeds needed for each Entry over all its locations and reps). Count seeds, not grams.

Any Module can have `note` (one sentence shown in the table), `informs_later` (true when its data arrive too late for this cohort but help later cycles) and `cost_note` (a cost the breeder gave, in words).

## Links

Each link has `from`, `to` and `kind`:

- `seed`: seed or plants physically move. Add `each` when several individuals come from one parent plant or line: 4 F3 seeds from each family is `"each": 4`.
  Into a Genotyping Project, `seed` means the plants are sampled while they grow.
- `data`: a trial or Genotyping Project informs a Selection Event.
- `selected`: a Selection Event decides who goes into a trial, advancement or crossing.

When a Selection Event stands between two trials, record all three: first trial → selection (`data`), selection → second trial (`selected`), and first trial → second trial (`seed`). The checks use the last one for seed supply and dates.

## Dates

- Calendar: `"2027-10"` or `"2027-10-15"`.
- Scheme years: `"Y1-10"` is October of Year 1. Set `year_start_month` to the month in which the breeder's year begins. With 9, `"Y0-01"` is the January after `"Y0-09"`.

  A step that runs from May to September ends in `"Y1-09"`, because September opens the next year.

Use one style throughout. Month precision is fine. "Four months in the greenhouse from September" ends in January.

## Example

```json
{
  "name": "Two-stage spring oat scheme",
  "crop": "spring oat",
  "place": "Ithaca, New York",
  "year_start_month": 1,
  "modules": [
    {"id": "X1", "type": "crossing", "name": "Crossing Nursery", "start": "Y0-01", "end": "Y0-05",
     "n_in": 10, "crosses": 12, "cross_yield": 5},
    {"id": "A1", "type": "advancement", "name": "F1 to F2 in greenhouse", "start": "Y0-06", "end": "Y0-10",
     "n_in": 60, "n_out": 60, "method": "greenhouse", "selfed": true, "seed_out": 60},
    {"id": "T1", "type": "trial", "name": "F2-derived headrows", "start": "Y1-04", "end": "Y1-08",
     "data_date": "Y1-09", "n_in": 300, "unit": "headrow", "locations": 1, "reps": 1,
     "setting": "field", "traits": ["maturity", "grain yield"]},
    {"id": "S1", "type": "selection", "name": "Choose parents", "start": "Y1-10",
     "n_in": 300, "n_out": 10, "purpose": "parents", "traits": ["grain yield"], "info": "None",
     "target": "Breeding Value"}
  ],
  "links": [
    {"from": "X1", "to": "A1", "kind": "seed"},
    {"from": "A1", "to": "T1", "kind": "seed", "each": 5},
    {"from": "T1", "to": "S1", "kind": "data"}
  ],
  "next_cycle": {"from": "S1", "to": "X1", "start": "Y2-01"},
  "cohort_every_months": 12,
  "traits": [
    {"name": "grain yield", "goal": "higher", "heritability": "0.3 on a headrow", "correlations": "0.3 with maturity"}
  ],
  "defaults": [
    {"item": "Hybrid seeds from each cross", "value": "5", "why": "Usual for oat; breeder's estimate"}
  ],
  "questions": ["How many locations do you use for the first yield trial?"],
  "confirmed": []
}
```

`next_cycle` draws the new Crossing Nursery and gives the cycle time. If the breeder has not said where the next parents come from, leave it out and ask.

Write names, notes, defaults and questions in plain words: they appear on the breeder's page.
