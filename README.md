# Claude study skills

Three Claude skills I use for university work at East West University (Bangladesh): one for exam prep, one for course projects, and one that explains things in Banglish.

| Skill | What it does | Try it with |
|---|---|---|
| [exam-prep](skills/exam-prep/SKILL.md) | Turns a syllabus or chapter list into a study pack with self-test questions, worked examples, mixed practice, a last-hour sheet and a spaced schedule. | `OS final in 3 days, scheduling + deadlock + paging, make a prep pack` |
| [course-project](skills/course-project/SKILL.md) | Takes a course project from proposal to submission and keeps it inside the course rules (allowed stack, rubric, deadlines). | `here's my CSE 489 proposal, make the plan` |
| [banglish-explainer](skills/banglish-explainer/SKILL.md) | Explains a topic in informal Banglish with everyday Bangladeshi analogies, keeping technical terms in English. | `deadlock ta bangla te bujhao` |

## Why these three

I looked back over a few months of my own chats. I kept asking for exam prep in the same format, for project plans and reports that had to follow course rules, and for easier Banglish versions of technical notes. Writing the same instructions every time was slow, so each of these is now a skill.

## What the skills are based on

exam-prep follows the learning-science research rather than my habits. Dunlosky et al. (2013) reviewed ten common study techniques and rated two as high utility: practice testing and distributed (spaced) practice. Rereading and highlighting, which most students rely on, scored low. A 2021 meta-analysis of the same ten techniques (Donoghue & Hattie, 242 studies) agreed. Interleaving helps too, with an average effect of about g = 0.42 in Brunmair & Richter (2019), but mostly for complex material where topics are easy to confuse. That is why the skill mixes practice for scheduling algorithms but not for vocabulary.

banglish-explainer draws on translanguaging research: classroom studies where bilingual students learned with both languages and understood more than with English-only teaching. Those studies are small and mostly at school level, so I treat the idea as promising, not proven. The skill keeps every technical term in English because the exam is in English.

course-project has no paper behind it. It comes from losing marks for using things the course didn't cover.

Full references are in each skill's `references/evidence.md`.

## Install

### Claude.ai (web, desktop, mobile)

1. Download a skill folder, or grab a `.skill` file from [Releases](../../releases) if there is one.
2. If it's a folder, zip it so `SKILL.md` sits at the top level.
3. Go to Settings → Capabilities → Skills and upload the zip.

### Claude Code

```bash
git clone https://github.com/noobotos1690/claude-study-skills.git
mkdir -p ~/.claude/skills
cp -r claude-study-skills/skills/* ~/.claude/skills/
```

Then ask for exam prep or a project plan in a normal prompt. The skill loads by itself when the request matches its description.

## Layout

```
skills/
  exam-prep/
    SKILL.md
    references/evidence.md
    evals/            test prompts with expected outcomes
  course-project/
    SKILL.md
    references/report-template.md
    evals/
  banglish-explainer/
    SKILL.md
    references/evidence.md
    evals/
```

The `evals/` folders use the test case layout from Anthropic's skill-creator. If you have Claude Code you can run them with `claude plugin eval .` from inside a skill folder.

## Contributing

Issues and pull requests are welcome, especially:

- exam formats I haven't covered (CA, board exams in other countries)
- analogies that land better for students outside Dhaka
- report templates from other universities

## License

MIT. See [LICENSE](LICENSE).
