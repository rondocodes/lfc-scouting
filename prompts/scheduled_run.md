# Scheduled run prompt (paste into the scheduled task)

Run the LFC January scouting pipeline end to end. Use the `lfc-scouting` skill if it is
available; otherwise follow the prompts in this repo.

1. Clone or pull the repo. Read the approved board brief from `config/brief.yaml`
   (and from memory). If `approved` is not true, stop and notify the owner.
2. Follow, in order: `prompts/01_collect_data.md`, `02_model.md`, `04_feasibility.md`,
   `05_intel.md`, `06_report.md`. Skip `03_backtest.md` unless features or weights changed
   since the last approved back-test.
3. Never change the brief, role profiles or weights during an unattended run.
4. If a source is blocked or a check fails, finish what you can and write the problem
   in the report's Issues section. Do not guess missing data.
5. Notify the owner with the five-line summary and the report path.
