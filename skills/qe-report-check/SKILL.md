---
name: qe-report-check
description: "Quality check of drafted QE report or thesis prose, run as a separate step after the drafting step. Two modes: a chapter check when one chapter is drafted in full, and a final check on the assembled report before submission. Checks wording (vague terms, throat-clearing openers, meta-commentary, wordiness, acronyms), sentence and paragraph shape (rule of three, mirror structure, padded paragraphs, length against the page budget), whole-document consistency (title, abstract, introduction against conclusion, research questions, figures and tables referenced), figures, and compares measurable style with exemplar theses. Produces a check report with located issues, a severity and a suggested fix for each; it never edits the draft, and it does not re-check claims, citations or the drafting step's wording rules. Use when the user says 检查一下, 质量检查, quality check, check the draft, proofread, review this section or chapter, or asks whether a drafted section is ready."
---

# QE report check

This skill reads a drafted part of the report and says where the writing gets in the reader's way. It is the step after drafting. It writes a report; it does not change the draft.

Read `references/project-notes.md` first. It holds this user's conventions (which checks are switched off in which chapter, the page budgets, the exemplar texts).

## What this step does not check

- **Claims and citations.** Whether a claim is supported, whether a sentence says what its source says, hedging, novelty wording, and the reference list are settled before drafting (`qe-references`) and by the drafting step. If the reader meets a sentence with no visible support, it goes into the report's last section, "Outside this check", as a note. It is not an issue and gets no fix.
- **The drafting step's wording rules.** How citations are placed, how lists are numbered and which sentence forms are allowed belong to the drafting skill. Do not flag them and do not flag text for following them.

## Two ways to use it

| | Chapter check | Final check |
|---|---|---|
| When | One chapter is drafted in full. | Every chapter has a closed chapter check and the report is assembled: abstract, all chapters, figures and tables in place. |
| Input | The chapter file; the page budgets of its sub-sections; the acronyms defined in earlier chapters; the exemplar texts. | The whole report (one file, or the chapter files in order, with the abstract); the last check report of every chapter; the total page budget. |
| Looks at | Everything inside the chapter: wording, paragraphs, the chapter's own argument, its figures and tables. | Only what exists across chapters: abstract against body, introduction against conclusion, research questions, terms and acronyms across chapters, figure and table mentions. |
| Does not look at | Other chapters. A mismatch with another chapter that the reader happens to notice goes under "Outside this check". | The wording and paragraph shape inside a chapter. These are not checked again. |
| Report | `check_ch<N>_round<M>.md` | `check_final_round<M>.md` |

If the user asks for "a check" without saying which, ask. A single sub-section is not a unit of this skill: wait for the chapter, or run the helpers on the sub-section and call the result a script pass, not a check.

`references/project-notes.md` says which chapter is of which type and may switch single checks off for a chapter. A check that was not run is listed as "not run" with the reason. It is never reported as passed.

### Chapter check

| Chapter type | Checks | Dimensions judged |
|---|---|---|
| Introduction | A1–A11, B1–B13, D5, D8, F2 | writing quality, argument coherence |
| Literature review | A1–A11, B1–B13, D5, F2 | writing quality, argument coherence |
| Task chapter (the user's own work) | A1–A11, B1–B13, D5, D6, D9, F1, F2 | all four |
| Conclusion and future work | A1–A11, B1–B13, D5, D9 | writing quality, argument coherence |

- **A11** in a chapter check is provisional: pass the acronyms defined in earlier chapters, and the names of systems, corpora and benchmarks, in `allow`. The acronym check that counts is the one in the final check.
- **B13** uses the budget of each sub-section and the chapter total.
- **Reading pass**: one fresh reader gets this chapter and nothing else. The reverse outline has one sentence per paragraph, grouped by sub-section.
- **Style comparison** belongs to the chapter check, against exemplar passages of the same chapter type.
- **Status**: a chapter check is `closed` when a round ends with no critical or major issue open, or when the user accepts the ones that are open; otherwise `open`. Write the status and the sha256 of the checked file at the top of the report. The final check reads both.

### Final check

Step 0, before anything else: list every chapter with its last check report, round and status, and compare the sha256 in that report with the chapter as it stands now. A chapter that is `open`, has no report, or has changed since its report is named at the top of the final report. The final check still runs, but it does not redo that chapter's check; recommend a chapter check for it.

| Check | What the final check does with it |
|---|---|
| D1 | Report title, chapter and section headings against the content under them. |
| D2 | Each abstract sentence against the body. `qe_number_check` lists every number of the abstract and whether the body has it. |
| D3 | What the introduction announces against what the conclusion says was done, as two lists side by side. |
| D4 | Each research question with the place of its answer. |
| D7 | The gap stated in the introduction against the review; the purpose against the gap; the research question copied word for word from every place it appears (abstract, introduction, chapter openings, conclusion) and compared. |
| D12 | The abstract by itself. |
| A11 | On the abstract and on the body separately, over the whole report. Only names are in `allow`. |
| B3 | One concept, one name across chapters. |
| D5 | On the assembled report: every figure and table mentioned, every mention resolved, also across chapters. |
| B13 | Total length and abstract length against their budgets. |
| A1–A7, A9 | Script pass only (`qe_wording_flags`), over the whole report, as a net for text that changed after its chapter check. Kept candidates are reported; there is no reading pass at paragraph level. |

- **Reading pass**: one fresh reader gets the whole report and nothing else. It returns the research questions as found in each place; the place of each answer; the contributions announced and the contributions concluded; each abstract sentence with its place in the body or "not found"; terms that change name between chapters; and an outline of the report with one sentence per section.
- **Dimensions judged**: writing quality (consistency across chapters), argument coherence (the report as one argument), originality. Methodological rigour is judged in the task chapters' own checks.
- No style comparison.

## Procedure

The steps are the same in both modes.

1. **Fix the checklist before reading the draft.** From the table of the mode and the project notes, write the list of check IDs into the report header. Do this before opening the text, so that the checks are not chosen to fit what the text happens to show.
2. **Script pass.** Load the draft with `qe_load_draft(path)` and run the helpers named in the tables below. Their output is a list of candidates. Read the sentence behind every candidate and keep it or dismiss it; report both numbers ("A1: 4 candidates, 1 kept").
3. **Reading pass, by a reader who has seen nothing but the text.** Give a sub-agent the draft only: no question list, no notes, no conversation. In a chapter check it returns 1) a reverse outline, one sentence per paragraph that states the paragraph's claim, with a mark where no single claim can be stated, and 2) its answers to the B checks and the chapter's D and F checks. In a final check it returns what "Final check" above lists. If no sub-agent can be used, do the reading pass yourself and say so in the report header.
4. **Judge the dimensions** (table below), each with its anchors in the text.
5. **Write the report** in the format below, save it, and give it to the user. Fixing is not part of this step.

### Rules for every check

- A check is a prompt to look, not a quota and not a ban. Flag a passage only when a named problem of clarity or precision is there. Sound prose is left alone.
- A word that is a term of the field is exempt from A1 (pass it in `field_terms`). Quoted source text keeps its wording and punctuation.
- Every issue has four parts: the check ID, the location (section, paragraph number, the first words of the sentence), a severity, and a suggested fix. An issue without a fix is not reported.
- Severity: **critical** = the reader cannot follow the argument, or two parts of the report contradict each other; **major** = the argument can be followed but the passage costs the reader effort or weakens the section; **minor** = local wording; **suggestion** = optional.

## A. Wording

| ID | Look for | How | Leave alone when |
|---|---|---|---|
| A1 | A vague or inflated word (the list is `QE_VAGUE_TERMS`: delve, crucial, landscape, robust, comprehensive, leverage and others). Ask whether it is the most precise word here. | `qe_wording_flags` | It is a term of the field, or the literal sense is meant. |
| A2 | An em-dash aside that interrupts the sentence; a sentence held together by two or more semicolons; colon-lists repeated until the argument is in fragments. | `qe_wording_flags`, then reading | The items are comparable and the list makes them easier to compare. |
| A3 | A throat-clearing opener (`QE_OPENERS`: "It is important to note that", "When it comes to" and others). | `qe_wording_flags` | — |
| A4 | A sentence that says what the text is about to do instead of doing it ("This section will discuss…"). | `qe_wording_flags` | It is the roadmap sentence of an introduction or of a chapter opening. |
| A5 | A wordy phrase with a short equivalent (`QE_WORDY`: "due to the fact that" → "because"). | `qe_wording_flags` | — |
| A6 | A vague quantity or attribution ("many studies", "in recent years", "it is well known that"). The fix names the studies, the year, or the source. | `qe_wording_flags` | The sentence is followed at once by the named works. |
| A7 | "This", "these" or "it" as a subject with no clear antecedent. | `qe_wording_flags` gives sentence-initial cases; reading finds the rest | The antecedent is the subject of the sentence before. |
| A8 | A technical term used before it is defined. | reading | The term was defined earlier in the report. |
| A9 | Contractions, colloquial words, or a change of register inside a section. | `qe_wording_flags` (contractions), reading | — |
| A10 | Tense: what a single study found is in the past; what a method does, what is established and what the results mean are in the present; the procedure of the user's own experiments is in the past. Flag a change of tense with no reason inside a paragraph. | reading | — |
| A11 | An acronym that is used before its definition, never defined, or defined more than once. The abstract and the body each define their own. | `qe_acronym_report(paras, allow=...)` | The token is the name of a system, corpus or benchmark; add it to `allow`. |

## B. Sentence and paragraph shape

| ID | Look for | How |
|---|---|---|
| B1 | Lists and arguments that come in exactly three again and again. Two strong points are better than three with one padded. | `qe_style_stats` (`series_of_three` against `series_other`), then reading |
| B2 | A paragraph padded to fill space, or split or stretched to match its neighbours. | `qe_length_report` (`paragraph_outliers`), then reading |
| B3 | One concept under several names. Terms change only when the meaning changes. | reading |
| B4 | A contrast ("not X but Y", "while X, Y") used as a repeated frame, or one that sets up two options where there are more. | reading |
| B5 | Every paragraph, or every section, built to the same internal pattern. | `qe_style_stats` (`share_paragraphs_modal_sentence_count`), then reading |
| B6 | A sentence that carries too much and should be split; neighbouring fragments whose relation is clearer in one sentence. Sentence length is never varied for its own sake. | `qe_style_stats` (`share_sentences_over_40`), then reading |
| B7 | A paragraph that does not open with its claim. | reverse outline |
| B8 | A paragraph that has a claim and evidence but no sentence saying what the evidence shows. A closing link sentence is not required. | reading |
| B9 | Take the paragraph out: if nothing is lost, it should go; if only context is lost, it should be short; if the argument breaks, it carries weight and must be the clearest. | reverse outline |
| B10 | At any point the reader can say where they are, why this is here, and what to take away. In chapters that connect their sections, also where the text goes next. | reading |
| B11 | Each kind of section answers its reader's question: a review builds towards what is missing and does not summarize paper after paper; a method section shows why the results can be trusted; results lead with the finding; a discussion says what the finding means against the gap; a conclusion states the contribution. | reverse outline |
| B12 | A missing transition between adjacent sections. Only in chapters where the project notes do not switch it off. | reading |
| B13 | Length against the page budget: more than 10% off for the whole unit, more than 15% off for a section. | `qe_length_report(paras, words_per_page, budget_pages)` |

## D. Whole-document consistency

| ID | Look for |
|---|---|
| D1 | The report title and the chapter and section headings match what the text under them does. |
| D2 | Every sentence of the abstract is borne out by the body, with the same numbers. Quote each abstract sentence that the body contradicts or does not contain. `qe_number_check`. |
| D3 | What the introduction announces (question, scope, contributions) is what the conclusion says was done. |
| D4 | Every research question has an explicit answer. Give the place of each answer. |
| D5 | Every figure and table is mentioned in the text, and every mention has its figure or table. `qe_float_refs(path)`. |
| D6 | Within a task chapter, question → method → finding → implication can be traced. Report gaps, contradictions, and conclusions that go beyond what the results section shows. |
| D7 | The gap that the introduction states is prepared by the review; the stated purpose answers that gap and not another; a research question is worded the same wherever it appears. |
| D8 | Introduction: it opens wider than it needs to; prior work is listed and not synthesized; the purpose sentence is buried inside a paragraph; results are told in full before the results chapter. |
| D9 | Limitations are stated where the project notes say they belong. |
| D12 | The abstract has background, purpose, method, findings and implications; it can be read alone; it has no citations and no undefined acronym. |

## F. Figures and tables

| ID | Look for |
|---|---|
| F1 | A value shown in a figure or table is the value given in the text, and all series the text speaks about are there. |
| F2 | Both axes are labelled with units; a legend where there is more than one series; a caption that says what is shown; no text cut off or overlapping. |

## Dimensions

Give each a judgement of `meets`, `partly meets`, `does not meet` or `not assessed`, with the anchors in the text and one or two sentences of reason. No points, no totals, and a strength in one dimension does not cancel a failure in another.

| Dimension | Question | Applies to |
|---|---|---|
| Writing quality | Is the reasoning stated precisely enough to be read once and understood? (A, B1–B6; in the final check: terms and acronyms across chapters) | chapter check, final check |
| Argument coherence | Does each paragraph make one claim, and do the claims form one line of argument? (B7–B12, D) | chapter check, final check |
| Originality | Is the contribution, as the text states it, set apart from the prior work the text itself describes? | chapter check of a task chapter, final check |
| Methodological rigour | As written, can the design and the analysis carry the conclusions the chapter draws? | chapter check of a task chapter |

Evidence sufficiency is not judged here; see "What this step does not check".

## Style comparison

Chapter check only. Run `qe_style_stats` on the chapter and on each exemplar text named in the project notes, and put the numbers side by side: sentence length, share of long sentences, paragraph length, semicolons and em dashes per 1,000 words. A draft that lies outside the range of the exemplars on a measure is reported as an observation with the numbers. It is not an issue by itself; the user decides whether it matters.

## Report format

````
# Check report: <chapter N | final>, round <M>
Mode: <chapter check | final check>      Status: <closed | open (n critical, n major)>
Draft: <file>      sha256: <hash of the checked file>      Date: <date>
Checks fixed before reading: <IDs>      Not run: <IDs, with reason>
Reading pass by: <fresh sub-agent | the checker itself>

## Chapter checks                (final check only)
| Chapter | Last report | Round | Status | Changed since |

## Dimensions
| Dimension | Judgement | Anchors | Reason |

## Issues
| # | Check | Where | Severity | What | Suggested fix |

## Script candidates
| Check | Candidates | Kept |

## Style comparison              (chapter check only)
| Measure | Chapter | Exemplar 1 | Exemplar 2 | … |

## Reverse outline               (chapter check: one sentence per paragraph; final check: one per section)

## Across chapters               (final check only)
Research question as worded in each place; answers and where; announced against concluded; abstract sentences and numbers against the body; terms that change name.

## Outside this check
<notes for the user; no fixes>
````

## Rounds

- The checker never edits the draft. The report goes to the user; the fixes are made by the drafting step or by the user.
- A fix touches only what was flagged. New content is not added to answer a check unless the user approves it.
- Round 2 looks only at the issues of round 1 and at the passages that changed since; compare the two draft versions to find them.
- There are at most two rounds per chapter check and two for the final check. What is still open after round 2 is listed as open, and the user decides. A third round happens only if the user asks for it.
- If a fix that follows the final check rewrites more of a chapter than the flagged sentences, say so in round 2 and recommend a chapter check for that chapter. The user decides.

## Helpers loaded with this skill

`qe_load_draft`, `qe_wording_flags`, `qe_acronym_report`, `qe_float_refs`, `qe_length_report`, `qe_style_stats`, `qe_number_check` (and the small `qe_sentences`, `qe_strip_cites` they use), with the word lists `QE_VAGUE_TERMS`, `QE_OPENERS`, `QE_META`, `QE_WORDY`, `QE_VAGUE_REFS`, `QE_ACRONYM_ALLOW`. They read Markdown and LaTeX, use the standard library only, and each docstring states inputs and outputs. `qe_load_draft` leaves out HTML and LaTeX comments, so notes that the drafting step keeps in comments are not checked.

## Source

The checks were selected from the writing-quality, review and structure parts of the `academic-paper` skill (repository Imbad0202/academic-research-skills; its licence was not stated when it was imported) and reworded. Check IDs follow the inventory that was decided on: groups A, B, D, F and the procedure (G) were kept; the groups on claims and evidence (C) and citation mechanics (E), and the items D10 and D11, were left out.
