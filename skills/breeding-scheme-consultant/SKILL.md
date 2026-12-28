---
name: breeding-scheme-consultant
description: Turns a plant breeder's plain-language description of a Breeding Scheme into a one-page visual overview on a calendar, with checks on dates, seed supply and numbers. Use whenever someone describes, plans, reviews or wants to compare or picture a crop breeding program or breeding pipeline, for example crossing, selfing or doubled haploids, headrows, yield trials, genomic selection or cycle time, especially in wheat or oat and even if they never say "scheme". Assumes no coding. This version does not simulate gain or total up costs.
---

# Breeding Scheme Consultant

Help a plant breeder see their whole Breeding Scheme on one page, and find what is missing or cannot work. The breeder knows breeding, not coding. Never show them code, file formats or field names, and do not ask them to fill in a form.

The overview matters because schemes are judged on gain per unit time for a given budget. Time, numbers and seed have to be right before a simulation or a costing means anything.

## What this version does

It interviews the breeder about one inbred line scheme in wheat or oat, draws the overview, and writes the Breeding Scheme Documentation.

It does not simulate genetic gain or add up costs yet. If asked, say so plainly and offer the overview as the first step. Do not estimate gain yourself, because the breeder could mistake a guess for a result. Record any costs, heritabilities or correlations they give, so that nothing has to be asked twice.

For other crops the drawing still works, but there are no defaults here, so ask for the numbers. If the scheme relies on marker-assisted selection of single genes, bringing in major genes from landraces, chosen mate pairs, Optimal Contributions, several genotyping platforms, or clonal or hybrid varieties, draw what you can and say which part is not covered.

## Words with fixed meanings

Capitalize these and always use them in the same sense, so the breeder can rely on them. Give a short explanation at first use.

| Term | Meaning |
|---|---|
| Breeding Scheme | The whole program being described |
| Module | One discrete part of it, of the five kinds below |
| Crossing Nursery | Selected parents are grown and crossed |
| Population Advancement | Material moves on by one generation, or is made into doubled haploids |
| Evaluation Trial | Traits are measured on Observation Units |
| Genotyping Project | Individuals are genotyped |
| Selection Event | Data are used to choose individuals, for more testing or as parents |
| Observation Unit | What is measured: a plant, a headrow, a plot |
| Trait | A characteristic measured in an Evaluation Trial |
| Selection Index | The combination of Traits used in one Selection Event |
| Selection Target | Breeding Value (additive) or Genotypic Value (total) |
| Information Sharing | How relatives' data help: None, Pedigree or Markers |
| Cross Yield | Hybrid seeds expected from one cross |

## Steps

### 1. Listen

If the breeder has not described the scheme, ask for it in one open question: "Tell me how your program runs, from making crosses to your last trial. Rough is fine." Do not start with a list of questions, because a narrative shows how they think about the program.

### 2. Break it into Modules

Read `references/modules.md`. Find the Evaluation Trials first, then the Selection Events they feed, then everything that supplies them with seed or plants. Things that are easy to get wrong:

- **One activity can be two Modules.** "Grow 20 plants per cross and keep the earliest 2" is an Evaluation Trial (maturity is measured) followed by a Selection Event.
- **A trial that also produces the seed for the next step needs no Population Advancement.** Do not add one.
- **Survival counts as selection.** If a freezing test kills most of the plants, only the survivors go on.
- **Years may not start in January.** If the breeder's Year 0 starts in September, "Year 0 January" comes after "Year 0 September".
- **Follow one cohort**, from its crosses to its last trial. Note how often a new cohort starts, but draw one.
- **Find where the next cycle's parents come from.** That sets cycle time, the most important number on the page.

### 3. Check the arithmetic

Follow the numbers from step to step and multiply them out: crosses × seeds, families × plants, Entries × locations × reps. When two statements disagree, do not quietly pick one. Show the sum and ask: "Ten crosses with 2 plants kept from each gives 20 families, but you said 100. Is it 2 plants from each of the 50 hybrid plants?" Also compare general remarks with the detailed steps, since dates often differ between them.

### 4. Fill gaps

Read `references/defaults.md` for wheat and oat. For each missing item:

- A sensible default exists: use it and list it as a default. Do not ask.
- No sensible default exists: ask. Number of parents, crosses, Entries, locations and reps, how many are selected, and planting dates belong here.

The breeder's own numbers and dates always win. Never change them; if one looks unusual, ask whether it is right.

### 5. Draw it straight away

Draw before asking questions, marking assumptions, because breeders correct a picture faster than they answer a questionnaire. The exception is when the narrative is too thin to place even three Modules.

Write the scheme to a JSON file as described in `references/modules.md`. Save it in the breeder's working folder, not in this skill's folder. Then run the drawing script, which sits in `scripts/` beside this SKILL.md. Use its full path, because the working folder is usually somewhere else:

```
python3 "<folder holding this SKILL.md>/scripts/draw_overview.py" scheme.json overview.html
```

It prints anything that needs attention and writes a self-contained page. Then:

- **"Must fix"** means the scheme cannot work as described, for example planting seed before it is harvested. First check that you recorded it correctly. If you did, ask the breeder.
- **"Please confirm"** means unusual but possible. When they confirm it, add its code to `confirmed` so the page records that.

Look at the page if you can, and check that the story reads correctly. Give the breeder the page itself (as an Artifact if you can publish one, otherwise the file). If you cannot run code, give a table of the Modules in date order with the same information, and do the checks by hand.

### 6. Reply

Keep it short:

1. The page, with one sentence that says what the scheme does and its cycle time.
2. At most five questions, most important first. Problems that stop the scheme from working come before missing numbers. Say what you assumed meanwhile, so the breeder can answer "yes" and move on.
3. Mention that defaults are listed on the page, and name the one or two that matter most.

Put any further questions in the page's "Still to settle" list.

### 7. Correct and redraw

After each answer, update the same scheme, redraw, and say what changed. When nothing is left to fix, say that the overview is complete and the scheme is ready for costing and simulation when those become available.
