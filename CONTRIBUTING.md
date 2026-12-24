# Contributing

You do not need to write code to help. The most useful things to send are an exam format the skills do not know, an analogy that explains a topic better, or a reply that went wrong. [Open an issue](https://github.com/noobotos1690/claude-study-skills/issues/new/choose) and pick a form.

## Changing a skill

1. Fork the repository and edit files in `skills/` only. `dist/` and `platforms/` are generated.
2. Rebuild and check:

   ```bash
   python3 scripts/check_skills.py --stale
   ```

   On Windows, use `python` in place of `python3`. The first run after an edit reports the generated files as out of date and rebuilds them. Run it again and it should print `OK`.
3. If you changed the academic-humanizer scripts, run both self-tests:

   ```bash
   python3 -m pip install -r requirements.txt
   python3 skills/academic-humanizer/scripts/check_text.py --self-test
   python3 skills/academic-humanizer/scripts/clean_metadata.py --self-test
   ```

4. Commit everything, including `dist/` and `platforms/`, and open a pull request. GitHub runs the same checks.

If a pull request conflicts in `dist/` or `platforms/`, do not merge those files by hand. Resolve the conflicts in `skills/`, then rebuild.

## Rules for skill text

- Plain words, short sentences, no filler and no em dashes.
- Keep `SKILL.md` under 500 lines. Long material goes in `references/`.
- Do not put a colon followed by a space inside `description`. It breaks the YAML and the skill stops loading in some apps.
- A study method in exam-prep needs a source in `references/evidence.md`.
- academic-humanizer does not promise detector scores, use evasion tricks or fake file details. Changes that add those will be closed.
- No personal details, such as names, student IDs or real assignments from other people.

## Test cases

Each case is a folder in `skills/<skill>/evals/` with a `case.yaml`, a `prompt.md` and one file per check in `graders/`. Write one checkable thing per grader, so that a failure tells you what broke. "The answer is good" is not a check. "All four deadlock conditions are named" is.

Point each grader at what it should read. Use `focus: last_message` for a reply in the chat. When the skill writes a document, name the file in the prompt ("save it as pack.md") and use `focus: { source: file, path: pack.md }`. With `focus: trace` the judge sees only part of the session and can miss what is in a file.

Run the cases of exam-prep, course-project or banglish-explainer with Claude Code:

```bash
cd skills/exam-prep
claude plugin eval . --runs 1 --ablation none --allow-tools Write Edit --judge-model sonnet --scaffold
```

This uses your own Claude account and counts against its limits. Keep `--judge-model sonnet`: the smaller default judge failed long documents that were correct. A line saying that `Bash` is not granted is fine, because these three skills do not need it. `--scaffold` lets a case copy its input files, such as the photo of handwritten notes. The academic-humanizer cases need `Bash` in `--allow-tools` as well, on a machine where Claude Code's sandbox works.
