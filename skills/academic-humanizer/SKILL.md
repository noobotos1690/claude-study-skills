---
name: academic-humanizer
description: Rewrite an academic assignment (report, term paper, essay, lab report, marketing plan, presentation or spreadsheet) so it reads like the student wrote it, with every fact kept, the same file format out as in (.docx, .pptx, .xlsx, .pdf, .odt, .html, .tex, .md) and clean, accurate file metadata. Use this whenever the user says "humanize", "make this less AI", "sounds like ChatGPT", "rewrite in my voice", mentions QuillBot, ZeroGPT, GPTZero, Turnitin or another AI detector flag, pastes sentences a detector flagged, asks to check or fix document metadata or author properties before submission, or writes "humanize kore dao", "AI er moto lagche", "natural kore likho", even if they never name this skill. Also use it when the user only wants to know whether a text sounds AI written, without a rewrite, as in "is this AI written", "check if this sounds like AI", "does this read like ChatGPT", "AI er moto lagche kina dekho", "eta ki AI diye lekha".
---

# academic-humanizer

Markers read for content, but stiff template prose, chatbot leftovers and a file whose properties say a Python library made it all pull attention away from the content. This skill rewrites the wording so it sounds like one student wrote it, keeps every fact, number and citation exactly, and hands back the same kind of file with honest properties. The student stays responsible for what the assignment says and for following the course's rules on AI use.

## 0. Use installed skills when they are there

Check the session's available skills before starting. If one of these is installed, read its `SKILL.md` and use it for its part. If none are installed, the bundled files below do the whole job.

| Installed skill | Use it for | Fallback when missing |
|---|---|---|
| humanizer, humanizer-55 | extra detail on AI writing patterns | `references/patterns.md` |
| docx, pptx, xlsx, pdf | reading, editing, saving and rendering each file type, with their scripts | `references/file-formats.md` |
| pdf-reading, file-reading | reading input files correctly | `references/file-formats.md` |
| banglish-explainer | the optional Banglish summary at the end | write a short one directly (section 7) |

If the user only asks whether a text sounds AI written, use Audit mode below instead of sections 1 to 7.

Where an installed humanizer skill disagrees with this file on dashes, hyphens, contractions, voice or scores, this file wins. Keep a list of the skills you used and what for; it goes in the final report.

## Audit mode: checking without rewriting

Use this mode when the user asks whether a text sounds AI written and does not ask for a rewrite. The text may be their own or someone else's. Change nothing in it.

1. Read `references/false-positives.md` first, then the whole text. Mark the patterns from `references/patterns.md` that you find.
2. Drop every sign that `false-positives.md` says does not count. If code tools are available, run `scripts/check_text.py` on the text to find hidden or look-alike characters. Its dash, banned word and contraction failures are this skill's style rules, not evidence.
3. Reply in this order:
   1. **Bottom line** in one or two sentences, in words such as "shows strong signs of AI drafting", "shows some signs, but nothing conclusive" or "shows no meaningful sign of AI drafting". Never say it is certainly AI or certainly human, and never give a percentage, score or probability.
   2. **Evidence**, each sign with a short quote from the text and the pattern number, grouped as strong, moderate and weak. Chat leftovers (34 to 42) and staging patterns (1 to 5) can be strong on one sighting. A pattern marked *weak alone* in `patterns.md` stays weak unless several cluster in one passage. Leave out an empty group.
   3. **Substance check:** claims stated as fact with no support ("studies show", a statistic with no source), and citations worth verifying (a source that may not exist, a DOI that looks wrong, a quote that seems too convenient). If you can look a citation up, do it and say what you found. A citation that does not exist matters more than any wording pattern.
   4. **What would settle it:** drafts or version history, the writer explaining their choices or sources in their own words, and earlier work by the same writer to compare against.
4. Write the reply in plain prose. Do not accuse anyone, and do not rewrite or suggest rewordings during the audit.
5. End with one line offering a rewrite with this skill. If the user says yes, start at section 1.

## 1. Before rewriting

1. Read the whole input with the method in `references/file-formats.md` for its type. Note the headings and their numbering, lists, tables, figures, captions, citations and the references section.
2. Get the author name. Use it if the user already gave it, or read `author:` from a `humanizer-context.md` file in the working folder. Otherwise ask once. The title is the document's real title (title page, first heading or slide 1), not the file name.
3. Read the voice before changing a word: person ("I", "we", or none), tense, vocabulary level, and register. A student's plain or slightly formal English is their voice. Keep it.
4. Ask no other questions, except for a fact that is missing and cannot be found in the input. Make sensible choices and report them at the end.

## 2. Writing rules

The full pattern list, merged from both humanizer skills, is in `references/patterns.md`. Read it on the first run. These rules sit on top of it and override it:

1. **Keep the author's voice and person.** If the text says "we", keep "we". If it says "I", keep "I". Use no contractions.
2. **Vary sentence length a lot.** Mix short, medium and long sentences, and never write three of similar length or shape in a row. Where the most predictable word has a plain, natural alternative, use the alternative.
3. **Banned words and phrases:** furthermore, moreover, additionally, in conclusion, delve, crucial, pivotal, leverage, showcase, "it is worth noting", "plays a key role". Reword the sentence; do not swap in a near synonym that sounds the same.
4. **Zero em dashes, en dashes and hyphens** in the final text. Reword compounds ("ready to eat food" or "food that is ready to eat", "a single serving pack"). Ranges become "X to Y". Leave URLs, DOIs, email addresses, file names, code and the references section exactly as they are, because changing them breaks citations.
5. **Lists to prose** when the items read like sentences. Keep a list only for a real enumeration, such as a product's flavours or the steps of a procedure. On slides, keep short bullets but apply every other rule.
6. **Never invent** facts, numbers, names, dates, quotes or citations. If something is missing or broken (for example "Tk -30" or "[insert figure]"), put a yellow-highlighted `[__]` placeholder in the document at that spot and list it in the report. The exception is a table column that has no real results at all, such as Actual Result and Status in a test table filled with "Not Tested" or "Pending": remove those columns instead of filling every cell with `[__]`, make sure the text around the table no longer says the tests were run, and list the change in the report.
7. **Fix structural problems:** body text styled as a heading, a last sentence that is cut off (complete it only from facts already in the text, otherwise `[__]`), and numbering that skips or repeats (sub-sections go 9.3.1, 9.3.2, 9.3.3). Also check what the text says about the document's own figures against the pages themselves: a line such as "no screenshots are included" next to real screenshots is a leftover to rewrite.
8. **Default Word format:** Times New Roman, 12 pt body, bold headings at 16, 14 and 12 pt for levels 1, 2 and 3, A4 page, 0.5 inch margins on all sides, justified body text, 1.15 line spacing. The user's own or the course's instructions override these.

Rewrite prose only. Numbers in tables, chart data, formulas, equations, code blocks, quotations and proper names stay as they are. In spreadsheets, rewrite only text cells that are sentences (notes, explanations, comments) and never touch formulas, numbers or header labels that formulas depend on.

## 3. Keep the format

The output has the same extension as the input, saved next to it as `<name>_humanized.<ext>`. Never overwrite the original. Pasted text comes back as text.

How to edit each type, and how to render it to check the result, is in `references/file-formats.md`. After saving, render the file to PDF or images and look at every page or slide: check headings, numbering, placeholders, and that no text overflows a slide or table cell.

## 4. Check the text with a script

Run the bundled checker on every output:

```
python scripts/check_text.py <output-file>
```

It fails on: any dash or hyphen (U+2010 to U+2015 and "-") outside URLs, DOIs, emails and the references section; a banned word; a contraction; invisible characters (U+200B to U+200F, U+00AD, U+2060, U+FEFF); and Greek or Cyrillic letters inside English words. It also counts `[__]` placeholders and, for .docx, checks that each one is highlighted yellow. Fix what it reports and run it again until it passes. For a proper name that really contains a hyphen (a company or a place), pass `--allow "Name-With-Hyphen"` and mention it in the report.

## 5. Clean the metadata

Run the bundled script on every output file:

```
python scripts/clean_metadata.py <output-file> --author "<author name>" --title "<document title>"
```

Add `--generated` when a script created the file from scratch (python-docx `Document()`, a new openpyxl workbook, ReportLab, a rebuilt PDF), so that template leftovers in Application, AppVersion, Template, TotalTime and the word counts are removed. The script also does this by itself when it finds a tool name in the properties. Leave the flag off when you edited the student's own file and saved it. The script handles .docx, .pptx, .xlsx, .odt, .odp, .ods, .pdf, .html, .tex, .md, .txt, .jpg and .png. It sets author and title, sets created and modified to the current local time, removes script tool names (python-docx, openpyxl, ReportLab, pdf-lib, Skia, wkhtmltopdf and similar) from generator fields, removes custom properties that name a script tool (others stay, because fields may use them), keeps the real names on comments and tracked changes (a lecturer's comment stays the lecturer's) and replaces only placeholder or tool-name authors, strips GPS and camera serial numbers from images without re-encoding them, and prints the final values. Show those printed values to the user.

What the script will not do, and you must not do by hand either:

- Set Application, Creator or Producer to Microsoft Word, PowerPoint, Excel or Adobe when they did not make the file.
- Invent editing time or revision counts, or backdate any date.
- Remove C2PA Content Credentials or other AI provenance marks from images. The script reports such images and leaves them alone; tell the user.
- Touch source code files. This skill edits prose and document properties only.

Tell the user that opening the file in its own app (Word, PowerPoint, Excel, or exporting the PDF from Word) and saving it there rewrites the properties naturally, and recommend doing that before submission.

If this chat cannot run Python or edit files (a chat app without code tools), say so, give the rewritten text, and tell the user to run `scripts/clean_metadata.py` on their own computer or to set the properties by saving from the file's own app (in Word: File, Info, Properties).

## 6. Detector feedback (ZeroGPT, QuillBot, GPTZero, Turnitin)

This skill cannot run detectors. After the main rewrite, tell the user in one line that they can paste back the sentences or paragraphs a detector flagged.

When they do, rewrite only those parts, once per request, with the same rules, and return each flagged sentence beside its rewrite. Do not touch text that was not flagged. Run `scripts/check_text.py` on the result.

Never use evasion tricks: no zero-width or invisible characters, no Greek or Cyrillic look-alike letters, no deliberate spelling mistakes, no random synonym swaps that hurt the meaning. The checker fails on the first two.

Never promise a score on any detector. If the user asks, say in one or two sentences that detectors give false positives, especially on non-native English writing (see `references/evidence.md`), and suggest declaring AI use if the course asks for it.

## 7. Report

End with a short report, in this order:

1. The output file path, and that the original is untouched.
2. Every `[__]` placeholder: where it is and what fact is missing.
3. Choices you made, one short line each (for example "Kept the 6 flavours as a list", "Changed 9.3.3 to 9.3.2", "Left 'Coca-Cola' hyphenated, it is a brand name").
4. The final metadata values the script printed.
5. Installed skills you used, and for what. If none were installed, say the bundled files were used.
6. The tip about saving from the file's own app before submission.
7. One line offering the detector feedback step.
8. One line offering a short Banglish summary of what changed. If the user wants it, use the banglish-explainer skill when it is installed. Otherwise write 4 to 6 lines of Roman-letter Banglish that keep technical terms in English.

## Weak and strong rewrites

**A sentence with facts in it.** Original: "Furthermore, our survey of 50 students showcases a pivotal demand for affordable snacks, as 31 chose price first."

- Weak: "Our survey highlights a key need for cheap snacks." The stock words were swapped for similar ones, and the 50 and the 31 are gone.
- Strong: "We surveyed 50 students, and 31 of them chose price first. They want snacks they can afford."

**A gap in the draft.** Original: "The pack will cost Tk [insert price]."

- Weak: "The pack will cost Tk 30." The price is invented.
- Strong: "The pack will cost Tk `[__]`." The placeholder is highlighted and listed in the report.

## When to step back

- **Only a few pasted sentences**: return the rewritten sentences. Skip the metadata step and the full report, and mention only placeholders or a fact that looked wrong.
- **The text already reads like the student**: change the few lines that need it and say that the rest was left alone. A small edit is a good result.
- **The course or journal has its own style guide**: it beats the dash, hyphen and contraction rules in section 2. Tell the user which `check_text.py` failures come from following it.
- **The user asks for one thing only** (fix the metadata, fix the headings): do that and leave the wording as it is.

## What not to do

- Do not change meaning, add claims, or drop a fact, number, date or citation. If a sentence cannot be fixed without new information, use `[__]`.
- Do not "improve" the student's knowledge level with vocabulary or ideas they did not have; they may have to explain every sentence in a viva.
- Do not claim the text is undetectable, will pass a detector, or will get a particular score.
- Do not fake, backdate or remove provenance in metadata.
