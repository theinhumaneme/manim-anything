# Worker brief template (supervisor → workhorse)

The supervisor fills this in for every workhorse job. The worker knows only what the brief says, plus its
standing rules in `docs/worker-rules.md`. Aim to get it right the first time: every decision made, every file
named, every "don't" stated. A vague brief costs a second attempt.

Launch the worker on the workhorse model for your vendor (AGENTS.md, "Supervisor and workhorse models"). In Claude Code:
`Agent(subagent_type="project-worker", …)` (`.claude/agents/project-worker.md`, model: sonnet). With any other agent, start
the worker with: "Follow `docs/worker-rules.md` as your standing rules." and paste the brief.

---

## Before writing the brief (supervisor)

- [ ] The user's decisions are collected (AGENTS.md, "Before you start"): outputs, audience, length, language, 1080p, examples.
- [ ] Check for existing work: `CATALOG.md`, `ls projects/`, `PROGRESS.md`.
- [ ] For maths, algorithms or facts: solve or source it yourself first, and give the worker the result (for example `dev/<job>/solutions.md`). Workers build. They don't decide what is true.
- [ ] **Write `dev/<slug>-facts.md` for every project, not only algorithms**: each number and count, each tool/API/IDE behaviour, each
  claim taken from a source, with its URL. Over 28 projects the only factual errors workers made were in projects without one
  (LEARNINGS "Round 4").
- [ ] Pick the analogy and the running example yourself, checked against `CATALOG.md` "Already taken". Don't leave the choice
  to the worker: one worker reused a near-copy of Singleton's whiteboard because the brief suggested it.
- [ ] Projects in one series built by parallel jobs: write the **series conventions** once and paste them into every sibling brief.
- [ ] Check the gpu lock and other running jobs (`cat /tmp/manim-anything-lock-gpu/*`; your agent's list of running jobs).

## The brief (copy, fill in, delete nothing)

```
You are project job <ID> (workhorse; supervisor: <model>). Your standing rules are in docs/worker-rules.md.
Read them first, then AGENTS.md, PROGRESS.md, CATALOG.md, docs/style.md and LEARNINGS.md.

GOAL
Build <slug(s)>, in this order, to 480p (Checkpoint 2). <One sentence on what the video explains and for whom.>

STARTING POINT
- <fresh | resume from projects/<slug>/progress.md: what is done, what is next>
- Source of truth for content: <file(s)>. <Approved script: yes/no; may change: only wording for voice/ASR failures>

USER DECISIONS (final; don't ask again)
- Outputs: <video | video + article (projects/<slug>/article.md)>
- Audience: <…>; length: <~N min, ≈ N×154×0.93 narration words>; language: <Java|Python|pseudocode, lexer>
- Narrator: aiden; resolution: 4K only (supervisor exports)  <or: plus 1080p>
- Examples and analogies required: <…>   Must-cover points: <…, e.g. best practices + common pitfalls, each with its own scene>

CONTENT NOTES (the supervisor's decisions)
- Facts file: dev/<slug>-facts.md. Every claim, number and API behaviour in the script must come from it. If you need a claim
  it doesn't hold, fetch a source and add it to research.md, or leave the claim out. Never write one from memory.
- Analogy: <named>; running example: <named>. Story shape per scene: <list, or "follow the house shape in CATALOG.md / docs/style.md">
- Exact values, code or example data that must appear: <…>
- Known traps for this topic: <e.g. MathTex isn't seen by the overlap tools; ASR-fragile terms "log m", "S sub i">

SERIES CONVENTIONS (only when sibling projects are built in parallel; identical text in every sibling brief)
- Shared example classes and names: <…>; library versions: <…>; assert style: <e.g. doubles always with delta 0.001>
- Vocabulary: <one term per concept>; cross-references to siblings: plain text until they publish

LENGTH
- Target <N> min = <W1>–<W2> narration words (7.5–8.5 min ≈ 1,150–1,250). Put the `tools/script.py check` word count in
  progress.md **before** any voice work; if it's under W1, add clips now, not after the voice run.

LAYOUT GUARDS (workhorse models miss these by eye; assert them in code)
- Every row, stack, chip group and right-hand panel: `assert m.get_right()[0] < config.frame_width/2 - 0.4` and
  `m.get_bottom()[1] > -config.frame_height/2 + 0.6`; nothing within 0.4 of the corner mark.
- Recaps: the vertical stack (LEARNINGS "Round 4"), not `step_chain` + `fitw`. Code operators outside CodeBlock: no-ligature MarkupText.
- Catchphrase clips: zero OVERRUN. Other clips: ≤ 1.5 s. These are limits, not judgment calls.

DO
- <specific steps the supervisor wants beyond the standard checklist>
- Verification for this job: <trace script path and what it must print; values to cross-check>

DON'T
- <topic-specific don'ts, e.g. "don't add a Dijkstra trace", "don't use the word translator for the reduction">
- (all standing don'ts apply: no shared-file edits, no commits or installs, no renders above 480p, nothing outside the locks)

PARALLEL CONTEXT
- Other jobs running: <IDs and slugs>; they share the gpu and diagrams locks.

CHECKPOINTS
- Checkpoint 1 (voice) and Checkpoint 2 (480p) as in the standing rules. <Add one here if the supervisor wants to see
  the script before the voice work: "STOP after the script check and report", only if the user didn't pre-approve.>

REPORT
Use the standing format (docs/worker-rules.md §5).
```

## Supervisor review at each checkpoint

- **Script** (if it was a checkpoint): read every narration line for correctness. Check every number against the trace or solutions, the analogy fit, the length estimate, and that the must-cover points are each in their own scene.
- **Checkpoint 1:** read each narration change and confirm it keeps the meaning.
- **Checkpoint 2:**
  - Open several contact sheets and transition stills yourself, especially the scenes with maths, code or dense diagrams.
  - Re-run `check-overlaps` and `check-readability` (should be 0).
  - Crop the page screenshots and check the diagrams.
  - Spot-check the parity of code blocks with `diff`.
- **Where the workhorse's checks miss things** (Round 4 scorecard): open **every** sheet and look at the right edge, the bottom-right corner,
  catchphrase timing (`grep -h OVERRUN media/<slug>/log_*.txt`), code chips with operators, and leader lines near code. Check that the
  sheets are newer than the last render (`ls -lt`), and read every narration line against the facts file.
- **Fixes:** send them in **one** message with exact file, scene and value, never "tidy it up". Send them as soon as the review is
  done; a running worker receives them mid-task.
- **Then the parent's tasks:**
  - `tools/export-all.sh <slug>` and `tools/check-master.py`;
  - poster check;
  - CATALOG.md and PROGRESS.md;
  - tell the user.

## Message templates (all worked in one round, in round 4)

**Fix message** (after a checkpoint review):
```
Checkpoint 2 review: **<slug A> is approved**<, and I'm exporting it in 4K now, so don't touch it>. **<slug B>** is
approved apart from <n> fix(es):

1. **<Scene>, clip <key>** (`<file>` around line <n>): <what is wrong, with the measured value, e.g. "right edge 7.27 vs frame 7.11">.
   - Fix: <exact new text / value / code block>.
   - <Edit the generator piece `<dev/…>` and re-run the assembler, if one exists.>
2. …

Then: re-render only <scenes> at 480p (`-ql`), re-stitch with `VOICE_DEBUG=1 PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l`,
confirm <`grep -h OVERRUN media/<slug>/log_<Scene>.txt` prints nothing | overlaps 0 and readability 0>, open the new <Scene>
sheet, and note "Supervisor fix applied: <short>" in progress.md. Send a 3-line report. No 4K.
```

**Pause message**: "PAUSE (user request). Finish only the command you're running now, and don't start another. Update progress.md
for each project so anyone can resume cold: the steps done, the exact next step and its command, and any gotchas. Hold no lock, and kill
the wait loops you started. Reply with a 3-line status and stop."

**Resume brief** (new worker on a paused project, about 1.7 k chars): the job ID and the standing rules; "Resume from the RESUME
section of `projects/<slug>/progress.md`; finish it, don't restart it"; what changed since the pause (fixes to fold in, locks and
other jobs); "No 4K"; the standard report.
