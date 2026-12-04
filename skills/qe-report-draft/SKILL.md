---
name: qe-report-draft
description: "Drafting step of a PhD qualifying-examination (QE) thesis written from a question list: turns one sub-section's main questions and sub-questions, with their references, full texts and planned figures and tables, into thesis prose by the user's agreed writing rules. Per sub-section: order check and one-line answers (the user decides at both stops), question-list update, one thread line per main question, drafting, script checks before the draft is shown (words and pages, mean sentence length, banned phrases, coverage of sub-questions and references), blind reading by a second model, fact check against the full texts, and an exact report; a finished chapter is handed to qe-report-check. Use when the user says draft a section, write section 2.1.1, write the text, turn the questions into prose, redo the pilot, 写正文, 起草, 写这一节, 顺序检查, 一句话回答, or asks for the next draft of a section. Not for checking a finished chapter (qe-report-check) or for editing the question list alone (qe-question-list)."
---

# QE report draft

This skill writes the thesis text, one sub-section at a time, from the question list. It packages rules that a thesis author and an agent worked out on pilot sections (an introduction's background section and a literature-review section); it does not make new ones. If a rule seems to be missing or two rules pull against each other, ask the user instead of deciding.

Read before the first draft of a session:

- `references/writing-rules.md`: every rule in full, with its status and its "Do not write / Write" examples. The list below is only a reminder.
- `references/writer-subagent-task.md`: the task text for the sub-agent that writes a section, with its placeholders and its output schema.
- `references/tables-preamble.tex`: the LaTeX preamble lines the typeset tables need (packages, table font, the `L{fraction}` column type).
- `references/project-notes.md`: your thesis — words per page, the sentence-length target, section decisions, open items, known errors in the source notes, file layout. It ships as a template; fill it in with the user before the first draft.
- `references/worked-examples.md`: key paragraphs and the main before/after edits of the pilots, each with its lesson, retold for a fictional thesis. Read it when a draft drifts towards one of the old faults; add the user's own approved paragraphs to it as they come.

Rule status: **[U]** stated by the user; **[NC]** not yet confirmed (in use, not confirmed item by item); **[AC]** awaiting the user's confirmation. Apply [NC] and [AC] rules as recorded, and say which ones a draft depended on.

## Where this step sits

`qe-question-list` → `qe-references` → **this skill** → `qe-report-check`. The question list (format: `qe-question-list`, `references/format.md`) gives the units; `qe-references` gives the `[refs: …]` and `[check: …]` tags, the reference notes and the page-marked full texts. When a whole chapter is drafted, `qe-report-check` runs its chapter check. That skill checks wording (vague words, openers, acronyms), paragraph shape, figures and whole-document consistency; do not run those checks here, and it does not re-check the rules of this skill.

## Output format

- **While the user is testing:** Markdown, citations as `[@key]` or `[@key1; @key2]`. Write each draft as a file in the layout of the pilots (`project-notes.md`, "Files"): the text in `## Part A. The text`, then the notes and checks of step 8. `qe_draft_render_cites` gives the numbered version (order of first appearance) for reading.
- **Final:** LaTeX in the university's thesis template, and this skill is written for that [U, C4]. Do not invent the template's class, macros or file layout: until the user supplies it, `qe_draft_render_cites(text, style="latex")` only turns `[@key]` into `\cite{key}`; ask the user for the template before producing LaTeX files.
- **Chapters 3 and 4** start from the text of the user's own papers, rewritten into the conventions of the thesis, not generated anew from the claims [U, C5]. **Untested:** how that rewriting is done has not been tried in the pilots. Before drafting chapter 3 or 4, agree the procedure with the user; do not improvise one.

## Procedure, per sub-section

0. **Gather.** `qe_draft_block(question_list, "x.y")` for the section's block: headings and budgets, bold main questions, indented sub-questions, every tag verbatim, the attached keys. Then the reference-check rows (`qe_draft_refcheck_rows`), the reference notes and the full texts of every attached key. Check the table against the current question list; it can lag behind. Then load the section's figures and tables: `qe_draft_floats(plan_csv, block)` gives the rows of the plan (the file named in `project-notes.md`), matched by the wording of the main question; `qe_draft_float_sources(row)` gives each float's files and which one is current; `qe_draft_float_text(path)` gives the words it carries; look at a diagram or timeline with `host.view_image` as well. The text is written from the questions and these figures and tables together [U, I9].
1. **Order check.** List the questions in their current order and point out where the order does not read through (kinds found in the pilots: a term used before it is defined, two questions covering the same ground, a connector that is no longer last, a question that reads as off its paragraph). In the same message list the section's figures and tables with the main question each belongs to and one line on what each shows, and say where the plan, the floats and the questions disagree: a name the questions use that no float carries, or the reverse (`qe_draft_float_names`) [I8]. The user sets the order [U, C2]. **Stop and wait.**
2. **One-line answers.** In the confirmed order, answer every sub-question in one short sentence: the claim itself, not "this will discuss …", and no paragraphs. Mark the overlaps and gaps you see and the sub-questions the materials cannot answer. Mark also the sub-questions whose answer a figure or table already carries: the text then says what the reader should see in it and does not repeat its items (I6). The user decides what to merge, delete, reword or add [U, C2a]. The approved answers go to the writer with the task. **Stop and wait.**
3. **Update the question list** to the user's decisions, in the format of `qe-question-list`: tags kept word for word when a line moves, `(was …)` where its position changed, and a dated entry in the Pass notes [U, C3]. Do the same whenever the structure changes later.
4. **Thread line, then the writer sub-agent.** For each main question write one line saying what joins its sub-answers into one argument; there is no separate paragraph plan [U, C1]. The line also says where each figure or table of that question is first mentioned. The text is then written by a Claude Science sub-agent [U, J1]: dispatch one per sub-section with the task of `references/writer-subagent-task.md`, filled in with the section, the version ids or paths of the inputs, the approved one-line answers and the threads. The sub-agent loads this skill, gathers the section's material itself (step 0: the block, the reference-check rows, the full texts, the figures and tables), writes the text by the rules below, placing each answer where the thread needs it (D3), and carries out steps 5 to 7. It returns the draft file and its report. A sentence that answers no question in the list is not added without telling the user first (F4): the sub-agent lists such a sentence in its report and leaves it out. If you are the sub-agent that received this task, write the text yourself; do not delegate again.
5. **Script checks, before the draft is shown** (F5):
   - words and pages against the budget, `qe_draft_length(paras, words_per_page, budget)`; over budget means compress first, not a larger budget, and the report names every place that was compressed (B2-4);
   - mean sentence length, `qe_draft_sentence_stats(paras, target=…)`: the target is 28–35 words; a mean above 35 is allowed and is reported, and sentences are not shortened for the number alone (A4);
   - banned phrases, `qe_draft_banned` (A7, B2-2a); authors as subject, `qe_draft_author_subject` (A1); numbers, `qe_draft_result_numbers`: read every sentence it lists and check that the sentence details one work or one result and that the number is the evidence for the paragraph's claim (B2-3, D4);
   - figures and tables, `qe_draft_float_mentions(raw_text, keys)`: every planned float is mentioned and placed, the mention first (I5); `qe_draft_float_names` once more on the finished text;
   - coverage, `qe_draft_coverage(block, qe_draft_cited_keys(paras))`: every sub-question answered (by reading, against `per_line`) and every attached reference cited or its omission explained (E4).
   If the text is over its budget, the mean sentence length is under 28, a banned phrase or an author as subject remains, or a sub-question is not answered, revise and run the checks again. A mean above 35 alone is no reason to revise. Repeated words are not scanned (A6). Show the draft only with these figures.
6. **Blind reading** (E1). `qe_draft_blind_read(paras)` sends only the text to a second model (`host.reasoning_model()`) and returns, per paragraph, its claim, stray sentences, hard-to-read sentences and disconnected neighbours. It raises an error when the reply was cut off at `max_tokens`; rerun with a larger limit or fewer paragraphs, never work from a truncated reading.
7. **Facts and attributions** against the full texts of the cited papers, by page (E2). The reference-check notes can be wrong (known cases in `project-notes.md`), so a note is a lead, not a fact.
8. **Report exactly** (E3, F3), checked item by item against the reader's list: which flagged sentences were rewritten, which were left as they were, and which sentences were edited after the reading and not read again. A sentence that only gained a connective ("Likewise,") is not "rewritten"; a sentence the reader did not flag is not "left". When a sub-agent wrote the text, read its declared deviations first and carry them into what you tell the user, and open the draft and run the script checks yourself before you quote its figures. Also report: words and pages, sentence statistics, the places that were compressed to meet the budget, the paragraphs that carry numbers, references not cited and why, facts checked and what rests on notes only, statements that are the thesis's own.
9. **Hand-off.** When every sub-section of a chapter is drafted, hand the chapter to `qe-report-check` for a chapter check (E5).

## The writer sub-agent

The section text is written by a Claude Science sub-agent [U, J1]. An external writer (Gemini through the Antigravity CLI) was tried once in the pilots and judged poor.

- **What the lead agent keeps.** Steps 0 to 3 with the user (order check, one-line answers, question-list update), the thread lines, the audit of what the sub-agent returns, the report to the user (step 8) and the hand-off (step 9). The lead does not load the full texts; the sub-agent does.
- **Dispatch.** In `repl`: `host.delegate({"name": "Writer", "task": <the filled task>, "output_schema": <the schema at the end of the task file>})`. The task text is `references/writer-subagent-task.md` with its placeholders filled. Inputs are named by artifact version id (as a literal artifact marker) or by a path in a granted folder, never by a path in the lead's workspace, which the sub-agent cannot read. Several sub-sections may be dispatched in one call, but only sub-sections whose order and answers the user has already confirmed.
- **What comes back.** The draft file in the pilot layout (text in Part A as Markdown with `[@key]`, then notes and checks), saved as an artifact, and a report: words and pages, sentence statistics, script-check results, the blind-reading findings and what was done about each, the facts checked against the full texts, references not cited and why, compressed places, sentences that were left out because no question asks for them, and deviations from the task.
- **Audit.** A sub-agent's figures are not findings until you have read its deviations, opened the draft and re-run the script checks.
- **LaTeX.** `qe_draft_to_latex` turns the approved text into the body of the section for `\input` into the user's thesis template.

**The Gemini runner, not in use.** `scripts/qe_gemini_draft.py`, `references/gemini-agent-paper-draft.md`, `references/gemini-agent-paper-draft-guided.md` and the helpers `qe_draft_packet`, `qe_draft_gate`, `qe_draft_extract`, `qe_draft_read_meta`, `qe_draft_probe_png` remain in the skill from that trial. Do not use them unless the user asks for the external writer; `writing-rules.md` (part J) records the trial. The runner calls the `agy` CLI from the user's own terminal and has not been tested against it.

## Tables of the plan

A table is typeset in LaTeX and is never included as an image [U, I7]. When the plan has the table as an SVG drawing: `qe_draft_svg_table(svg)` rebuilds header, rows and notes from the SVG text; `qe_draft_table_tex(table, widths, caption, label, name_cites=…, subs=…, notes=…)` writes a booktabs table with paragraph columns; `qe_draft_table_check(table, tex)` lists every word that differs from the source. Then compile with the tables preamble (`references/tables-preamble.tex`; TeX path in `project-notes.md`), look at the rendered page, and widen a column whose text runs into the next. The cell text is copied: the only changes are the ones the arguments name (an author-year line replaced by `\cite`, a named substitution), and they are listed for the user. A table that exists only as an image or a PDF mock-up is typed by hand from its text (`qe_draft_float_text` on the PDF) and checked against the image.

## The rules in brief

Full wording, examples and sources: `references/writing-rules.md`.

**A. Wording**
- A1 [U] Authors are not the subject. A term: what it is, then what it usually refers to, citation after the claim. A method: its name or type as subject. Systems and benchmarks may be subjects.
- A2 [U] A list whose items carry an explanation is numbered in the sentence: `1) ..., 2) ..., and 3) ...`. A list of short nouns is not numbered [U].
- A3 [U] No roundabout sentences: no clause as subject, no figures of speech; plain connectives (However, In contrast, First / Second, Therefore, Likewise).
- A4 [U] Do not chop related content into short sentences; join a definition and what follows from it. Target mean sentence length 28–35 words, counted by script after every draft; a mean above 35 is allowed. Do not force a join of two unrelated things with "and".
- A5 [U] Several references that show the same thing: one sentence, then this work's definition or position.
- A6 [U] Repeated words follow the user's preference: change a repeated word only where the user points it out. Do not scan for repeated words and do not reword a sentence for repetition unasked; run `qe_draft_repeats` only when the user asks for a scan. One term per concept stays.
- A7 [U] The text calls itself a thesis (`this thesis`); §1.4 is `Thesis Outline`.

**A2. Removing redundancy** [U]
1. Say one thing once: write down what each sentence adds; delete those that add nothing.
2. Once a phenomenon is described, refer to it by name (`This background reliance, ...`); do not restate it as a definition.
3. The sentence that introduces a name also moves the argument forward.
4. Of paired sides, add only the side not yet covered.
5. Keep or cut by whether later text uses it; move explanations to the section that needs them.

**B. Paragraphing**
- B1 [U] Paragraphs by function in the argument, each following logically from the one before.
- B2 [U] Sub-questions of one level in one paragraph; paired concepts as a contrast.
- B3 [U] A sentence that only leads into what follows is the paragraph's topic sentence, not a paragraph.
- B4 [U] Length is no reason to split a paragraph, and a short sentence is not attached to a neighbour.
- B5 [U] A surplus summary sentence goes where it is used, not into the opening.
- B6 [U, one instance] What is said elsewhere is not repeated here.

**B2. Per chapter**
- B2-0 [U] The introduction says what happens, how serious it is and what follows, not why; mechanisms go to chapter 2 or the task chapters. Why-questions about importance, choice and scope stay.
- B2-1, B2-2 [U] Chapter 1 opens with a motivating sentence; only chapter 1. Review sections open with a definition or scope.
- B2-2a [U] In §1.1 define directly; no `a term used in this report`, `is called ... in this report`.
- B2-3 [U] Numbers follow the function of the sentence, not the section. Opening, lead-in and roadmap sentences carry none; sentences that summarize or classify several works carry none and give results in words; a sentence that details one work or one result may carry a number when the number is the evidence for the paragraph's claim, with its conditions (which data, compared with what). §1.1 has none because all its sentences are of the first two kinds. A summary of the thesis's own work written like an abstract (it reports results) has numbers; text that only introduces the contributions has none.
- B2-4 [U] §1.1 keeps to one page. In every section, compress first when over budget and declare which places were compressed; report words and pages with every draft.

**C. Process** [U]: C1 no paragraph plan, one thread line per main question; C2 order check, the user decides; C2a one-line answers, the user decides; C3 structure change → question list and dated Pass note; C4 LaTeX final, Markdown while testing; C5 chapters 3 and 4 from the papers' text.

**D. Other practices** [U, all seven confirmed]
1. Model the narrative passages of the exemplar documents named in `project-notes.md`, not their paper-by-paper passages.
2. A paragraph's first sentence states its point and its relation to the paragraph before.
3. Sub-questions are not answered one by one in order; answers go where the thread needs them.
4. Numbers only where they support a claim. Test: delete the number; keep it if the claim is weaker without it.
5. Qualifiers only where the question list says `[check: caveat]`; `[check: own framing]` content is written as this work's own statement, not attributed to others.
6. Chapter 2: no closing question, no gap statement, no "why this thesis does it this way".
7. Two conclusions that readers could merge are written as two statements.

**E. After writing**: E1 blind reading; E2 facts against full texts, not notes; E3 truthful report; E4 coverage; E5 quality check by `qe-report-check`.

**F. Mistakes the agent made, to avoid**: F1 reading "concise logic" as "short sentences"; F2 deciding paragraphs by length; F3 miscounting what was rewritten after a reading; F4 adding a sentence that is not in the question list without saying so; F5 handing in a draft far over the page budget and the sentence-length range without running the script.

**J. Who writes** [U]
- J1 The section text is written by a Claude Science sub-agent, with the full rules of this skill and the approved one-line answers. An external writer (Gemini through the Antigravity CLI) was tried and judged poor; its rules (the writer's packet without answers, the two revision rounds by the runner, the slim system prompt) are withdrawn.
- J2 The Gemini runner and its files stay in the skill, unused.

**I. Figures and tables** (I1, I2, I7 for tables and I9 [U]; the rest [AC])
- I1 [U] Every figure of the thesis is drawn by the user; no figure is copied from a paper. The agent does not pick or crop figures from the references for the text. The plan is the user's figure and table file (`project-notes.md`); figures may be redrawn, their information stays.
- I2 [U] Both ways of mentioning are allowed: `..., as shown in Figure X` and `Figure X shows / demonstrates ...`. Rule A1 covers authors, not figures.
- I3 [AC] The kind follows the function of the passage: a development told over time has a timeline; an architecture or several approaches have a comparison diagram; several works compared on the same attributes (corpora, benchmarks, metrics) have a summary table; an opening that defines or divides a field may have one overview diagram; roadmap sentences and summarizing paragraphs have none. §1.1 has no figure [U].
- I4 [AC] One figure or table belongs to one main question.
- I5 [AC] The text mentions it first; it is placed after the first mention, on the same page or the next.
- I6 [AC] The text does not repeat the content item by item; it says what the reader should see. Numbers of a table enter the text by B2-3.
- I7 Tables are typeset in LaTeX, not included as images [U]. A caption can be read alone and is a noun phrase, not a slide headline; no page notes (`Own table`, `This figure serves this question and the next`) [AC].
- I8 [AC] At the order check, list the section's figures and tables and their main questions for the user. While testing in Markdown, mention a float as `Figure [key]` or `Table [key]` (key = file name without extension) and mark its position with one line: `[Figure: key | caption]` or `[Table: key | caption]`.
- I9 [U] A section is drafted from its question list and its figures and tables together: both are loaded before the order check, and the text is written against what the floats contain.

## Helpers loaded with this skill

| Helper | Does |
|---|---|
| `qe_draft_block(ql_path, section, include_subsections=False)` | One section's block of the question list: heading, budget, opening budget, lines with depth, bold, tags, refs, checks, parent. |
| `qe_draft_refcheck_rows(csv_path, section_prefix)` | The reference-check rows of a section. |
| `qe_draft_load(path, part="A")` | Paragraphs of a draft (Part A of the pilot layout; Markdown or simple LaTeX). |
| `qe_draft_length(paras, words_per_page, budget_pages)` | Words per paragraph and section, pages, words over budget. |
| `qe_draft_sentence_stats(paras, target, by_section)` | Sentence count, mean, median, longest; inside the target or not. Citations `[12]`, `[1–3]`, `[@a; @b]`, `\cite{}` are ignored. |
| `qe_draft_repeats(paras, whitelist, cross_paragraph=True)` | Same content word or derivative in one sentence or in neighbouring sentences. Only when the user asks for a scan (A6). |
| `qe_draft_author_subject(paras)` | 'et al.' before a verb. |
| `qe_draft_banned(paras, patterns=None)` | 'this report', 'in this report', 'a term used in this report', 'is called … in this report', 'the/our report', 'Report Outline'. |
| `qe_draft_digits(paras)` | Digits outside citations, with names (GPT-4o) marked. |
| `qe_draft_floats(plan_csv, block)` | The section's rows of the figure and table plan, matched by the wording of the main question. |
| `qe_draft_float_sources(row)` | The files of one float (.svg, .drawio, .pdf, .tex, .png) and which one is current. |
| `qe_draft_float_text(path)` | The words a float carries (.svg, .drawio, .tex; .pdf with PyMuPDF). |
| `qe_draft_float_names(names, floats, text)` | Where each name appears: on which floats, and in the text or not. |
| `qe_draft_float_mentions(raw_text, keys)` | Each planned float: mentioned, placed, mention before placement. |
| `qe_draft_svg_table(svg)`, `qe_draft_table_tex(...)`, `qe_draft_table_check(table, tex)` | A table drawn as SVG to a LaTeX table, and the word-level comparison with its source. |
| `qe_draft_packet(out_dir, block, answers, threads, …)` | Not in use (Gemini trial): the task packet for an external writer. |
| `qe_draft_gate(text, meta)`, `qe_draft_read_meta(csv)`, `qe_draft_extract(reply)` | Not in use (Gemini trial): the runner's gate on an external writer's reply. |
| `qe_draft_to_latex(text, section_title, level, label, …)` | The writer's plain text to the LaTeX body of a section. |
| `qe_draft_result_numbers(paras)` | Per paragraph, the numbers that may be result figures (names, list markers, section and figure numbers left out; years marked). For rule B2-3. |
| `qe_draft_render_cites(text, style, order)` | `[@key]` to numbers in order of first appearance, or to `\cite{key}`. |
| `qe_draft_cited_keys(paras, keylist)`, `qe_draft_parse_keylist`, `qe_draft_numbers_to_keys` | Keys cited (pandoc, LaTeX, or numbers through a key list); numbered drafts back to keys. |
| `qe_draft_coverage(block, cited_keys, explained)` | Attached references against cited keys, per line and in total. |
| `qe_draft_blind_prompt(paras)`, `qe_draft_blind_read(paras, max_tokens=32000)` | The text-only reading by a second model; stops on a truncated reply. |

`paras` is a path, a string with blank-line paragraphs, or the list from `qe_draft_load`. Every result is a candidate list or a figure for you to read; none of them edits a file. The sentence splitter also ends a sentence before a lower-case name ("wav2vec 2.0 learns …"), so on such texts its counts can differ by one from `qe-report-check`'s `qe_sentences`.
