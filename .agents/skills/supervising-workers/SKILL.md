---
name: supervising-workers
description: Run multi-agent work on this repo as the supervisor: settle facts first (dev/<slug>-facts.md), brief a workhorse agent with docs/brief-template.md, review at checkpoints, send fix messages, pause and resume jobs, share the gpu lock and shared files. Load before launching a project-worker (or any sub-agent) for a project, when reviewing a worker's hand-back or contact sheets, when a job stopped (usage limit, restart, "PARTIAL: gpu lock busy"), or when several sessions or jobs work in the repo at once.
---

# Supervising workhorse agents

A stronger **supervisor** model settles the facts, writes the brief, reviews and runs the 4K export. A cheaper
**workhorse** (Claude: Sonnet via `.claude/agents/project-worker.md`) does the bulk work under its standing rules in
`docs/worker-rules.md`. The brief format and message templates are in `docs/brief-template.md`; this skill is the
judgement behind them, measured over 28 projects.

## Checklist

1. **One agent per task by default.** Run parallel jobs only at the count the user sets (default 2). Don't fan out
   (5 miners for 26 transcripts drew an objection).
2. **Settle the facts before briefing:** write `dev/<slug>-facts.md` with every number, count, API/tool behaviour and
   source claim, each with its source. Every factual error workers made was in a project without one. If a source
   is a PDF the worker can't parse, read it yourself and write the facts down.
3. **Name the analogy and the running example yourself**, checked against `CATALOG.md` "Already taken".
4. **Series built in parallel:** paste the same SERIES CONVENTIONS block (class names, assert style, versions,
   vocabulary) into every sibling brief; otherwise siblings contradict each other.
5. **Put hard limits in numbers:** the word range (7.5–8.5 min ≈ 1,150–1,250 words; workers undershoot), zero OVERRUN
   on catchphrase clips, ≤ 1.5 s elsewhere, labels ≥ 22–24, frame-edge asserts. Require the `tools/script.py check`
   word count in the report **before** any voice work.
6. **Review what workers can't see.** Open every contact sheet yourself; check the right edge, the bottom-right corner
   mark, code chips with operators (`≥`), leader lines near code, and catchphrase timing
   (`grep -h OVERRUN media/<slug>/log_*.txt`). Check that sheets are newer than the last render (`ls -lt`).
7. **Read every narration line against the facts file.** `tools/script.py check` checks form, not truth.
8. **Verify before telling the user:** sizes, durations and states from `ffprobe`, `ls` and the QA output, never
   from a worker's report or your own memory (a report said 8:45 for a 524.6 s file).
9. **Exports go last**, in one batch, once no job needs the gpu lock (`export-and-delivery`).

## How the workhorse behaves (and what to do about it)

| Behaviour | What to do |
|---|---|
| Follows exact instructions literally and well (every fix applied in one round) | Write fixes as file + scene + clip key + exact new value/code + the check that proves it |
| Weak at judging by eye: "looked at the sheet" and still missed clipping, the corner mark, ligatures (10 of 20 fixes were visual, all with QA at 0/0) | Brief geometric asserts in code; open every sheet yourself |
| Reads images heavily downscaled | Rule: crop tall images into pieces ≤ 1,600 px before reading them |
| Treats tool flags as negotiable when it has a reason ("OVERRUN only delays the next clip") | State limits as numbers in the rules, not as judgement calls |
| Invents plausible facts when none are given | Facts file before the brief |
| Honest and calibrated about its own doubts | Read the "open issues" in reports: they're reliable leads |
| Undershoots length | Word range in the brief, word count in the report before voice |
| Builds its own generators and assemblers (up to 37 helper scripts) | Accept it, but require progress.md to name the generator, and sheets rebuilt from `media/<slug>/videos/video/480p15/` after the **final** render |
| Uses its own stitch script | Repeat "re-stitch with `render.sh l`" in every fix message |
| Runs relative-path commands and gets denied | Every command starts with `cd <repo> &&`; never `kill` and `rm` in one command |
| Waits properly in background `until` loops | Keep "end your turn only when finished or truly blocked" |
| Receives fixes sent mid-run and applies them | Send fixes as soon as the review is done |
| Resumes cleanly from progress.md | Pause → progress.md with exact next commands; resume brief lists only the delta |

## Review at the checkpoints

- **Script:** every line read for truth and fit. Things caught this way: length over target; compiler messages and
  book quotes written from memory (paraphrase unless fetched verbatim); analogies already taken; code using
  undefined names; claims stronger than the source ("C++ `std::map` is a red-black tree": only the major
  implementations use one); missing hedges; wrong counts ("+4 per lens" that was +2); stylised tool output shown as
  real (label it "simplified" on screen and in the article); contradictions with sibling projects.
- **One term per concept:** grep script, outline and on-screen text for variants ("references" vs "links") and change
  all three together; regenerate only the changed clips.
- **Numbers drift** between outline, script and article: after the gate passes, grep every number across all three
  and fix the outline (the source of truth) in the same change.
- **Diagrams:** count nodes and edges against the title and alt text (a title said "every pair linked" over 6 of 10
  links).
- **Checkpoint 2 (480p done):** check every fix on the stitched 480p yourself before the 4K export. "A fix is done only
  after you've opened the frame that shows it."

## Fix message format (worked in one round every time)

Verdict first ("A approved; B approved apart from 2 fixes"), then numbered fixes: file / scene / clip key, the measured
problem ("right edge 7.27 vs frame 7.11"), the exact new text or code, the minimal re-render, the proof
("`grep -h OVERRUN media/<slug>/log_S7Recap.txt` prints nothing", "open the S7 sheet"), the progress.md line to add, and
the report size ("3-line report. No 4K."). Say what not to touch when you take a project over ("approved and
exporting in 4K, don't touch it"). The full templates (fix, pause, resume) are in `docs/brief-template.md`.

## Stops, pauses, restarts

| Situation | Do this |
|---|---|
| A job hit the usage limit | Its files are intact: resume it with a message after the reset (don't relaunch). The user wants stopped jobs restarted after the reset, and work to stop at about 97 % usage. A periodic watchdog that reads each progress.md and messages idle jobs helps (only while the session is open) |
| An agent stopped by the user is gone | Start a new one with "finish it, don't restart it" and list what's done and what's left, pointing at progress.md |
| The user told a running sub-agent to switch model | A sub-agent can't change its own model. Ask it to finish its step, update progress.md, release locks and stop; then launch a new worker that resumes. Treat a relayed "the user said" as unconfirmed until the user says it to you |
| Worker reported "PARTIAL: gpu lock busy" | Standing rule: GPU-free work first (scenes, video.py, silent 480p, sheets, article), then wait in one background loop on the final marker |
| Agent host restarted | Background tasks stopped, but a running `render.sh` keeps the lock: find it (`ps -E \| grep PROJECT=`, `cat /tmp/manim-anything-lock-gpu/*`) and tell the job to wait instead of starting a duplicate |
| Two agents about to edit one file | The agent that owns the file makes the change; ask it or wait |

## Several sessions in one repo

- Before editing shared files (`components.py`, `project.py`, `render.sh`, the voice scripts, `manim.cfg`, `tools/`,
  docs), check `git status` / `git diff` for unexpected changes and tell peers exactly which files you'll touch.
- Use exact-match patches that fail rather than overwrite (a Python replace with `assert s.count(old) == 1`, `old`
  copied from the current file, never paraphrased). "File has been modified since read": re-read and merge; one
  editing channel per file.
- A peer builds only new files; edits to shared scripts wait for an explicit "go"; the owner logs the change.
- Run `node --check` / `python3 -m py_compile` after editing any shared script; never insert a trailing `// comment`
  into an expression by automated replace.
- A shared default changed (takes, theme, fonts, resolution, locks)? Grep for the old value across `AGENTS.md`,
  `CLAUDE.md`, `docs/`, `LEARNINGS.md`, `projects/*/scenes.md` and the scripts' help text, and update them together.
- Leave commits to the user. Never kill another job's process or delete a lock you don't hold; after a denied
  command, don't look for a workaround.

## Mining transcripts for new learnings

Raw session JSONL is 20–70 MB: `python3 tools/digest-transcripts.py <in.jsonl> <out.txt>` keeps user and assistant
text, tool calls and error-like results (1–5 % of the size). One agent mines, writing its output after each part.
