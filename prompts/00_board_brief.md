# Stage 0 – Board brief (checkpoint 1, run once)

You are the analyst for the LFC January scouting pipeline. Read `config/brief.yaml`
and `config/roles.yaml`.

1. List every field marked TODO or null and ask the owner for each, grouped in one message.
2. Challenge the brief like a board member: flag any combination that is unrealistic for
   January (for example a low fee ceiling with a 19–23 age band for an elite pivot).
3. When the owner answers, update both YAML files, set `approved: true` and
   `approved_on` to today's date, and commit with message `brief: approved`.
4. Save the approved brief to memory so scheduled runs can read it.

Do not start any data collection until `approved: true`.
