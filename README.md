# Breeding Scheme Consultant

Describe your breeding program in plain words, and Claude draws the whole Breeding Scheme on one page. It shows every step on a calendar, from crosses to the last trial, and points out dates, seed supply or numbers that do not add up. You do not need to write any code.

> [!WARNING]
> This is a first draft. Its default numbers, such as seeds per cross and days per generation, are proposals that are still being reviewed. The page lists every default it used, so please check them against your own program.

## What it does

- Asks you about your program and breaks it into steps: Crossing Nursery, Population Advancement, Evaluation Trial, Genotyping Project and Selection Event.
- Checks the dates, the seed supply and the arithmetic, and asks you when something does not fit.
- Gives you a one-page overview to look at, correct and share, with your cycle time on it.

This version covers one inbred line scheme at a time, in wheat or oat. It does **not** yet estimate genetic gain or add up costs.

## Install it in the Claude app (no terminal needed)

1. Download [breeding-scheme-consultant.zip](https://github.com/TriticeaeToolbox/breeding-scheme-consultant-plugin/raw/main/breeding-scheme-consultant.zip). Do not unzip it.
2. In Claude, open **Settings > Capabilities** and check that code execution and file creation is on.
3. Open **Plugins** in the sidebar, click **Add**, then **Upload plugin**, and choose the file. If your sidebar shows **Customize** instead, go to **Customize > Skills**, click **+**, then **Create skill**, then **Upload a skill**.

If you use Claude through your organization, an administrator may need to allow this. [Claude's help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude) has more detail.

## Install it in Claude Code (uses a terminal)

```
claude plugin marketplace add TriticeaeToolbox/breeding-scheme-consultant-plugin
claude plugin install breeding-scheme-consultant@breeding-scheme-consultant-draft
```

You also need Python 3 on your computer.

## Use it

Start a new chat and describe your program. A rough description is fine. For example:

> We breed spring oat. Each January we make 12 crosses among our 10 best lines in the greenhouse. We grow the hybrids that summer, plant about 300 headrows the next April, and pick the best for yield trials. Can you draw our scheme?

In Claude Code you can also type `/breeding-scheme-consultant:breeding-scheme-consultant`, followed by your description.

Claude shows you the page and asks a few questions. Answer in your own words, and it redraws the page.

## For maintainers

The skill is in `skills/breeding-scheme-consultant/`. After changing it, raise `version` in `.claude-plugin/plugin.json` and rebuild the download from the top folder of the repository:

```
rm breeding-scheme-consultant.zip
(cd skills && zip -r ../breeding-scheme-consultant.zip breeding-scheme-consultant)
```
