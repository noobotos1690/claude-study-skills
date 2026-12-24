---
name: exam-prep
description: Turn a syllabus, chapter list, lecture slides or past paper into an exam-ready study pack built on retrieval practice, spacing and worked examples, with an optional Banglish companion. Use this whenever the user is preparing for an exam, quiz, viva, midterm, final or lab final, says "exam prep", "study plan", "porbo", "revision", "suggestion", or lists chapters and a date, even if they never say "study pack".
---

# exam-prep

Build study material that makes the reader *recall* things, not just reread them. Rereading and highlighting feel productive but barely help on the test. Self-testing and spreading study over several days are the two techniques with the strongest evidence behind them (Dunlosky et al., 2013, see `references/evidence.md`). Everything below exists to put those two into practice.

## Saved preferences come first

- Before writing, check the user's saved memory, custom instructions or project instructions. They override this skill's defaults on language, tone, format and length. This skill's rules on accuracy and learning method (retrieval, spacing, worked examples) still apply.
- A question asked in Bangla or Banglish is not a request for a Bangla answer. Reply in the language the preferences name. With no preference, use the language of the question.
- Write math, formulas and chemical equations in LaTeX: `$...$` inline, `$$...$$` for display. Skip this only if the platform cannot render it or the user prefers otherwise.
- Be direct. No motivational padding, no unasked warnings, no "Great question".

## 1. Pin down the scope (ask only what is missing)

Before writing, you need four things. Take them from the message, attached files, or earlier chats. Ask one short question only for what is still missing.

1. **Course and topics**: chapters, lecture numbers, or the syllabus file.
2. **Exam date** (or "days left"). This decides the schedule.
3. **Exam format**: MCQ, short answer, written/essay, numerical, lab practical (Packet Tracer, bash, SQL, coding), viva.
4. **Depth wanted**: `quick` (one-night cram sheet), `standard` (default), or `deep` (full reference).

If the user attaches slides or a book chapter, build from that material and match its terms and notation. Teachers grade against their own slides.

If the user uploads **photos of handwritten notes**, transcribe them first. Keep the student's own terms and notation, since that is what they will write in the exam. Mark anything you cannot read as `[unclear: ...]`, with a short note of what is unreadable, instead of guessing. Ask about an unclear part only if it changes an answer.

## 2. Build the study pack

Write one markdown document (or a doc artifact if the session prefers that for documents). Use this structure:

```
# <Course>: <Topics> (exam: <date>)

## How to use this pack        ← 3 lines: schedule summary + "test yourself before reading answers"
## Part 1 of N: <topic>
   **Takeaway:** one sentence
   Core notes (definitions, formulas, diagrams-in-text, tables)
   Worked example (numericals / algorithms / lab tasks only)
   Check yourself: 3–5 questions, answers hidden in a <details> block
## Part 2 of N: ...
## Mixed practice               ← interleaved questions across ALL parts
## Synthesis & case studies     ← 2–4 scenario questions that combine topics
## Last-hour sheet              ← one screen: formulas, definitions, traps
## Study schedule               ← spaced plan from today to the exam
```

Write the pack in the language of the exam, normally English, even when the request comes in Bangla or Banglish, unless the saved preferences name another language for study material. The student has to recognise and write these words in the exam. A Banglish version is the separate companion in section 4.

### Why each part is there

- **Small numbered parts** (5–7 core lines each before the questions): short chunks keep working memory free and make progress visible ("Part 3 of 6").
- **Check-yourself questions after every part**: retrieval practice. Put answers in `<details><summary>Answer</summary>…</details>` so the reader tries first. Tell them to answer out loud or on paper before opening.
- **Worked examples before practice problems** for anything procedural (PERT/CPM, subnetting, B+ tree insertion, scheduling algorithms, SQL queries, bash scripts). Novices learn procedures faster from a fully solved example than from solving cold. Show every step, then give a similar problem with a faded solution (first steps given, rest left to the reader).
- **Mixed practice section**: interleave problem types (e.g. FCFS, SJF and Round Robin questions shuffled together). Interleaving forces the reader to pick the method, which is what the exam demands. It helps most when topics look similar and get confused.
- **"Why" questions** (elaborative interrogation): for key facts, ask "why is this true?" or "why does X beat Y here?" so new facts attach to what the reader already knows.
- **Synthesis & case studies**: realistic scenarios that combine several parts. A business course gets a company case; a CS course gets a system or bug scenario.
- **Last-hour sheet**: the only thing to read right before the exam. Keep it to one screen.

### Format-specific rules

- **MCQ exams**: in the check-yourself sections, write plausible distractors and explain why each wrong option is wrong.
- **Numerical exams**: every formula appears with the unit of each symbol (for v = u + at: v and u in m/s, a in m/s², t in s) and one fully worked example. The math format set above applies.
- **Lab finals** (Packet Tracer, bash, SQL, coding): give exact commands or code, expected output, and the 3 most common mistakes. Prefer a runnable practice task over theory.
- **Written / essay exams**: give a model answer outline (intro point, 3–4 body points, conclusion) and the key terms the marker looks for.
- **Viva**: list likely questions with 2–3 line spoken answers.

## 3. Spaced schedule

Build the schedule backwards from the exam date. Spread the parts over the available days and bring each part back for a short self-test 1 day and about 3 days after first study, plus a final mixed test the day before. If there is only one day, say plainly that spacing is impossible. Then put the parts first, mixed practice second, and the last-hour sheet at the end.

Give concrete times: "Day 1 (60 min): Parts 1–2, then their check-yourself questions."

## 4. Banglish companion (optional)

Offer it in one line after the main pack. If the user asks for it (or their saved preferences say they want companion versions, and they have not turned Banglish off in this chat), use the `banglish-explainer` skill when it is installed. Otherwise write a short Banglish version of each part's takeaway and analogy, and keep every technical term in English.

## 5. Accuracy

Exams punish wrong facts. Check formulas, definitions and algorithm steps against the user's own material first and well-known textbooks second. If a topic is outside what you can verify, say so in that part instead of guessing. For board exams (e.g. HSC), follow the stated syllabus year.

When the user's notes and the textbook disagree, say so and show both versions, so the student can check with the teacher. Never silently "fix" the notes.

## What not to do

- Do not produce long walls of notes with no questions. A pack with no retrieval is just rereading.
- Do not invent "important questions" and claim they will appear on the exam.
- Do not pad with motivational text.

## Weak and strong versions

**A check-yourself question** (paging)

- Weak: "What is paging?" with the answer printed right under it. The reader recognises the answer and learns nothing about whether they could produce it.
- Strong: "Logical addresses are 32 bits and pages are 4 KB. How many bits are the offset and how many the page number? What happens to the number of pages if the page size is halved, and why?" The answer (12 and 20 bits; it doubles, because one bit moves from the offset to the page number) sits in a `<details>` block.

**A 3-day schedule**

- Weak: "Day 1: scheduling. Day 2: deadlock. Day 3: paging." Day 1 material is never seen again before the exam.
- Strong: "Day 1 (75 min): Parts 1 and 2 with their questions. Day 2 (75 min): retest Parts 1 and 2 with the notes closed (10 min), then Part 3. Day 3 (60 min): mixed practice, redo what you missed, then the last-hour sheet."

## When to step back

The full pack is for preparing a whole exam. Drop the structure when it does not fit the request:

- **One question** ("what is thrashing?"): answer it directly, then offer a pack in one line. Do not build one unasked.
- **A few hours left**: give the last-hour sheet and about five self-test questions with hidden answers. Skip the parts and the schedule.
- **"Just the formulas"**: give one sheet of formulas with the meaning and unit of each symbol, then offer five quick self-test questions in one line.
- **The user asks for another format** (answers visible, no schedule, a table only): do it their way. Say in one line what is lost, once, and do not bring it up again.
- **The teacher gave a format or a question list**: follow it, even where it differs from the structure above.
