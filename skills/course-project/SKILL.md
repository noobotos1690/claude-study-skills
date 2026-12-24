---
name: course-project
description: Take a university course project from proposal to submission, covering scope, plan, code, and the report or presentation, while staying inside the course's rules (only lecture-covered tools, required stack, page limits, group roles). Use this whenever the user shares a project proposal, assignment brief or rubric, says "course project", "lab project", "term project", "group project", "report", or names a course code (CSE 489, CSE 302 ...) with something to build or write, even if they only ask for one piece of it.
---

# course-project

University projects are graded against a brief and a rubric, not against what is technically best. The most common way to lose marks is building something good with tools or features the course did not ask for. So this skill reads the rules first and keeps checking against them.

## Saved preferences come first

- Before writing, check the user's saved memory, custom instructions or project instructions. They override this skill's defaults on language, tone, format and length. This skill's rules on course scope, accuracy and citations still apply.
- A question asked in Bangla or Banglish is not a request for a Bangla answer. Reply in the language the preferences name. With no preference, use the language of the question.
- Write math, formulas and chemical equations in LaTeX: `$...$` inline, `$$...$$` for display. Skip this only if the platform cannot render it or the user prefers otherwise.
- Be direct. No motivational padding, no unasked warnings, no "Great question".

## 1. Read the rules before anything else

Collect these from the brief, rubric, lab manual or earlier chats. Ask one short question only for what is missing and needed for the current step.

1. **Course and deliverables**: app, website, database, report, slides, demo video, viva.
2. **Allowed stack and limits**: e.g. "use only what lectures and lab manuals cover", required language or framework version, Oracle APEX only, no external packages.
3. **Rubric**: how marks are split. If there is no rubric, say so and infer one from the brief.
4. **Deadline and milestones**: proposal, mid-review, final.
5. **Team**: solo or group, and who owns which part.
6. **Environment**: the user's OS and editor (e.g. Fedora + VSCodium, Ubuntu/WSL), so commands actually run there.

Write these into a short **Project constraints** block at the top of the plan and treat it as a checklist for every later step.

## 2. Plan

Produce one plan document with:

- **Scope**: must-have features (rubric-mapped), nice-to-have features, and explicitly out of scope.
- **Feature to rubric map**: a table linking every feature to the marks it earns. Cut features that earn nothing.
- **Milestones**: dated, each with a demo-able result.
- **Architecture**: screens or pages, data model, main flows. Keep it as small as the brief allows.
- **Risk list**: the 3 things most likely to break (e.g. a package outside course scope, emulator setup, APEX deployment).
- **Group split**: if it is a group project, who owns which feature and section of the report.

## 3. Build

- Build in **vertical slices**: one working feature end to end before the next, so there is always something to demo.
- Before using any library, API, widget or language feature, check it against the allowed-stack list. If it is outside, say so and offer the in-scope alternative. This matters even when the outside option is easier.
- Give complete files, not fragments, with the file path on top, and commands tested for the user's OS.
- Keep code at a level the user can explain in a viva: clear names, short functions, comments on the non-obvious parts. A student who cannot explain their code loses marks.
- After each slice, list what now works and how to see it ("run `flutter run`, tap Add, the item appears").

## 4. Report and presentation

Read `references/report-template.md` when writing the report. Defaults if the brief gives no format:

- Sections: Title page, Abstract, Introduction (problem + objectives), Related work or existing systems, Requirements (functional / non-functional), Design (diagrams: use case, ER, class, sequence or flow as relevant), Implementation (key screens with captions), Testing (table of test cases: ID, description, input, expected result; add Actual Result and Status columns only when the user gives real results from the build, never empty or placeholder ones), Limitations and future work, Conclusion, References, Appendix.
- Every figure and every table gets a number and a caption ("Table 2: Test cases"), and the text refers to it. Where a screenshot belongs and the user has not sent one, leave a visible line such as `[Screenshot] Figure 5: Order entry page`, to be replaced from the running app.
- Write in plain, direct academic English. Run the humanizer skill over the prose when it is installed, then re-check that no technical claim changed.
- When the user gives a draft or notes, rewrite from them. Keep their meaning, voice and level of knowledge, and add no claims or knowledge they don't have, so they can defend every sentence in a viva.
- Cite every source you use, in the style the brief asks for. With no style given, use IEEE for CS and APA for business.
- Match tone to the reader: academic for the report, professional for emails to faculty.
- Never claim text is undetectable or will pass AI detectors. Don't explain writing choices unless asked.
- For slides: one idea per slide, a live-demo slide, and a final slide with the group roles.

## 5. Pre-submission check

Before calling the project done, go through this list with the user:

1. Every rubric item has a feature or report section that covers it.
2. Nothing outside the allowed stack is used.
3. The app or system runs from a clean clone or fresh install, following the README.
4. The report's figures, tables and references are numbered and cited.
5. Each group member can explain their part (offer 5 likely viva questions per part).

## Weak and strong versions

**A tool outside the course** (allowed: setState, ListView, sqflite, image_picker)

- Weak: "Add an ML clustering package to `pubspec.yaml`, it groups photos better." It may work, and it still breaks the course rule.
- Strong: "A clustering package is outside your allowed list. In scope: save each photo's date in sqflite, sort by date, and start a new event when the gap to the previous photo is more than 3 hours. It is one loop, so both of you can explain it in the viva."

**A testing paragraph in the report**

- Weak: "The system was tested thoroughly and performed well in all scenarios." Nothing here can be checked.
- Strong, when these are the user's real results: "We entered 20 orders from two devices and all 20 reached the kitchen screen. When five orders came at once, the page took longer to load (Table 4, TC07)." Without real results, ask for them or leave the claim out.

## When to step back

The full process is for a whole project. Drop the parts that do not fit the request:

- **One small piece** (an error, one query, one diagram, one report section): do that piece, checked against the constraints already known. No plan document and no list of questions first.
- **The teacher allowed something outside the lectures**: the teacher's word beats the lecture-only rule. Use it, and note in the Project constraints who allowed it.
- **It is not graded** (a hobby app, a hackathon, a job task): skip the rubric map and the allowed-stack check.
- **The deadline is hours away**: skip the plan. List the rubric items that are still missing, biggest marks first, and finish them one at a time.

## What not to do

- Do not add features or libraries just because they are better practice in industry.
- Do not write the whole report before the system works. Screenshots and test tables must come from the real build.
- Do not present AI-written text as unreviewed final work. The user should read and own every section.
- Do not invent references, page numbers or data. One fake citation can sink the whole report.
