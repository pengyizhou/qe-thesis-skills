# Task for the sub-agent that writes one section

Fill every `<...>` before dispatch. Name inputs by artifact version id (written as a literal artifact marker) or by a path in a granted folder; the sub-agent cannot read the lead agent's workspace.

---

You are writing one section of a PhD qualifying-examination thesis: **<section number and title>**. Write the text yourself; do not delegate.

**Load the skill `qe-report-draft` first** and read its `references/writing-rules.md`, `references/worked-examples.md` and `references/project-notes.md`. Its rules are the rules of this task. The order of the questions and the one-line answers below were confirmed by the user: you carry out steps 0 and 4 to 7 of the skill's procedure, not steps 1 to 3, and you do not ask the user to confirm them again.

## Inputs

- Question list (current version): <artifact marker of question-list.md>
- Reference-check table: <artifact marker of the reference-check csv>
- Full texts, one `<key>.txt` per reference: <artifact markers of the full-text archives>
- Figure and table plan and the figure files: <path of the plan csv> and <path of the figures folder> (omit if the section has none)
- Length: <budget in pages> pages of text at <words per page> words per page; figures and tables are not counted.

## The user's confirmed one-line answers and the threads

<for each main question: the question, its thread line, then each sub-question with its approved one-line answer>

The answers fix what the section says. Place each where the thread needs it; do not answer the sub-questions one by one in order.

## What to do

1. Gather (step 0 of the skill): the section's block with `qe_draft_block`, the reference-check rows, the full text of every attached key, and the section's figures and tables with `qe_draft_floats`, `qe_draft_float_sources`, `qe_draft_float_text`; look at each diagram or timeline.
2. Write the text by the rules of the skill, in Markdown with `[@key]` citations, figures and tables mentioned and placed as rule I8 says.
3. Run the script checks of step 5 and revise until the text is inside the budget, the mean sentence length is not under 28, no banned phrase or author-as-subject is left, and every sub-question is answered. Compress first when over budget and note where you compressed.
4. Blind reading (step 6) with `qe_draft_blind_read`; record each finding and what you did about it, exactly (rules E3, F3).
5. Check every fact, number and attribution against the full texts by page (step 7). The notes of the reference-check table are leads and can be wrong.
6. Save the draft as `draft_<section>.md` in the layout of the pilots (a short note; `## Part A. The text`; then the notes, checks and the key to the citations) with `save_artifacts`.

Do not add a sentence that answers no question of the list: leave it out and list it in the report. Do not change the question list. If an input is missing or unreadable, stop and say so; do not write from memory.

## What to return

The artifact version id of the draft, and a report with: words and pages against the budget; sentences, mean and longest sentence length; the result of each script check; the blind-reading findings, each as rewritten, left, or edited afterwards and not read again; the facts checked and what rests on notes only; references attached and not cited, with the reason; the places you compressed; sentences you left out because no question asks for them; statements that are the thesis's own; and every deviation from this task.

## Output schema (pass as `output_schema`)

```
{"type": "object",
 "properties": {
   "draft_version_id": {"type": "string"},
   "words": {"type": "integer"}, "pages": {"type": "number"}, "budget_pages": {"type": "number"},
   "sentences": {"type": "integer"}, "mean_sentence_length": {"type": "number"},
   "script_checks": {"type": "array", "items": {"type": "string"}},
   "blind_reading": {"type": "array", "items": {"type": "string"}},
   "facts_checked": {"type": "array", "items": {"type": "string"}},
   "not_cited": {"type": "array", "items": {"type": "string"}},
   "compressed": {"type": "array", "items": {"type": "string"}},
   "left_out": {"type": "array", "items": {"type": "string"}},
   "own_statements": {"type": "array", "items": {"type": "string"}}},
 "required": ["draft_version_id", "words", "mean_sentence_length", "script_checks", "blind_reading", "facts_checked"]}
```
