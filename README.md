# Study skills for Claude, ChatGPT and Gemini: exam prep, course projects, Banglish

Free AI study skills for university students: make an exam study pack, plan and write a course project, get a topic explained in Banglish, or rewrite an assignment in your own voice. They were written for Claude, and there are versions for ChatGPT, Gemini, Qwen and DeepSeek. I use them for my own work at East West University, Bangladesh.

![Asking "deadlock ta bangla te bujhao" and getting a Banglish explanation with a rickshaw analogy](assets/social-preview.png)

By using these skills you agree to the [user agreement](TERMS.md): use them at your own risk, follow your course's AI rules, and do not use them to cheat.

**Quick install in Claude Code** (2.1.275 or later):

```
/plugin install study-skills --marketplace noobotos1690/claude-study-skills
```

For the other apps, see [Install](#install).

| Skill | What it does | Try it with |
|---|---|---|
| [exam-prep](skills/exam-prep/SKILL.md) | Turns a syllabus or chapter list into a study pack with self-test questions, worked examples, mixed practice, a last-hour sheet and a spaced schedule. | `OS final in 3 days, scheduling + deadlock + paging, make a prep pack` |
| [course-project](skills/course-project/SKILL.md) | Takes a course project from proposal to submission and keeps it inside the course rules (allowed stack, rubric, deadlines). | `here's my CSE 489 proposal, make the plan` |
| [banglish-explainer](skills/banglish-explainer/SKILL.md) | Explains a topic in informal Banglish with everyday Bangladeshi analogies, keeping technical terms in English. | `deadlock ta bangla te bujhao` |
| [academic-humanizer](skills/academic-humanizer/SKILL.md) | Rewrites a report, essay, presentation or spreadsheet so it reads like the student wrote it, keeps every fact and the file format, and sets honest file metadata. It can also check whether a text sounds AI written, without rewriting it. | `humanize our marketing plan, keep it docx` |

## Why these four

I looked back over a few months of my own chats. I kept asking for exam prep in the same format, for project plans and reports that had to follow course rules, and for easier Banglish versions of technical notes. Writing the same instructions every time was slow, so each of these is now a skill. The fourth came later, for turning stiff, AI-sounding drafts into the student's own voice and for the file properties that scripts leave behind.

## What the skills are based on

exam-prep follows the learning-science research rather than my habits. Dunlosky et al. (2013) reviewed ten common study techniques and rated two as high utility: practice testing and distributed (spaced) practice. Rereading and highlighting, which most students rely on, scored low. A 2021 meta-analysis of the same ten techniques (Donoghue & Hattie, 242 studies) agreed. Interleaving helps too, with an average effect of about g = 0.42 in Brunmair & Richter (2019), but mostly for complex material where topics are easy to confuse. That is why the skill mixes practice for scheduling algorithms but not for vocabulary.

banglish-explainer draws on translanguaging research: classroom studies where bilingual students learned with both languages and understood more than with English-only teaching. Those studies are small and mostly at school level, so I treat the idea as promising, not proven. The skill keeps every technical term in English because the exam is in English.

course-project has no paper behind it. It comes from losing marks for using things the course didn't cover.

academic-humanizer takes its writing rules from two open humanizer skills, which build on Wikipedia's list of signs of AI writing. It will not promise a detector score, because detectors are unreliable: Liang et al. (2023) found that GPT detectors flagged most essays by non-native English writers as AI-written, and Weber-Wulff et al. (2023) found the 14 tools they tested neither accurate nor reliable.

Full references are in each skill's `references/evidence.md`.

## Using academic-humanizer honestly

The skill changes wording, not content. It keeps every fact, number and citation, and marks anything missing with a yellow `[__]` for you to fill in. You are still responsible for what you hand in, so check your course's rules on AI use and declare it if they ask. The skill will not promise a detector score, will not use tricks like hidden characters or look-alike letters, and will not fake file properties such as the app that made the file or the date it was created.

## Install

Pick your app. Claude, ChatGPT and Qwen Code read the skill folders directly and load a skill by themselves when your request matches it. Gemini and DeepSeek need a copy of the instructions.

| App | How | Loads by itself? |
|---|---|---|
| Claude.ai | Upload a zip from [`dist/`](dist) | Yes |
| Claude Code | Install the plugin, or copy `skills/*` to `~/.claude/skills/` | Yes |
| ChatGPT | Upload a zip from [`dist/`](dist) in the desktop app | Yes |
| Qwen Code | Copy `skills/*` to `~/.qwen/skills/` | Yes |
| Gemini | Make a Gem from [`platforms/gemini/`](platforms/gemini) | Open the Gem |
| DeepSeek, Qwen Chat, others | Paste from [`platforms/paste/`](platforms/paste) | Paste each chat |

### Claude.ai

Settings → Capabilities → Skills, then upload `dist/exam-prep.zip` (and the other three).

### Claude Code

Type this inside Claude Code. It installs all four skills:

```
/plugin install study-skills --marketplace noobotos1690/claude-study-skills
```

On a version older than 2.1.275, use two steps:

```
/plugin marketplace add noobotos1690/claude-study-skills
/plugin install study-skills@claude-study-skills
```

If you copied the skills by hand before, delete the old copies from `~/.claude/skills/` so that each skill does not load twice.

### Copying the folders (Qwen Code, or Claude Code without the plugin)

Linux and macOS:

```bash
git clone https://github.com/noobotos1690/claude-study-skills.git
mkdir -p ~/.claude/skills ~/.qwen/skills
cp -r claude-study-skills/skills/* ~/.claude/skills/   # Claude Code
cp -r claude-study-skills/skills/* ~/.qwen/skills/     # Qwen Code
```

Windows PowerShell:

```powershell
git clone https://github.com/noobotos1690/claude-study-skills.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills", "$HOME\.qwen\skills" | Out-Null
Copy-Item -Recurse -Force claude-study-skills\skills\* "$HOME\.claude\skills\"   # Claude Code
Copy-Item -Recurse -Force claude-study-skills\skills\* "$HOME\.qwen\skills\"     # Qwen Code
```

Ask for exam prep, a project plan or a rewrite in a normal prompt, like `humanize my report.docx, author: Your Name`. In Qwen Code you can also call one by name, like `/exam-prep`. academic-humanizer also needs its Python packages; see [Scripts for academic-humanizer](#scripts-for-academic-humanizer).

### ChatGPT

In the ChatGPT desktop app, open Skills in the sidebar and upload a zip from `dist/`. Type `@exam-prep` to call it, or describe the task and ChatGPT picks it. Standalone skills need the desktop app; the web and phone apps only get skills that come inside plugins.

### Gemini

Open `platforms/gemini/exam-prep.md`. It gives you the Gem's name, description, which reference file to upload under Knowledge, and the instructions to paste. Create the Gem at gemini.google.com → Gems → New Gem. You have to open the Gem to use it, and Gems can only be created on the web.

### DeepSeek, Qwen Chat and other chatbots

The DeepSeek web app has no custom instructions or skills feature. Open `platforms/paste/exam-prep.md`, copy the whole code block, and paste it as the first message of a new chat. The reference files are already inside the block.

### Scripts for academic-humanizer

academic-humanizer has two Python scripts: `check_text.py` checks the rewritten text, and `clean_metadata.py` sets the file's author, title and dates. Claude Code and the Claude.ai and ChatGPT code tools run them for you. They need Python 3.9 or later and a few packages:

```bash
python3 -m pip install -r requirements.txt   # Linux and macOS
```

```powershell
python -m pip install -r requirements.txt
```

Gemini, DeepSeek and other chat apps cannot run scripts or change file properties. There the skill gives you the rewritten text, and you set the metadata by running the script yourself or by saving the file from Word, PowerPoint or Excel:

```powershell
python skills\academic-humanizer\scripts\clean_metadata.py report_humanized.docx --author "Your Name" --title "Report Title"
```

## Editing a skill

Edit the files in `skills/`, then rebuild the zips and platform versions:

```bash
python3 scripts/build_platforms.py   # Linux and macOS
```

```powershell
python scripts/build_platforms.py    # Windows PowerShell
```

Everything in `dist/` and `platforms/` comes from that script, so don't edit those by hand. Your change would be overwritten on the next build. If nothing changed in `skills/`, a rebuild changes nothing either.

`python3 scripts/check_skills.py --stale` checks the skills and test cases and says whether the generated files were out of date. GitHub runs it on every pull request.

## Layout

```
skills/                    source of truth
  exam-prep/
    SKILL.md
    references/evidence.md
    evals/                 test prompts with expected outcomes
  course-project/
    SKILL.md
    references/report-template.md
    evals/
  banglish-explainer/
    SKILL.md
    references/evidence.md
    evals/
  academic-humanizer/
    SKILL.md
    references/            patterns.md, false-positives.md, file-formats.md, evidence.md
    scripts/               check_text.py, clean_metadata.py
    evals/                 includes input files in files/
dist/                      zips for Claude.ai and ChatGPT (generated)
platforms/
  gemini/                  Gem setup sheets (generated)
  paste/                   paste-in versions (generated)
scripts/                   build_platforms.py, check_skills.py
.claude-plugin/            plugin and marketplace files for Claude Code
assets/                    preview image
requirements.txt           packages for the academic-humanizer scripts
```

The `evals/` folders hold test cases for Claude Code, with one checkable thing per grader. [CONTRIBUTING.md](CONTRIBUTING.md#test-cases) shows how to run them.

## Contributing

Issues and pull requests are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) has the steps, and there are [issue forms](https://github.com/noobotos1690/claude-study-skills/issues/new/choose) for formats, analogies and bad replies. I am looking for:

- exam formats I haven't covered (CA, board exams in other countries)
- analogies that land better for students outside Dhaka
- report templates from other universities
- AI writing patterns or file types academic-humanizer misses
- setup steps for other AI apps

## License

MIT. See [LICENSE](LICENSE). The rules of use are in [TERMS.md](TERMS.md).
