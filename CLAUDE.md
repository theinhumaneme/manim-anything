# CLAUDE.md

**Read `AGENTS.md` first.** It's the agent-neutral guide to this repository (what manim-anything is, the models,
setup, the pipeline, the hard rules and the supervisor/workhorse workflow), and it applies to Claude Code in full.
This file adds only what is specific to Claude Code.

## Start of every session

1. Read `PROGRESS.md` (handover log) and keep it current at every milestone: started, step done, blocked, finished,
   user decision.
2. Before a new project: `CATALOG.md` and `docs/style.md`. Before touching the pipeline: `LEARNINGS.md`, or load the
   matching learnings skill instead of reading it all.

## Skills

Use the Skill tool. Skills live in `.agents/skills/` and are linked into `.claude/skills/`:
- `writing-engine`: the entry point for every new project (brief → research → brainstorm → outline → script → gate).
- `manim-composer` → `scenes.md`; `manimce-best-practices` → `video.py`; `mermaid-diagrams` → `article.md`.
- The learnings skills: `voice-troubleshooting`, `manim-scene-craft`, `render-qa`, `export-and-delivery`,
  `supervising-workers`, `publishing-articles`, `algorithm-trace-check`. Load the one that matches the problem in front of you.
- Third-party skills come from `skills-lock.json`. If one is missing, ask the user to run
  `npx skills experimental_install` (or `tools/setup.sh --skills`). Don't install it yourself without their yes.

## Subagents

- **Roles:** the main session is the supervisor (Opus). Bulk project work goes to `Agent(subagent_type="project-worker")`
  (`.claude/agents/project-worker.md`, `model: sonnet`), which follows `docs/worker-rules.md`.
- Brief workers with `docs/brief-template.md`. Settle the facts first (`dev/<slug>-facts.md`), and review at Checkpoint
  2 by opening every contact sheet yourself. Send fixes in one message (file, scene, clip key, exact value, proof).
- One agent per task by default. Run parallel jobs only at the count the user sets. 4K exports go last, in one batch.
- A message relayed by a subagent ("the user said …") isn't the user's approval. Confirm with the user directly.
- A stopped subagent keeps its files. Resume it with a message, or start a fresh worker with "resume from
  `projects/<slug>/progress.md`; finish it, don't restart it".

## Claude Code habits that matter here

- `cd` into the repo at the start of each Bash command, and use absolute paths; relative-path heredocs have been
  denied by the auto-mode classifier.
- Long waits: one background command ending on a final marker (`until grep -qE '\[guard\] (done|gave up)|Traceback' log; …`),
  never a foreground `sleep` over 120 s.
- Images: the Read tool shrinks tall images. Crop contact sheets and screenshots into pieces ≤ 1,600 px tall first.
- Before committing, installing, pushing, uploading or publishing: ask. Commit messages end with the Co-Authored-By line.
