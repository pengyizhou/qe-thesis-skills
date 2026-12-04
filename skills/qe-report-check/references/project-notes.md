# Project notes: your report's checking conventions

Conventions of your own report that change how the checks apply. This file ships as a template: fill it in, or let the agent write down what you decide. The agent verifies these notes against the current files before relying on them, and updates this file, with your agreement, when a convention changes.

## Where this step sits

Question list (`qe-question-list`) → references and claims (`qe-references`) → drafting, chapter by chapter (`qe-report-draft`) → **chapter check** of each drafted chapter → the report is assembled → **final check** → submission.

## Chapter types

| Chapter | Type for the chapter check |
|---|---|
| 1 | Introduction |
| 2 | Literature review |
| 3, 4 | Task chapter |
| 5 | Conclusion and future work |

Adjust the table to your own chapter structure. The abstract has no chapter check; it is checked in the final check. The reference list is not checked by this skill.

## Checks switched off or changed

Record each check you switch off or change, with the chapter it applies to. Examples:

- A literature review written without bridge sentences between sections: B12 is not run there, and the "where next" part of B10 is not asked.
- Where limitations (D9) are stated: for example, their own paragraph in the summary section of each task chapter.
- Hedging placed by the drafting step and not checked here.
- Repeated words not flagged, if you prefer to change them only where you point them out.
- A target for the mean sentence length that differs from the exemplars: give the numbers in the style comparison, do not present a mean inside your target as a departure, and raise B6 only for a sentence that reading shows should be split.

## Length (B13)

- Where the page budgets are written (for example, per sub-section in the question list). Read the current values there; do not reuse numbers from an earlier round.
- Words per page of your template, measured by compiling a full page.

## Style exemplars

- Which theses or reports serve as exemplars, and which of their passages are the model (for example, the narrative passages of a literature review, not catalogue passages that give one paper per sentence).
- Measured values (mean sentence length and the like), with the date. Re-measure with `qe_style_stats` before quoting them.

## Other conventions

- What the text calls itself ("this thesis", "this report").
- The final format (for example, LaTeX in your university's template) and the format of the drafts.
- `field_terms` for A1: terms of your field that look vague but are not.
- Names of systems, corpora and benchmarks that go into `allow` for A11.
