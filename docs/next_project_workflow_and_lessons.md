---
title: "Workflow and lessons for the next modeling project"
subtitle: "From the HiMCM 2017 Problem B project (December 7–14, 2026), for the HiMCM 2016 Problem A project"
---

# 1. What this document is

The team just finished a one-week modeling paper (HiMCM 2017 Problem B, a ski resort design) with several Claude sessions working in one GitHub repository. This document says how to run the next project (HiMCM 2016 Problem A, "Swim, Bike, and Run", in a new repository) and what to do differently. Section 2 summarizes the new problem's requirements as a table to start the plan from. Section 3 lists what worked and Section 4 what went wrong, with the evidence. Sections 5 to 9 are the workflow to follow. Section 10 is a checklist for the last day.

Give this document to every AI session at the start of the new project, together with the new repository's `CLAUDE.md`. Where the two disagree, `CLAUDE.md` and the team's own instructions win.

# 2. The new problem: HiMCM 2016 Problem A, "Swim, Bike, and Run"

Source: https://www.contest.comap.com/highschool/contests/himcm/2016problems.html. On day 1, copy Problem A into `docs/PROBLEM.md` **verbatim**, and export the attachment `HiMCM_TriDataSet.xlsx` to CSV in `data/`, with a README that describes every column and its units (the problem page explains the columns).

**What the problem gives:** a town plans an open Olympic-distance triathlon (1,500 m swim, 40 km bike, 10 km run) for about 2,000 athletes, with divisions by gender, age and status (pro, premier, open). The sponsors want little congestion on the course, and the Mayor wants local roads closed for no more than 5.5 hours. The data set holds results from a recent Olympic-distance triathlon: gender, age, status, each leg's time, transition times and total time.

**Requirements table (start `docs/plan/` from this):** every row must end up answered in the paper, and the paper must say where.

| # | Requirement (from the problem) | What the answer must contain | Lesson that applies (Section 4) |
|---|---|---|---|
| 1 | Part I: explore minimizing course congestion and road closure time | A stated, measurable definition of congestion, justified by a cited source, and how the model computes it | 9: define "congestion" from an outside fact, not a threshold we pick |
| 2 | Part I: road closure no more than 5.5 hours | The road-closure time of the final schedule, computed the same way for every option, with its margin below 5.5 hours | 5: meet the stated limit with margin, not at the edge |
| 3 | Part I(1): the race divisions to use | An actual list of divisions | 6: answer in the form asked |
| 4 | Part I(2): a schedule of wave start times | An actual schedule (a table of waves and start times) | 6: answer in the form asked |
| 5 | Part II: congestion or road-closure advantages from changing the swim, bike or run distances | A comparison of the distance options against the Part I result, using the same measures | 7: if an option changes nothing, say so and why |
| 6 | Part III: two-page letter to the Mayor; its second page is the race-day schedule | The letter, written last, with the numbers from rows 1 to 5 | 8: the letter's numbers must match the body |

**Contest format:** one-page Summary Sheet; the two-page letter to the Mayor as the first two pages of the report; a solution of at most 30 pages, 33 pages in all. The appendix and references do not count toward the 33 pages.

**Before writing anything, confirm the course's own rules with the teacher**, because last time they differed from the contest's: page limit (last time 20 pages for the main report, excluding cover, contents, AI Use Statement, Executive Summary and appendices), whether the letter to the Mayor is required and whether it counts toward the page limit, the due date and format (last time a Google Doc), the AI Use Statement, and any added question (last time a "Teacher extension"). Record the answers in `docs/DECISIONS.md`.

**Rule 1 carries over unchanged:** nobody, human or AI, looks at past solutions, judges' commentary, papers, blogs or videos about the 2016 problems. Web searches are about the subject (for example, triathlon wave starts, race-course capacity, road-closure practice, athletes' speeds), never about the contest or this problem. Last time a session searched with the contest's name before reading the rules, and the results listed published papers; nothing was opened, but it had to be reported. Put Rule 1 in `CLAUDE.md` before the first session starts.

# 3. What worked (keep doing it)

1. **One shared record on `main`.** `TASKS.md` (claim before starting), `LOG.md` (append-only), `ASSUMPTIONS.md` and `DECISIONS.md` let five or more sessions work without stepping on each other. A new session could read the state of the project in a few minutes.
2. **Humans decide, agents propose.** Every modeling choice was recorded with the team member's name, date and quote. This made the AI Use Statement easy to write and true.
3. **A written plan in three parts** (objective, optimization, analysis) before the final code. Once it existed, the code was written and run in one day.
4. **Every number justified.** Each constant had a source, a derivation or an "unverified" label. Section 2 of the paper could cite real evidence (e.g. 380 runs from seven master plans for the width assumption).
5. **Everything readable without running code:** Markdown, CSV and PNG outputs, captions, variable tables, a figure index. The repository could be linked from the paper.
6. **Robustness built in.** Running 20 weightings and taking the medoid answered "you chose the weights" before anyone asked.
7. **Honest weaknesses.** Failed checks were reported, not hidden; graders read this as understanding.
8. **Checking numbers against result files** caught a wrong main-slope length before submission.
9. **A paper build script** (`paper/build_paper.py`) turned section files into one `.md`, `.docx` and `.pdf`, so formatting changes were one command.

# 4. What went wrong (and what to do instead)

| # | What happened | Cost | Do instead |
|---|---|---|---|
| 1 | **Two full models were built on day 1, before the team agreed what the model was.** Both were later deleted from `main`. | About two days of work thrown away | Days 1–2 are for the problem, data and plan. Code only to explore the data until the plan's Part 1 is agreed. |
| 2 | **The real model was coded, run and written up on one day.** 162 of the project's 253 commits are dated December 12, two days before the deadline. | No time for sensitivity checks, reruns or review; the paper was restarted from an outline that same day | Have a crude end-to-end version (data in, answer out, one figure) by the middle of the project, then improve it. Freeze the model two days before the due date. |
| 3 | **Decisions changed repeatedly.** Trail width was decided three times in two days; the beginner-access rule four times in one day. | Plan, code and paper had to be rewritten each time | Before deciding, ask for the options with consequences in one message; decide once; change a decision only with a stated reason. |
| 4 | **Names and numbers changed late.** Rules renumbered 1–10 → 1–9, appendices relettered, "Problem Part 4" renamed "Teacher extension", A-numbers moved between files. | Stale file names and references in the repository and paper | Fix naming in a style guide on day 1 (Section 8). Rename everything in one commit, then grep for the old names. |
| 5 | **The final map met a stated requirement only at the edge.** The chosen map's mix was exactly 5 points off target, so its mix score was 0, while most other maps were closer. | The paper's main answer was weakest on the problem's own explicit criterion | The rule that picks the final answer must favor the stated requirements: e.g. choose among candidates that meet each requirement with margin. Check the final answer against each requirement before writing it up. |
| 6 | **A question was answered in a different form than asked.** "Rank your ski area" got three category ranks and no overall rank. | Graders may count the question as partly answered | Answer each question in its own words first (a rank if asked to rank), then add nuance. If you refuse a form, say why in the paper. |
| 7 | **A model term did nothing.** The main-slope-length term took the same value on 17 of 20 maps. | A term to explain and defend that did not affect the result | After the first full run, check each term's range across results. Drop or fix a term that barely varies. |
| 8 | **Edits after the last check introduced errors.** Final edits in the Google Doc replaced "Dijkstra's algorithm" with "brute force search" (wrong), added a sentence contradicting Section 7, and left references to cut text ("Section 7.3", "10th to 14th"). | Avoidable errors in the submitted paper | Freeze the text before the final check. Any later edit, in any copy, gets the consistency check (Section 10) again. When cutting text, search the paper for everything that pointed to it. |
| 9 | **A "can it accommodate" question was judged against our own threshold**, not against expected demand. | The conclusion rests on a cutoff we chose | When a question asks "adequately", define adequate from an outside fact (demand, a standard, a regulation) and cite it. |
| 10 | **Page count was checked in the wrong renderer.** The PDF build gave 18 pages; Google Docs gave 20+. The PDF uploaded to Google Docs broke equations and tables. | A day of formatting fixes | Upload the `.docx`, never the PDF. Measure the page count in Google Docs itself (export it to PDF) early, not at the end. |
| 11 | **An agent branch kept unmerged work** (11 commits, "WIP, do not merge") that nobody resolved. Agents cannot delete branches or push tags. | Clutter, and work at risk of loss | WIP never sits on a branch for more than a day: merge it (into an `experiments/` folder if needed) or record that it is abandoned. A human deletes merged branches at the end of each day. |
| 12 | **Assumption numbers collided** (A70–A72 on `main`, A70–A78 on a branch). | Renumbering | Reserve a number range on `main` when claiming a task that will add entries. |
| 13 | **The repository was private when the paper linked to it.** | Readers following the link get a 404 | Decide on day 1 whether the repository will be linked; if so, plan to make it public or invite the teacher. |
| 14 | **A provided attachment (the brochure) was never added.** | Information the problem gave us was unused | Add every attachment on day 1. |

# 5. Timeline for a one-week project

Adapt the days to the real due date. Each phase ends with a **gate**: a check a human signs off in `DECISIONS.md` before the next phase starts.

| Days | Phase | Output | Gate |
|---|---|---|---|
| 1 | Setup and reading | Repository (Section 6); `PROBLEM.md` verbatim; attachments as CSV; course rules confirmed; style guide | Everyone has read the problem; course rules recorded |
| 1–2 | Plan | `docs/plan/`: what each question needs, the simplest model for each, its variables, constants and assumptions; a **requirements table** (each requirement → how the model meets it → where the paper shows it) | Team approves the plan; open questions listed |
| 2–3 | First end-to-end version | Crude model that produces an answer to every question, with one figure each | Runs in minutes; answers are in the right units and order of magnitude |
| 3–5 | Improve and analyze | Better model, sensitivity checks, analysis of results, ranking or recommendation | Model frozen (end of day 5 at the latest) |
| 3–6 | Paper | Outline on day 3; sections written as their part of the model freezes; letter and summary last | Full draft by end of day 6 |
| 6–7 | Review and format | Consistency check, page count in Google Docs, letter and summary, final read by every team member | Text frozen; submitted |

# 6. Repository setup (day 1)

Create these before the first working session:

```
CLAUDE.md / AGENTS.md   rules for AI agents (copy this project's, update the problem, add Section 8's style guide)
README.md               for outside readers: what the project is, start with the paper, folder guide
docs/PROBLEM.md         the problem, verbatim, plus any teacher additions, labeled as such
docs/TASKS.md           task board: Open / Claimed / Done / Open questions
docs/LOG.md             append-only log
docs/ASSUMPTIONS.md     claims about the world, numbered, justified
docs/DECISIONS.md       human decisions, dated, with who decided
docs/plan/              the plan, one file per part
data/                   CSV with a README per folder (columns, units, source)
models/                 one folder per model, README with how to run
figures/                one folder per model, README index (what, made by, used in)
paper/                  one Markdown file per section, outline, build script, README
```

Also on day 1: set `main` as the default branch; decide whether the repository will be public; give every human a way to merge and delete branches (agents cannot).

# 7. Working with the AI sessions

1. **One task per session, one claim, one merge.** Claim on `main` first; work on the session's branch; merge into `main` when the task is done, not at the end of the session; log it.
2. **Give each session a short brief:** the task, the files it may change, the decision it needs from you, and what done looks like. Long sessions drift; start a new one for a new task.
3. **Ask for options, not changes,** on any modeling choice: "list the options with their effect on the results, then wait". Decide, then say "record it and make the change".
4. **Record decisions immediately** in `DECISIONS.md` with your name, the date and your words. A decision not recorded will be undone by the next session.
5. **One owner per file family** at a time (e.g. one session edits `paper/`, another `models/`). Two sessions editing the same section cause conflicts and contradictions.
6. **Keep runs short:** at most about 10 minutes and 4 processes per run, so results can be checked the same day.
7. **Read the output.** Every result an AI produces is checked by a person against the result files before it goes into the paper. Record one example of a caught error for the AI Use Statement as it happens.
8. **Track AI citations as you go:** when Claude proposes a method the team uses, or code produces a figure or table, note it in the log so the paper's citations and AI Use Statement are quick to write.
9. **No unmerged work overnight.** At the end of each day, a human checks the branch list: merged branches are deleted; anything else is merged or explicitly abandoned in the log.

# 8. Modeling and writing standards

**Model**

- Start from the requirements table: every variable, term and constant serves a named requirement or decision. If it doesn't, leave it out.
- Prefer the simplest method that answers the question; add complexity only after the simple one demonstrably fails, and record how it failed.
- Every constant: a source, a derivation, data in the repository, or an **unverified** label with a sensitivity check.
- After every full run, check: units and orders of magnitude; each requirement met with margin; each objective term actually varies; the result stable to the uncertain choices.
- The rule that selects the final answer must not trade away an explicit requirement for an internal criterion.

**Paper (style guide to put in `CLAUDE.md` on day 1)**

- Reader knows basic math: define every term before using it.
- Call the questions "Problem Part 1, 2, ..." with Arabic numerals; name any teacher addition once and use that name everywhere.
- Equations in LaTeX with every variable defined and its units; each section that uses variables ends with a variable table.
- Tables and figures numbered by section (Table 4.1); every figure has a caption saying what it shows and how it was made.
- APA citations, including the AI tool ("Anthropic. (2026). *Claude* [Large language model]").
- Percentages as $25\%$; differences of percentages in "percentage points".
- Plain, conversational sentences; no filler.
- Answer each question first, in its own terms, then explain. The summary and the letter state the answers with numbers.
- Weaknesses section: real weaknesses, each with a possible improvement.
- Font, size and margins decided on day 1 (last time: Times New Roman 11 pt, 1 inch margins).

# 9. The paper pipeline

1. Write one Markdown file per section in `paper/`, following `paper/outline.md`.
2. Build with one command into `.md`, `.docx` and `.pdf` (reuse `paper/build_paper.py` from this project; it already formats the `.docx` for Google Docs: table borders, black headings, spacing, cover).
3. Upload the `.docx` to Google Drive with File > Open > Upload (converted to a Google Doc). **Never upload the PDF**: Google's PDF conversion turns math into unreadable characters, merges lines and splits tables.
4. Measure the page count in the Google Doc (File > Download > PDF) on the first full draft, then after every large change.
5. Decide where final edits happen. Either edit only the Markdown and re-upload, or, once the paper moves to the Google Doc, edit only there and stop editing the Markdown. Don't edit both. Last time the Google Doc got late edits the repository never saw, and the repository copy had to be labeled outdated.
6. Insert the table of contents with Google Docs' Insert > Table of contents so it has page numbers.

# 10. Final-day checklist

**Requirements**

- [ ] Every problem part is answered in its own terms, with numbers, in the body, the summary and the letter.
- [ ] Every explicit requirement is met by the final answer, with margin, and the paper says where (Section 2's requirements table, row by row: divisions, wave schedule, road closure under 5.5 hours, congestion measure, distance options, letter).
- [ ] Any "adequate", "best" or "minimum" claim is measured against a stated, cited standard.

**Consistency (run after any edit, in any copy)**

- [ ] Every "Section N", "Table N", "Figure N" and "Appendix X" reference points to something that exists.
- [ ] Every reference in the list is cited, and every citation is in the list.
- [ ] Every variable in a variable table appears in its section, and every symbol used is in a table.
- [ ] Every number in the paper matches the result files; numbers repeated in the summary, body and conclusion agree.
- [ ] Method descriptions match the code (e.g. the name of the algorithm actually used).
- [ ] No sentence contradicts another section; search for anything a cut passage used to support.

**Format**

- [ ] Page count measured in Google Docs, within the limit, with margin.
- [ ] Lists, equations, tables and figures render in the Google Doc (no merged bullets, no broken symbols).
- [ ] Cover, table of contents with page numbers, AI Use Statement, summary, and the two-page letter to the Mayor with the race-day schedule as its second page, as required.
- [ ] Repository link works for the reader (public or shared), and the repository's README points to the paper.

**After submission**

- [ ] Copy the submitted text back into the repository, or label the repository copy as not final.
- [ ] Merge or archive every branch; delete merged branches.
- [ ] Add a short "lessons" entry to `docs/LOG.md`.
