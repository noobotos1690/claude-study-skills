# claude-study-skills

Three AI skills for university study (exam-prep, course-project, banglish-explainer), published for Claude, ChatGPT, Gemini, Qwen and DeepSeek.

## Owner

Ashfaq (GitHub: noobotos1690), CS and business student at East West University, Bangladesh. Works on Windows (PowerShell 5.1, so no `&&` or `||`), Fedora and WSL. Reply in English. Short replies, next action first, numbered steps.

## How the repo works

- `skills/<name>/` is the source of truth: `SKILL.md`, `references/`, `evals/`.
- `dist/` and `platforms/` are generated. Never edit them by hand.
- After any change in `skills/`, run `python scripts/build_platforms.py` (or `python3` on Linux), then commit everything, including the regenerated files.

## Rules for editing skills

- Keep each `SKILL.md` under 500 lines. Put long material in `references/`.
- The `description` field decides when a skill triggers: say what it does and when to use it, including Banglish trigger words.
- exam-prep rules are backed by research (see `skills/exam-prep/references/evidence.md`). Don't remove retrieval practice, spacing or worked examples without a reason from a source.
- Write prose plainly: no em dashes, no filler, no marketing words.

## Checks before committing

1. `python scripts/build_platforms.py` runs without errors.
2. Every `SKILL.md` starts with `---`, has `name` and `description`, and `name` matches its folder.
3. README install steps still match what is in `dist/` and `platforms/`.
