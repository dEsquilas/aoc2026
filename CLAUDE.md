# aoc2026 — rules

Dani solves Advent of Code himself. No spoilers.

## Don't spoil
- Never run the solutions (`python3 main.py`, `cargo run`, …) or any exploratory script, not even on `test.txt`. Run something only when Dani explicitly asks for that specific run.
- Never compute, guess or report answers from his input or test data.
- Never set or change the expected values in asserts, or any value he writes.
- Nothing that comes close to the solution unless he asks for it EXPLICITLY: no hints, no approaches, no "this won't work because…", no volunteered observations, and don't offer hints either.
- He'll use me to analyse patterns and such: answer exactly what he asks, nothing more. If he asks for yes/no, answer only yes/no.

## His code
- Implement only what he asks for, with targeted edits. Re-read the file first; never overwrite his file wholesale.
- When he asks a question ("qué he hecho mal", "qué está pasando"), answer in text only. No code edits in that turn, even if the fix is obvious; offer it and wait.

## New day
- Copy `tpl.py` to `dayNN/main.py` with `day_X` → `day_NN`, plus empty `test.txt` and `input.txt`. Don't run it.

## Commits
- Messages in the repo's own style: short English titles, no conventional-commit prefix, no body (`Day 08`, `Day 06 refactor`). Overrides the global rule.
- When he asks to commit/push, run `git commit` + `git push` directly. No agents, no commit skill.
