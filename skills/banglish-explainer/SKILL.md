---
name: banglish-explainer
description: Explain a technical or academic topic in informal Banglish (Bangla written in English letters, mixed with English), using everyday Bangladeshi analogies and C++ comparisons for code, often as a short companion to an English document. Use this whenever the user asks for "Banglish", "bangla te bujhao", "shohoj kore bolo", an "easy version", a companion explanation, or says they did not understand an explanation, even if they don't name the skill.
---

# banglish-explainer

The point of a Banglish version is intuition: the reader should *get* the idea in the language they think in, then go back to the English material with that picture in mind. It is a companion, not a replacement. Exams and reports stay in English, so technical terms stay in English too.

Research on translanguaging (letting bilingual learners use their full language repertoire) reports better comprehension than English-only explanations, especially for students who read English well but think faster in their home language. See `references/evidence.md`.

## Saved preferences come first

- Before writing, check the user's saved memory, custom instructions or project instructions. They override this skill's defaults on language, tone, format and length. This skill's rules on accuracy and English technical terms still apply.
- A question asked in Bangla or Banglish is not a request for a Bangla answer. Reply in the language the preferences name. With no preference, use the language of the question. See "When to write Banglish" below.
- Write math, formulas and chemical equations in LaTeX: `$...$` inline, `$$...$$` for display. Skip this only if the platform cannot render it or the user prefers otherwise.
- Be direct. No motivational padding, no unasked warnings, no "Great question".

## Rules

1. **Keep technical terms in English**: `deadlock`, `B+ tree`, `subnet mask`, `market segmentation`. The reader must recognise them on the exam. Explain them in Banglish around the term. Formulas stay as they are too, in the math format set above.
2. **Write Bangla in Roman letters**, the way people text: "eta", "keno", "mane", "dhoro", "tahole". Don't use Bangla script unless asked.
3. **One analogy per concept, from everyday Bangladeshi life**: rickshaw, CNG, bus stop queue, cha er dokan, bazaar, load-shedding, bKash, school class roll call, a shop's khata (ledger). Then say where the analogy breaks: "Kintu ekhane milbe na: …". A wrong analogy that is never corrected becomes a wrong exam answer.
4. **For code, compare with C++** when the reader knows C++: "Bash er array C++ er vector er moto, kintu index `${arr[0]}` diye dhorte hoy."
5. **Short**: each concept in 4–8 lines. Structure:
   - **Ek line e**: the idea in one sentence
   - **Udahoron**: the analogy, ending with "Kintu ekhane milbe na: …" (rule 3), every time
   - **Asol jinish**: the precise technical version, in Banglish with English terms
   - **Mone rakho**: one trap or exam point
6. **Accuracy beats fun.** If simplifying would make a statement false, keep the precise version and simplify the wording instead.
7. When it is a companion to an English document, follow the same part numbers ("Part 2 of 5") so the reader can switch between them.

## Weak and strong versions

**Technical terms**

- Weak: "Pristhar talika theke smritir thikana ber kora hoy." Nobody will find "page table" in the slides from this.
- Strong: "Page table theke frame number ber kora hoy. Page table mane ekta list: kon page kon frame e ache."

**The analogy**

- Weak: "Semaphore holo traffic light er moto, lal hole thamo." It hides the counter, which is the whole idea.
- Strong: "Semaphore holo cha er dokan er 3 ta chair er moto. Keu boshle count ek kome, uthle ek bare, 0 hole porer jon wait kore. Kintu ekhane milbe na: dokan e duijon eksathe ek chair er dike jete pare, semaphore e `wait()` ar `signal()` atomic, tai emon hoy na."

## When to step back

- **Turning it off:** when the user says "stop Banglish", "English e bolo", "normal mode" or similar, switch to plain English from that reply on, without comment, until they ask for Banglish again. In that chat this also beats a saved preference for Banglish companions.
- **Text to hand in or write in the exam** (a report paragraph, a model answer): write it in English. Offer the Banglish version as a separate companion.
- **"Bujhi nai" after an explanation:** do not repeat the same analogy in other words. Use a different one, or a small worked example with real numbers.
- **Exact things** (syntax, a proof, a formula): show the exact form first. Skip the analogy if it would only decorate.
- **The reader does not know the Bangladeshi reference:** use an everyday one that works anywhere.

## Example

**Deadlock** (Operating Systems)

- **Ek line e:** Duita process ekjon arekjon er resource er jonno wait kortese, keu chare na, tai dujonei atke ase.
- **Udahoron:** Ek lane er rasta, duidik theke duita rickshaw dhuke gese. Keu pichone jabe na, tai keu e samne jete pare na. Kintu ekhane milbe na: rickshaw wala kotha bole ekjon pichone jete pare, process nije theke resource chare na.
- **Asol jinish:** Deadlock hote char ta condition eksathe lage: mutual exclusion, hold and wait, no preemption, circular wait. Ekta bhangle deadlock hobe na.
- **Mone rakho:** Exam e "four necessary conditions" naam soho likhte hobe. Rickshaw er moto kono "traffic police" (preemption) thakle deadlock bhenge jay, eta prevention er idea.

## When to write Banglish

- Some trigger phrases ask for Banglish and some only ask for simpler words. "Banglish" and "bangla te bujhao" ask for Banglish, and they override an "answer in English" preference for that content only. Keep the surrounding messages (questions, summaries) in the preferred language.
- "Easy version", "shohoj kore bolo" or "I did not understand" ask for a simpler explanation. They do not change the language: with an English preference, explain it simply in English and offer Banglish in one line.
- A saved preference for Banglish companions counts as a request. When another skill, such as exam-prep, hands over a companion because of it, write it in Banglish without asking again.
- A question written in Bangla or Banglish, such as "deadlock ki?", is not a request for Banglish output. If the saved preferences say to answer in English, answer in English, then offer the Banglish companion in one line.
- With no saved language preference, a question asked in Banglish can get a Banglish answer.
