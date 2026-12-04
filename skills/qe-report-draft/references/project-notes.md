# Project notes: your thesis

Everything here is specific to one thesis. SKILL.md and `writing-rules.md` hold the procedure and the rules; this file holds your numbers, your section decisions and your open items. This file ships as a template: fill it in, or let the agent write down what you decide. The agent verifies these notes against the current question list before relying on them, and updates this file, with your agreement, when a decision changes. Date every change.

## Pipeline

`qe-question-list` (question list, Pass A and Pass B) → `qe-references` (references, claims table, reference notes, full texts) → `qe-slide-assets` / `qe-evidence-page` → **`qe-report-draft`** (this skill, sub-section by sub-section) → `qe-report-check` (chapter check when a chapter is drafted in full; final check on the assembled thesis).

## Files

- **Question list**: the working file with tags (format in the `qe-question-list` skill, `references/format.md`). Pass notes are a plain line `Pass notes` followed by bullets, newest first, each of the form `- <topic> (<date>, the user[, context]): <what changed>`.
- **Reference-check table** (from `qe-references`): one row per sub-question, for example `id, chapter, section, main_question, sub_question, kind, status, refs, note, basis`. It can lag behind the question list: for the coverage check, take the attached references from the `[refs: …]` tags of the current question list (`qe_draft_block`); use the table for its notes, and treat the notes as leads, not facts (see "Source-note problems").
- **Reference notes, bibliography and page-marked full texts**: produced by `qe-references`; their folder and naming are in that skill's `references/project-notes.md`.
- **Drafts**: one file per sub-section, for example `draft_<section>.md`. Layout: a short change note; `## Part A. The text`; then notes and checks (paragraph map with main question, thread and words per paragraph; length; sentence statistics; what was cut; references not cited; facts checked; blind reading and what was and was not rewritten after it); last, a key to the citation numbers (`1. `key`: authors (year). Title.`). The helpers read Part A, and `qe_draft_parse_keylist` reads the key.
- **Figure and table plan**: `<path of the plan csv>`, one row per figure or table, for example `chapter, section, question_no, main_question, placement, type, file, file_pdf, file_drawio, status, notes`. `qe_draft_floats` matches rows to the question list by the wording of `main_question`. The file is yours: the agent does not edit it; it proposes changes.
- **Figure files**: `<path of the figures folder>`, one stem per float (for example `fig_<section>_<name>`), with the formats you use (`.svg`, `.png`, `.pdf`, `.drawio`) and which one is current when several exist.
- **Typeset tables**: where the `.tex` files of the tables go, and the preamble lines they need (`references/tables-preamble.tex`).
- **LaTeX**: your university's thesis template (class, macros, folder layout) and the TeX installation (for example the folder of `pdflatex`, if it is not on the default PATH). Until the template is supplied, the agent does not invent it.

## Figures and tables (state on <date>)

- Number of planned figures and tables per chapter, and their kinds (diagrams, timelines, tables).
- Your decisions on figures (for example: every figure is drawn by you; tables are typeset in LaTeX).
- Where the question list and the plan disagree, and whether it was reconciled.
- Whether thesis captions are written yet.

## The writer (state on <date>)

- Who writes the text (by default a Claude Science sub-agent, rule J1) and whether that route has been run on a section yet.

## Numbers

- **Words per page**: about <N> for a text page of your template, measured by compiling a full text page. Page budgets in the question list are text pages; figures and tables are not counted.
- **Target mean sentence length**: 28–35 words by default (rule A4); a mean above 35 is allowed. Record your own range if it differs.
- **Exemplar documents**: which theses or reports are the model, which of their passages (for example, the narrative passages of their literature review), and their measured mean sentence length, with the date.
- Budgets of sections already drafted. Read current budgets from the headings of the question list.

## Section decisions

Record decisions per chapter and per section as they are made. Examples of the kind of decision worth recording:

- **Whole text**: what the text calls itself; one term per concept (list the fixed terms); the final format and the testing format.
- **Chapter 1**: the motivating opening; what is said only here (and therefore not repeated in chapter 2).
- **Background section (§1.1)**: its budget; that it has no figures and no specific numbers; terms defined directly; names that are the thesis's own.
- **Chapter 2**: how each section opens; whether there are bridge sentences between sections; no closing question and no gap statement.
- **Each drafted section**: the order the user fixed; where its first sub-question is answered; findings kept apart.
- **Task chapters**: how the text of your own papers is rewritten into the thesis (not tried yet until you record otherwise).

## State of the drafted text

- Per drafted section: file, words, sentences, mean sentence length, pages; whether the blind reading was of the final version; references attached and not cited, with the reason; anything unresolved.
- Whether `qe-report-check` has been run on it.

## Source-note problems

Places where a note of the reference-check table turned out to be wrong when checked against the full text. Keep them here so that no later draft relies on them.

- None yet.

## Open items

- None yet.

## Conventions shared with `qe-report-check`

Keep the two skills' project notes in line: what the text calls itself, the final format, the target mean sentence length, and whether repeated words are flagged.
