## AI Use Statement

### AI tools used

- **Claude** (Anthropic), used through claude.ai and Claude Code. Several Claude sessions worked in the team's shared GitHub repository, each on a task the team assigned.
- No other AI tools were used.

### Nature and purpose of AI assistance

- **Mathematical modeling:** Claude proposed options for the model's structure, such as separating pass/fail rules from quality terms, the five quality terms, simulated annealing and the medoid. It wrote each option out with formulas and justification. The team chose among them.
- **Research:** Claude found public sources for the values the model needs: ski area master plans, the International Ski and Snowboard Federation's competition rules and ski area design guidance. It recorded each source and what was taken from it.
- **Data analysis:** Claude processed the U.S. Geological Survey elevation data and the property boundary into data files, and analyzed trail widths at seven resorts (Appendix A).
- **Coding:** Claude wrote the Python code for the data processing and the model, with comments and documented outputs.
- **Writing:** Claude drafted the paper sections from the team's plan, section by section, and formatted the equations, tables and APA citations.

### Evaluation and verification

- **Team decisions:** every modeling choice was made by a team member and recorded with their name and date. Claude explained each option in plain terms before any shared document was changed.
- **Suggestions modified or rejected:**
    - Claude's first full paper draft was rejected and rewritten one section at a time.
    - The list of assumptions was cut to five, and assumptions that were really modeling decisions were moved to where they are used.
    - Letting the optimization choose trail widths was rejected after a test run pushed widths to extremes. The team chose fixed corridors instead.
    - Claude's proposed check on beginner access was replaced by the effective color rule (Section 4.3).
    - Proposed constants were rounded to round numbers, and wording was simplified at the team's request.
- **Checking accuracy:** every outside fact must have a cited source. Values that could not be sourced are labeled **unverified** (Assumption 1 and the 50 m zone in Section 4.2). The elevation data was checked against the contours of the provided topographic map, and they matched to within 10 m.
- **No past solutions:** the team's repository rules forbid looking at published solutions to this contest problem. AI web searches were written about the underlying subject, never about the contest.
- **Team review:** we reviewed all AI output for this project and sent follow-up prompts about anything we did not understand or that was not well explained or justified. For example, the optimization procedure Claude first described relied only on simulated annealing (Section 5.6). We doubted that annealing alone would reliably produce a valid final map, so we added the repair and hill-climbing steps that follow it (Section 5.7).
