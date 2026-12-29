# Breeding Scheme Consultant

Describe your breeding program in plain words, and an AI assistant such as Claude draws the whole Breeding Scheme on one page. It shows every step on a calendar, from crosses to the last trial, and points out dates, seed supply or numbers that do not add up. You do not need to write any code.

> [!WARNING]
> This is a first draft. Its default numbers, such as seeds per cross and days per generation, are proposals that are still being reviewed. The page lists every default it used, so please check them against your own program.

## What it does

- Asks you about your program and breaks it into steps: Crossing Nursery, Population Advancement, Evaluation Trial, Genotyping Project and Selection Event.
- Checks the dates, the seed supply and the arithmetic, and asks you when something does not fit.
- Gives you a one-page overview to look at, correct and share, with your cycle time on it.

This version covers one inbred line scheme at a time, in wheat or oat. It does **not** yet estimate genetic gain or add up costs.

## Install it

First, download [breeding-scheme-consultant.zip](https://github.com/TriticeaeToolbox/breeding-scheme-consultant-plugin/raw/main/breeding-scheme-consultant.zip). Then follow the steps for the assistant you use. No terminal is needed for these.

> [!NOTE]
> The skill was written for Claude and has not yet been tried in a ChatGPT or Gemini conversation. These menus also change often, so follow the linked help page if yours look different. Steps checked in December 2026.

### Claude

Works on free and paid accounts.

1. Open **Settings > Capabilities** and check that code execution and file creation is on.
2. Open **Plugins** in the sidebar, click **Add**, then **Upload plugin**, and choose the zip file. If your sidebar shows **Customize** instead, go to **Customize > Skills**, click **+**, then **Create skill**, then **Upload a skill**.

If you use Claude through your organization, an administrator may need to allow this. More detail: [Claude's help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### ChatGPT

Uploading a skill on the ChatGPT website needs a Business, Enterprise or Edu account, and your administrator may have to allow it.

1. Open **Plugins** in the sidebar, then the **Skills** tab.
2. Click **Add** or **Create**, then **Upload from your computer**, and choose the zip file.
3. Wait for the security check to finish.

On a Plus or Pro account you may not see this. If so, use the [Codex steps](#codex-openai) below instead. More detail: [ChatGPT's help page](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

### Gemini

Works without a paid plan. You need to be 18 or over, signed in, with **Keep activity** on. Work and school accounts may not have skills yet.

1. Unzip the file. You get a folder called `breeding-scheme-consultant`.
2. On a computer, open [gemini.google.com](https://gemini.google.com) and go to the **Skills** page.
3. Click **Create**, then **Upload**, and choose that folder.
4. Look over the skill, then click **Create**.

More detail: [Gemini's help page](https://support.google.com/gemini/answer/18977944).

## Install it with a terminal

You need Python 3 on your computer for all of these.

### Claude Code

Needs a paid Claude plan (Pro or higher) or a paid Claude Console (API) account.

```
claude plugin marketplace add TriticeaeToolbox/breeding-scheme-consultant-plugin
claude plugin install breeding-scheme-consultant@breeding-scheme-consultant-draft
```

### Codex (OpenAI)

Needs a paid ChatGPT plan (Plus or higher) or a paid OpenAI API key.

```
codex plugin marketplace add TriticeaeToolbox/breeding-scheme-consultant-plugin
codex plugin add breeding-scheme-consultant@breeding-scheme-consultant-draft
```

### Antigravity (Google)

Works with a free Google account, with a weekly limit on use. Antigravity has replaced Gemini CLI for personal accounts, both free and paid.

Unzip the download and move the `breeding-scheme-consultant` folder into `.gemini/config/skills/` in your home folder. More detail: [Antigravity's skills page](https://antigravity.google/docs/skills).

### Gemini CLI (Google)

Only for organizations with a Gemini Code Assist license, or people with a paid Gemini API key. Everyone else should use Antigravity.

```
gemini skills install https://github.com/TriticeaeToolbox/breeding-scheme-consultant-plugin.git --path skills/breeding-scheme-consultant
```

## Use it

Start a new chat and describe your program. A rough description is fine. For example:

> We breed spring oat. Each January we make 12 crosses among our 10 best lines in the greenhouse. We grow the hybrids that summer, plant about 300 headrows the next April, and pick the best for yield trials. Can you draw our scheme?

If the assistant does not pick up the skill by itself, choose it by name before your description:

- **Claude Code:** type `/breeding-scheme-consultant:breeding-scheme-consultant`
- **ChatGPT:** type `@` and pick the skill
- **Codex:** type `$` and pick the skill
- **Gemini or Antigravity:** type `/` and pick the skill

The assistant shows you the page and asks a few questions. Answer in your own words, and it redraws the page.

## For maintainers

The skill is in `skills/breeding-scheme-consultant/`. After changing it, raise `version` in `.claude-plugin/plugin.json` and rebuild the download from the top folder of the repository:

```
rm breeding-scheme-consultant.zip
(cd skills && zip -r ../breeding-scheme-consultant.zip breeding-scheme-consultant)
```
