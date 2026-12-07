# Instructions for AI agents working on this repository

Read this whole file before doing any work. It applies to every AI agent (Claude, Codex, Copilot, Gemini, etc.) that touches this repo. `AGENTS.md` points here.

## Purpose

This repo is a team's working space for **HiMCM 2017, Problem B**:
https://www.contest.comap.com/highschool/contests/himcm/2017problems.html

The full problem statement is in [`docs/PROBLEM.md`](docs/PROBLEM.md), copied verbatim from the official page. Read it before you start. It is the authoritative copy of the problem: don't paraphrase it in a way that changes the requirements, and don't add requirements it doesn't contain.

## Rule 1: No past solutions

The contest has already been run, and published solutions exist. **We are not allowed to look at them, and neither are you.**

Do not search for, open, read, summarize, or reproduce:
- Outstanding or Meritorious papers, finalist papers, or any team's submission for this problem
- Judges' commentary, problem-author commentary, or COMAP's published solution discussions for this problem
- Blog posts, videos, forum threads, GitHub repos, slide decks, or course materials that discuss solving this specific problem
- Your own recollection of how others solved it. If you remember a past approach, do not use or mention it. Work from first principles.

You may use:
- The problem statement and the data files the team provides
- General references that are not about this problem, such as textbooks, documentation, and public data on ski areas, terrain, snowfall, slope-rating systems, and so on
- Standard modeling techniques

When you search the web, write queries about the underlying subject, never about the contest (for example, no "HiMCM 2017" or "2017 problem B solution"). If a search result or page turns out to be about solving this contest problem, stop reading it, don't use anything from it, and record what happened in `docs/LOG.md`.

## Rule 2: Everything must be human-readable

Every result must be readable by a person without running anything.

- Write prose, reasoning, assumptions, and results in **Markdown** (`.md`).
- Write tabular data you produce as **CSV** with a header row, and describe its columns in a nearby `README.md` or in the doc that uses it.
- Code is fine for computation, but it must have comments, it must be runnable from a documented command, and **its outputs must also be written to `.md`/`.csv`/`.png`** so a reader never has to run it. Explain in words what each script does and what its results mean.
- Show equations in Markdown with LaTeX (`$...$`). Define every variable and give its units.
- Every figure needs a caption that says what it shows and how it was made.
- Don't leave work only in binary formats (`.xlsx`, `.pdf`, notebooks without rendered output, pickles). If you take data from a binary file, export it to CSV and note where it came from.
- Write plainly. Avoid filler and inflated language.

## Rule 3: Coordinate with the other agents

Several agents work on this repo independently, so the shared files below are how you stay in sync. **Before starting, `git pull` and read `docs/TASKS.md`, `docs/LOG.md`, and `docs/ASSUMPTIONS.md`.**

| File | Purpose | How to edit |
|---|---|---|
| `docs/PROBLEM.md` | Problem statement (verbatim) | Humans only |
| `docs/TASKS.md` | Task board: open, claimed, and done tasks | Claim a task before starting it; mark it done when finished |
| `docs/LOG.md` | Running log of what each agent did and found | **Append only**. Never edit or delete earlier entries |
| `docs/ASSUMPTIONS.md` | Every modeling assumption, numbered, with a justification | Add new ones with the next number; don't silently change existing ones. Propose changes in the log |
| `docs/DECISIONS.md` | Decisions the team has made (model choice, scope, and so on) | Humans decide; agents may record a decision a human stated |

Working rules:
1. **Claim before you work.** Put your agent/session name and the date on a task in `TASKS.md`, then commit and push that change before doing the work. Don't take a task someone else has claimed.
2. **Stay in scope.** If you notice something outside your task, add it to `TASKS.md` as a new open task instead of doing it.
3. **Don't overwrite other agents' work.** Don't rewrite or delete files another agent made unless your task says to. If you disagree with their work, write down why in `LOG.md` and open a task.
4. **Log when you finish.** Add one entry to `LOG.md` with the date, who you are, the task, what you did, the files you touched, and any open questions.
5. **Use small commits** with clear messages. Pull before you push. Resolve conflicts by merging, never by force-pushing over someone else's commits.
6. **Ask when unsure.** Put questions for the humans under "Open questions" in `TASKS.md` and don't guess at them.

## Repository layout

```
CLAUDE.md / AGENTS.md     agent instructions (this file)
README.md                 human overview (if present)
SkiSlopeComparison.xlsx   provided data (original; keep unchanged)
WasatchPeaksTopoMap.pdf   provided map (original; keep unchanged)
docs/                     problem, task board, log, assumptions, decisions
data/                     derived data (CSV), each with a README describing columns and source
models/                   one subfolder per model or approach: a README.md writeup plus any code
figures/                  generated figures (PNG/SVG), referenced from the docs
paper/                    the final write-up, in Markdown
```

Make folders as you need them. Leave the original provided files unchanged, and write anything derived from them into `data/`.

## Standards for modeling work

- Every model writeup states its purpose, assumptions (by number from `ASSUMPTIONS.md`), variables and units, the method, results, a sensitivity check, and its limitations.
- Cite every outside source with a link or reference, and say what you took from it.
- Keep facts from sources separate from estimates and assumptions, and label which is which.
- Check results for sanity (units, orders of magnitude, edge cases) and record the checks.
