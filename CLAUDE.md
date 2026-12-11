# claude-study-skills

Four AI skills for university study (exam-prep, course-project, banglish-explainer, academic-humanizer), published for Claude, ChatGPT, Gemini, Qwen and DeepSeek.

## Owner

Ashfaq, goes by Abir (GitHub: noobotos1690), CS and business student at East West University, Bangladesh. Works on Windows (PowerShell 5.1, so no `&&` or `||`), Fedora and WSL. Short replies, next action first, numbered steps.

How to reply:

- Always in English, even when Abir writes in Bangla or Banglish.
- Direct and factual. No sugarcoating, hedging, moralizing or unasked safety warnings.
- Write like a person: plain words, varied sentence length, few headings, no "Furthermore", "Moreover" or "In conclusion".
- Math and chemistry in LaTeX inside `$...$`.
- When rewriting Abir's text, keep the original meaning, voice and level of knowledge. Don't explain writing choices unless asked.
- Never claim text is undetectable or will pass AI detectors.

## How the repo works

- `skills/<name>/` is the source of truth: `SKILL.md`, `references/`, `evals/`, and `scripts/` when a skill needs code (academic-humanizer).
- Script packages are in `requirements.txt`. `build_platforms.py` itself needs only the standard library.
- `dist/` and `platforms/` are generated. Never edit them by hand.
- After any change in `skills/`, run `python scripts/build_platforms.py` (or `python3` on Linux), then commit everything, including the regenerated files.

## Rules for editing skills

- Keep each `SKILL.md` under 500 lines. Put long material in `references/`.
- The `description` field decides when a skill triggers: say what it does and when to use it, including Banglish trigger words.
- exam-prep rules are backed by research (see `skills/exam-prep/references/evidence.md`). Don't remove retrieval practice, spacing or worked examples without a reason from a source.
- academic-humanizer must never promise a detector score, add evasion tricks (hidden characters, look-alike letters, deliberate typos) or fake metadata (a wrong app name, backdated dates, removed C2PA marks).
- Write prose plainly: no em dashes, no filler, no marketing words.

## Checks before committing

1. `python scripts/build_platforms.py` runs without errors.
2. Every `SKILL.md` starts with `---`, has `name` and `description`, and `name` matches its folder.
3. README install steps still match what is in `dist/` and `platforms/`.
4. If you changed academic-humanizer scripts, both self-tests pass: `python skills/academic-humanizer/scripts/check_text.py --self-test` and `python skills/academic-humanizer/scripts/clean_metadata.py --self-test`.
