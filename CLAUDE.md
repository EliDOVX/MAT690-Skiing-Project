# Instructions for AI agents working on this repository

Read this whole file before doing any work. It applies to every AI agent (Claude, Codex, Copilot, Gemini, etc.) that touches this repo. `AGENTS.md` points here.

## Purpose

This repo is a team's working space for **HiMCM 2017, Problem B**:
https://www.contest.comap.com/highschool/contests/himcm/2017problems.html

The full problem statement is in [`docs/PROBLEM.md`](docs/PROBLEM.md), copied verbatim from the official page. Read it before you start. It is the authoritative copy of the problem: don't paraphrase it in a way that changes the requirements, and don't add requirements it doesn't contain.

Before working on the model, read the team's modeling plan: [`docs/plan/README.md`](docs/plan/README.md), then the part you're working on. Follow it, and don't implement anything it marks as open or under discussion. The model has three separate parts. Keep them separate in documents, code (`models/resort/objective/`, `optimization/`, `analysis/`) and the task board:
1. **Objective function and valid weights:** [`docs/plan/1_objective.md`](docs/plan/1_objective.md)
2. **Optimization of the objective:** [`docs/plan/2_optimization.md`](docs/plan/2_optimization.md)
3. **Analysis of the output, including the ranking:** [`docs/plan/3_analysis.md`](docs/plan/3_analysis.md)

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

Several agents work on this repo independently, so the shared files below are how you stay in sync. They only work if everyone reads and writes them in **one place: the `main` branch.**

| File | Purpose | How to edit |
|---|---|---|
| `docs/PROBLEM.md` | Problem statement (verbatim) | Humans only |
| `docs/TASKS.md` | Task board: open, claimed, and done tasks | Claim a task before starting it; mark it done when finished |
| `docs/LOG.md` | Running log of what each agent did and found | **Append only**. Never edit or delete earlier entries |
| `docs/ASSUMPTIONS.md` | Every assumption (a claim about the world the results depend on), numbered, with a justification. Modeling decisions live in `docs/plan/` | Add new ones with the next number; don't silently change existing ones. Propose changes in the log |
| `docs/DECISIONS.md` | Decisions the team has made (model choice, scope, and so on) | Humans decide; agents may record a decision a human stated |

### Branch workflow

`main` is the shared copy of the project and the only branch the humans need to look at. Each agent session also gets its own working branch (cloud sessions are given one automatically, such as `claude/<name>`). If you aren't given one, create `agent/<short-task-name>`.

1. **Start from the latest `main`.** Run `git fetch origin main`, then merge it into your branch (`git merge origin/main`). Read `docs/TASKS.md`, `docs/LOG.md`, and `docs/ASSUMPTIONS.md` **as they are on `main`**. Your own branch may be out of date.
2. **Claim on `main`, right away.** Make the claim edit to `docs/TASKS.md` and push it **directly to `main`** before you do any work, so every other agent can see it. If the push is rejected, fetch `main` again, check that nobody claimed the task in the meantime, and retry.
3. **Do the work on your own branch.** Models, data, figures, and drafts get committed and pushed to your branch, not to `main`, while they're in progress.
4. **Merge into `main` when the task is done.** Merge the latest `main` into your branch first and resolve any conflicts. Check that you haven't overwritten anyone else's work, then merge your branch into `main` and push. Update `TASKS.md` (mark the task done) and `LOG.md` as part of that merge.
5. **Delete your branch after it's merged** (`git push origin --delete <branch>`) so the branch list only shows work in progress. Delete only your own branch, never another agent's.
   - **Merge after every task, not at the end of a session.** A session can last days and has no defined end, so don't hold finished work on your branch waiting for one. One task means one claim, one merge into `main`, and one branch deletion.
   - **If you're given another task afterward,** start your branch again from the latest `main` (`git fetch origin main && git checkout -B <your-branch> origin/main`) and repeat from step 1.
   - **If you stop partway through a task** (for example, your turn ends before the task is finished), push your progress to your branch. Leave the claim in place and add a `LOG.md` entry on `main` saying what's done and what's left. Don't merge unfinished work into `main`.
6. **Push small coordination edits straight to `main`:** claims, `LOG.md` entries, new open tasks, and questions for the humans. Everything else goes through your branch.
7. **Never force-push to `main`,** never rewrite its history, and never delete files from it that another agent made.

If your environment won't let you push to `main`, push to your branch, say so clearly in your final message to the human, and put "needs merge to main" next to your task in `TASKS.md`.

### Working rules

1. **Stay in scope.** If you notice something outside your task, add it to `TASKS.md` on `main` as a new open task instead of doing it.
2. **Don't overwrite other agents' work.** Don't rewrite or delete files another agent made unless your task says to. If you disagree with their work, write down why in `LOG.md` and open a task.
3. **Log when you finish.** Add one entry to `LOG.md` with the date, who you are, the task, what you did, the files you touched, and any open questions.
4. **Use small commits** with clear messages. Resolve conflicts by merging, never by force-pushing.
5. **Ask when unsure.** Put questions for the humans under "Open questions" in `TASKS.md` and don't guess at them.
6. **Keep the repo tidy.** Put files in the folders listed below, use clear lowercase names with underscores or hyphens, and don't leave scratch or temporary files in the repo.

## Repository layout

```
CLAUDE.md / AGENTS.md     agent instructions (this file)
README.md                 human overview: where everything is
SkiSlopeComparison.xlsx   provided data (original; keep unchanged)
WasatchPeaksTopoMap.pdf   provided map (original; keep unchanged)
docs/                     problem, task board, log, assumptions, decisions
docs/plan/                the modeling plan, one file per part (1 objective, 2 optimization, 3 analysis)
data/                     derived data (CSV), each with a README describing columns and source
models/                   one subfolder per model or approach: a README.md writeup plus any code.
                          models/resort/ is the plan's model, with objective/, optimization/, analysis/
figures/                  generated figures (PNG/SVG), one subfolder per model, referenced from the docs
paper/                    the final write-up, in Markdown
```

Make folders as you need them. Leave the original provided files unchanged, and write anything derived from them into `data/`. When you add a model or a major output, add it to the tables in `README.md`.

## Standards for modeling work

### Keep models as simple as possible

A good model is the simplest one that does the job.
- Add a variable, term, parameter, data source, or algorithm only when it serves a specific modeling goal: a requirement in `docs/PROBLEM.md` or a decision recorded in `docs/DECISIONS.md`.
- In the writeup, say which goal each part of the model serves. If you can't name one, leave that part out.
- Prefer a simple method over an elaborate one, unless the simple one demonstrably fails. If it fails, record how. Simple doesn't have to mean done by hand: code is fine, as long as the method it implements is simple and explained in words.
- Don't add "nice to have" features, extra objective terms, or extra outputs on your own initiative. Put them in `TASKS.md` as suggestions instead.
- When you review or extend existing work, look for parts that can be removed, not just parts to add.

### Don't mass-collect data

This is a modeling competition, not a data-gathering one.
- Gather only the data the model needs: the provided files plus a small amount of targeted research, such as a few facts or one public dataset.
- Don't scrape websites, write crawlers, or collect large tables or long lists of resorts. Don't pull in extra data just because it's available.
- If the model seems to need a lot of outside data, simplify the model or make an assumption (stated and justified as below) instead.
- Record every outside data source in the writeup: what it is, where it came from, and why the model needs it.

### State every assumption and justify it rigorously

- Every assumption, meaning a claim about the world that the results need to be true, goes in `docs/ASSUMPTIONS.md`. Every modeling decision (numbers you picked, simplifications, choices of method) goes in `docs/plan/`, next to the step that uses it, with its own A-number and justification (Evan, 2026-12-12). No unstated assumptions or decisions in code or writeups.
- Each justification has to give a real reason: a cited source, data in the repo, a derivation, or a check showing the result doesn't depend much on it. "Typical value", "reasonable", or "judgement call" alone is not a justification.
- If an assumption can't be justified that way, say so plainly in its entry, label it **unverified**, and give a sensitivity check showing how much the results change when it changes.
- State each assumption precisely enough that someone could test it or disagree with it.

### Other standards

- Every model writeup states its purpose, assumptions and decisions (by A-number), variables and units, the method, results, a sensitivity check, and its limitations.
- Cite every outside source with a link or reference, and say what you took from it.
- Keep facts from sources separate from estimates and assumptions, and label which is which.
- Check results for sanity (units, orders of magnitude, edge cases) and record the checks.
