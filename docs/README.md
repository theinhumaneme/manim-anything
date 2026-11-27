# Documentation

Read in this order. The first group explains how the pipeline works, the second is reference material, and
the third is for working with agents.

## How it works

| Page | What it covers |
|---|---|
| [pipeline.md](pipeline.md) | Architecture end to end: the three venvs, `project.py`, every file in a project and who reads it, `render.sh` step by step, locks, resolutions, fresh clone to video |
| [writing.md](writing.md) | The writing engine's phases, the exact `script.md` format, every check `tools/script.py` runs, what `build` writes, length estimation, parity |
| [voice.md](voice.md) | Qwen3-TTS and Qwen3-ASR in depth: caching, takes, picking, scoring, the manifest, `NUMBERS`, the voice loop and guard, rewording, voice cloning, troubleshooting |
| [video.md](video.md) | Writing `video.py`: the header, `SCENES`, `VoiceScene` sync, theme constants, and the full API reference of `components.py` with examples |
| [style.md](style.md) | The visual house style ("annotated notes") and its hard rules |
| [quality.md](quality.md) | The 480p check loop: `VOICE_DEBUG`, the timeline QA tools, contact sheets, what no tool can see, trace checks |
| [export.md](export.md) | The final 4K export, re-stitching, `check-master`, captions, posters, encoding settings, 1080p copies, uploading |
| [articles.md](articles.md) | The optional Markdown article: format, Mermaid diagrams, parity with the video, publishing advice for any target |

## Reference

| Page | What it covers |
|---|---|
| [tools.md](tools.md) | A reference card for every script in `tools/`, plus `render.sh` and the two voice scripts |
| [configuration.md](configuration.md) | Every environment variable and constant, `manim.cfg`, `flake.nix`, `.envrc`, `requirements/*.txt` |
| [extending.md](extending.md) | Adding a visual, a QA rule, a code language, a voice or a resolution, and where to record the change |

## Working with agents

| Page | What it covers |
|---|---|
| [../AGENTS.md](../AGENTS.md) | Agent onboarding: models, setup, pipeline summary, hard rules, supervisor and workhorse roles, skills |
| [../CLAUDE.md](../CLAUDE.md) | Claude Code specifics |
| [worker-rules.md](worker-rules.md) | Standing rules, definition of done and report format for a workhorse agent |
| [brief-template.md](brief-template.md) | The supervisor's brief template, with fix, pause and resume message templates |

Project records at the repo root: `PROGRESS.md` (handover log), `CATALOG.md` (every project's choices and the
analogies already taken), `LEARNINGS.md` (every error hit and the fix that stuck).
