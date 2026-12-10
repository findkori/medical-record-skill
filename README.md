<p align="center"><img src="docs/media/icon.png" width="112" alt="Kori icon"></p>
<h1 align="center">Kori</h1>
<p align="center">An agent skill that turns a family's real medical records<br>into organized, traceable records and reports you can read.</p>
<p align="center">
  <a href="README.zh-CN.md">中文说明</a> ·
  <a href="https://findkori.com/en/">Website</a> ·
  <a href="https://findkori.com/en/#demo">Live demo</a> ·
  <a href="#install">Install</a>
</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="License: Apache-2.0"></a>
  <img src="https://img.shields.io/badge/agent%20skill-Claude%20Code-8a63d2" alt="Agent skill for Claude Code">
  <img src="https://img.shields.io/badge/node-%E2%89%A518-339933" alt="Node.js 18 or later">
  <img src="https://img.shields.io/badge/python-3-3776ab" alt="Python 3">
</p>

<p align="center"><a href="https://findkori.com/en/#demo"><img src="docs/media/overview-en.png" width="760" alt="A report produced by the skill for a fictional patient: one-line summary, three key lab changes, and key points with record numbers"></a></p>
<p align="center"><sub>A report for a <b>fictional</b> patient, from the <a href="https://findkori.com/en/#demo">live demo</a>. Every point links back to a record number.</sub></p>

Kori gives your AI assistant one fixed way to handle real medical records: scans,
photos, PDFs and hospital exports, in any language. The assistant **converts** them
into one record per visit or result, **analyzes** them into two reports — one in plain
language for the patient and family, one for clinicians — and, only when you ask,
**presents** them as a web page, a PDF or whatever form you choose.

It is for the family member who keeps a folder of lab results and discharge letters and
wants to walk into the next appointment knowing what changed, what is still unclear,
and what to ask.

Everything stays on your own computer. Kori is reference material for talking with a
doctor; it is not a diagnosis.

## Convert → analyze → present

Each stage uses only the output of the one before it. When a later stage finds a gap
or an error, the assistant goes back, fixes it there, and regenerates what follows.

<p align="center"><img src="docs/media/flow-en.png" width="720" alt="The three stages with their inputs and outputs, plus intake, targeted analysis and the to-check list"></p>

| Stage | In | Out |
| --- | --- | --- |
| **1. Convert** | Original documents, any format, any language | Sealed, renamed originals in `source/`; one file per record in `records/`, with an index back to the page it came from |
| **2. Analyze** | `records/` and the person's profile | A plain-language report and a clinician report: every lab trend, derived indices (eGFR, FIB-4 and more), the course of each condition, differential diagnoses including rare diseases, treatment options, an independent review |
| **3. Present** | The reports, or one targeted answer | Only when asked: a web page, a PDF, a one-page summary for the doctor — the form is your call |

New documents later go through **intake**: drop them into `inbox/` and the assistant
deduplicates, converts, checks and seals them, then asks whether to update the
analysis. A single question ("Is her kidney function getting worse?") gets a
**targeted analysis** of its own, filed apart from the main report.

## Trends you can trust

Lab results are read as trends, one laboratory at a time. A change only counts when
it is larger than the test's normal biological variation (the reference change value),
and a slow drift that stays inside the normal range is still reported. The arithmetic
is done by a small script, so the same input always gives the same numbers.

<p align="center"><img src="docs/media/trends-en.png" width="720" alt="eGFR falling from 80 to 48 over three years, with the normal band and thresholds"></p>

## Problems go on a list, not into a footnote

When two records disagree, a value looks wrong, or a laboratory changed its method,
the assistant files the problem in the person's `verify/` folder: both versions side
by side with their sources, why it matters, how the report treats it for now, and
steps you can follow to check it — easiest first. Anything in the report that depends
on an open item is marked *unconfirmed*.

<p align="center"><img src="docs/media/verify-en.png" width="720" alt="To-check item V01: two potassium results on the same day, 5.9 and 4.6, with sources, why it matters and how to check"></p>

## Built to be checked

- **Traceable.** Every record names its source file and page; every statement in a
  report names its record (`R0047`) or reference.
- **Sealed originals.** Source files are renamed, made read-only and sealed once
  checked. Later work reads only the records; looking at an original again needs your OK.
- **Nothing left out.** Medications, labs, imaging, visits, operations and allergies
  are kept as written — no summarizing, no rounding, also in translation.
- **Asks before it shares.** Nothing is pushed, uploaded or published without telling
  you where it goes and who can see it.
- **Light on context.** Each person's folder has a `catalog.json`; the assistant reads
  it first and opens only the lines it needs.
- **Not your doctor.** The output is reference material and questions to bring to an
  appointment. It never changes a treatment.

## The whole workflow in under a minute

<p align="center"><a href="https://findkori.com/en/#video"><img src="docs/media/video-poster-en.png" width="640" alt="Promo video: the whole workflow in under a minute"></a></p>
<p align="center"><sub><a href="https://findkori.com/en/#video">Watch the video on findkori.com</a></sub></p>

## Install

Requirements: [Node.js](https://nodejs.org/) 18 or later and
[git](https://git-scm.com/) for the installer; Python 3 for the three helper scripts
(standard library only).

```bash
npx -y github:findkori/medical-record-skill
```

This installs the skill to `~/.claude/skills/medical-record`, where
[Claude Code](https://claude.com/claude-code) finds it. Start a new session to load it.

For another AI assistant, name it with `--agent`; each one reads skills from its own folder:

```bash
npx -y github:findkori/medical-record-skill --agent codex      # Codex (~/.agents/skills)
npx -y github:findkori/medical-record-skill --agent detected   # every assistant found on this computer
```

`--agent` accepts `claude`, `codex`, `gemini`, `cursor`, `copilot`, `opencode`, `windsurf`,
`qwen`, `trae`, `kimi`, `agents` (the shared `~/.agents/skills` folder) and `detected`;
separate several with commas. For an assistant not on this list, use the skills CLI below.

| Command | What it does |
| --- | --- |
| *the same command again* | Update to the latest version |
| `… --agent <name>` | Install for another assistant (see above) |
| `… --link <folder>` | Hot deploy: link the skill folder to a local copy, so every edit is live at once |
| `… --project` | Install into the current project (e.g. `.claude/skills/`) instead of your home folder |
| `… --dir <skills folder>` | Install into another skills folder |
| `… --status` | Show what is installed |
| `… --uninstall` | Remove it |

The installer only replaces or removes what it installed itself; if another folder is
already at the target it stops, unless you add `--force`.

**Other ways to install**

- As a Claude Code plugin: run `/plugin marketplace add findkori/medical-record-skill`,
  then `/plugin install medical-record@findkori`. Update it with `/plugin marketplace update findkori`.
- With the [skills CLI](https://github.com/vercel-labs/skills), which knows about 60
  assistants: `npx skills add findkori/medical-record-skill -g -a <assistant>` (for example
  `-a codex`; leave out `-a` to choose from a list).

### For AI assistants installing this for someone

If a user pasted this page's link and asked you to install the skill:

1. **Check the tools first.** Run `node --version` (needs 18 or later) and `git --version`.
   If one is missing or too old, tell the user in one plain sentence what you will install
   and why, then install it with the system's package manager:
   - Windows: `winget install --id OpenJS.NodeJS.LTS -e` and `winget install --id Git.Git -e`
   - macOS: `brew install node git` (if Homebrew is missing, use the installers from
     [nodejs.org](https://nodejs.org/) and [git-scm.com](https://git-scm.com/))
   - Linux: the distribution's package manager, e.g. `sudo apt install nodejs npm git`

   Open a new terminal afterwards (or refresh PATH) and check again. Without a terminal at
   all (a web chat), say that you cannot install skills and point the user to
   [findkori.com/en/#install](https://findkori.com/en/#install).
2. **Install it for yourself**: run `npx -y github:findkori/medical-record-skill --agent <you>`
   with your own name from the `--agent` list above (`claude` is the default and can be left
   out). If you are not on the list, run
   `npx -y github:findkori/medical-record-skill --agent agents`, or use the skills CLI with
   `-a <you>`. Example for Codex: `npx -y github:findkori/medical-record-skill --agent codex`.
   If the skill still does not show up in a new session, your version may read another
   folder: older Codex builds use `~/.codex/skills`, so rerun with `--dir ~/.codex/skills`.
3. **Open a new chat.** Skills load only when a session starts. If you can start a new
   chat/session yourself, do it and continue there; otherwise tell the user exactly how
   (e.g. the "New chat" button, or quit and restart the command-line tool).
4. **In the new chat, ask the user where to start**: whose records they want to organize,
   and where the files are now. Examples of what they can say are under [Use](#use).

## Use

Talk to the assistant as you normally would. It first works out where the records
live, how far this person has got, and what your own project settings say, then reads
only the document the task needs.

| You say | What happens |
| --- | --- |
| "Here are my mother's lab results and discharge letters from the last few years — please sort them out." | Intake and stage 1: it proposes a folder, waits for your OK, archives and seals the originals, extracts every page into records, and lists anything it is unsure about. |
| "Do a full analysis: one version I can read, one for her doctor." | Stage 2: lab trends and derived indices, medication and rare-disease checks, an independent review, two reports. |
| "Is her kidney function getting worse?" | A targeted analysis filed in `analysis/targeted/T01_…/`, with what it changes in the full analysis. |
| "Make a web page I can print for next week's appointment." | Stage 3: it asks who will read it and in what form, suggests a method, then builds and checks it. |
| "I found the original — the potassium was 4.6." | The to-check item is closed, the record corrected, and the affected tables and reports rerun. |

Each person gets a numbered folder; names never appear in paths.

```
patients/
  roster.md        list of people: number, name, progress
  p001/
    README.md      start here: where things are, how to reply
    catalog.json   quick index for the assistant
    profile.md     background
    inbox/         drop new files here
    source/        originals, sealed read-only
    records/       one file per record, index, page maps
    analysis/      two reports; targeted/ for single questions
    present/       pages, PDFs …
    verify/        items for you to check
```

## Documents

Everything that gets installed is in [`skills/medical-record/`](skills/medical-record/);
this page, the images and the installer stay here on GitHub. The workflow documents are
written in Chinese; the assistant replies in your language, and stage 1 records are in
English by default.

| File | For |
| --- | --- |
| [SKILL.md](skills/medical-record/SKILL.md) | Entry point: what to check first, which document to read for each task |
| [overview.md](skills/medical-record/overview.md) | The stages, the folder layout and the rules every stage follows |
| [intake.md](skills/medical-record/intake.md) · [stage1-convert.md](skills/medical-record/stage1-convert.md) | New person, new files, conversion |
| [stage2-analyze.md](skills/medical-record/stage2-analyze.md) · [stage2-targeted.md](skills/medical-record/stage2-targeted.md) | Full analysis, single questions |
| [stage3-present.md](skills/medical-record/stage3-present.md) | Display rules and output steps; [a sample page](skills/medical-record/templates/site/README.md) |
| [verify.md](skills/medical-record/verify.md) | The to-check list |
| [naming.md](skills/medical-record/naming.md) | Folder tree, file names, numbering |
| [tools/](skills/medical-record/tools/) | `check_records.py`, `calc_labs.py`, `build_catalog.py` |

## License

[Apache License 2.0](LICENSE). The license does not grant use of the Kori name or logo.
The biological-variation values in `skills/medical-record/references/biovar-ricos2014.csv` remain the work of
their authors (Ricós et al.); see [NOTICE](NOTICE).

Kori produces reference material to discuss with a doctor. It is not a diagnosis and
does not replace medical advice.

Questions and feedback: [feedback@findkori.com](mailto:feedback@findkori.com) ·
[findkori.com](https://findkori.com/en/)
