# Writing rules (full text)

These are the writing rules of the drafting step in full. They were worked out between one PhD student and a drafting agent on pilot sections of a real thesis: first a literature-review section (§2.1 opening and §2.1.1), then the background section of the introduction (§1.1). The task chapters (chapters 3 and 4), which start from the author's own papers, have not been piloted, and the rules may need additions there.

The example sentences marked "Do not write" and "Write" are **fictional**: they are written for the invented thesis used throughout these skills (site-robust bird sound classification), and they show the form, not facts. Your thesis-specific decisions (numbers, section decisions, open items) belong in `project-notes.md`.

**Status labels.** Every rule carries the label of how it was settled in the pilots:

- **[stated by the user]**: the author proposed or confirmed the rule explicitly.
- **[not yet confirmed]**: the agent has been using it and the author has not objected, but it was not confirmed item by item.
- **[awaiting the user's confirmation]**: proposed by the agent, put to the author, no answer yet.

In your own use, these are defaults. Confirm or change them with the agent at the start, and record each change, dated, in `project-notes.md`; the agent applies the rules as recorded there and says which unconfirmed rules a draft depended on.

## A. Wording

1. **Authors are not the subject of a sentence.** [stated by the user]
   - A term: first say what it is, then what it usually refers to; the citation follows the claim.
   - A method: use the method's name or type as the subject. Names of systems and benchmarks may be the subject.
   - Do not write: `Smith et al. [3] describe a soundscape as everything that a recorder picks up ...`
   - Write: `A soundscape recording ... is made by a recorder that is left in place, and the term typically refers to everything that the recorder picks up [3].`

2. **A list whose items carry an explanation is numbered inside the sentence.** [stated by the user]
   - Write it as `1) ..., 2) ..., and 3) ...`.
   - Example: `Its content is ordered by source into 1) biophony such as birds, insects and frogs, 2) geophony such as wind and rain, and 3) anthropophony such as traffic and machinery [4].`
   - A list of short nouns is not numbered (for example the names of four separate tasks). [stated by the user]

3. **No roundabout sentences.** [stated by the user]
   - No clause as the subject, no figures of speech; use simple logical connectives (However, In contrast, First / Second, Therefore, Likewise).
   - Do not write: `Where the line between a focal and a soundscape recording falls is a matter of convention, and recent benchmarks draw it more narrowly.`
   - Write: `However, the boundary between the two kinds varies, as recent benchmarks treat insect and frog sounds as background noise [6–8] ...`

4. **Do not chop related content into short sentences; keep continuity.** [stated by the user]
   - A definition and what follows from it go in one sentence, joined by a connective or a relative clause.
   - Do not write: `A focal recording is made close to one bird that is singing or calling. The focal task is clip classification, which assigns one species label to the whole clip.`
   - Write: `A focal recording is made close to one bird that is singing or calling, and the corresponding task is clip classification, which assigns one species label to the whole clip.`
   - **The target range of the mean sentence length is 28–35 words.** [stated by the user] In the pilots, the draft the author approved had about 32 words per sentence; the drafts rejected as having no continuity had about 20. After every draft, count with the script and report the figure. A mean above 35 words is allowed: 28–35 stays the target, but sentences are not split only to bring the number back under 35. Set your own range in `project-notes.md`.
   - The reverse also holds: do not force a join. Two things with no logical relation are not joined into one sentence with 'and'.

5. **Several references that show the same thing go into one sentence.** [stated by the user]
   - State the problem, then give this work's definition or position; do not go through the papers one by one.
   - Example: three benchmarks in one sentence, `recent benchmarks treat insect and frog sounds as background noise [6–8] and some of them also treat distant birds as background [7, 8]`, and the next sentence gives this work's definition.

6. **Repeated words follow the author's preference: they are changed only where the author points them out.** [stated by the user; an earlier, broader wording, "neighbouring sentences do not repeat the same content word", was withdrawn]
   - The agent does not scan for repeated words and does not reword a sentence for repetition unasked; it changes the places the author names.
   - Do not write: `Birds are a natural indicator of the state of a habitat, and their sounds are therefore also a natural indicator for surveys.`
   - Write: `Birds are sensitive indicators of the state of a habitat, and their sounds are therefore a practical way to survey biodiversity without disturbing it.`
   - Terms are not varied: one concept has one word throughout the text.
   - The scanning script (`qe_draft_repeats`) is kept and is run only when the author asks for a scan.

7. **In the text the work calls itself a thesis, never a report.** [stated by the user] Write `this thesis`, `In this thesis`; the title of the outline section is `Thesis Outline`. If your document is a report, change this rule and the banned-phrase list of `qe_draft_banned` together.

## A2. Removing redundancy [stated by the user: proposed by the agent, confirmed]

Generalized from compressing four sentences of §1.1 on one phenomenon into two (worked example 2.12):

> First, classifiers rely on the background of a recording far more than on the call itself: when a species is recorded at an unfamiliar site, most tested models fall back on the species that are typical of that background [9, 10]. This background reliance, also described as shortcut learning or context bias [10, 11], affects detection as well, where faint calls are missed whenever the background differs from the training sites, although only a few evaluations have examined this side [12, 13].

1. **Say one thing once.** If a sentence on the phenomenon, a definition sentence and an example sentence say the same thing, keep one. How to check: write down for each sentence "what it adds"; delete the sentences for which nothing can be written.
2. **Once the sentence before has described the phenomenon, the next sentence refers to it by its name** (`This background reliance, ...`) and does not restate the phenomenon as a definition.
3. **The sentence that introduces a name also moves the argument forward.** Do not spend a sentence only on naming.
4. **Of two paired sides, do not repeat the side already covered; add only the other side** (`affects detection as well`).
5. **Keep or cut by whether later text uses it.** If the next section needs the name and "it exists on both sides", these two points stay; an explanation that later text does not use is deleted, or moved to the section that deals with it.

## B. Paragraphing

1. **Divide paragraphs by their function in the argument, and make sure each follows logically from what precedes it.** [stated by the user]
   - This rule replaces an earlier "one concept, one paragraph".
2. **Sub-questions of the same level go in the same paragraph; paired concepts are written together as a contrast.** [stated by the user]
   - Example: the definitions of focal and soundscape recordings are in the same paragraph, and the second is joined with `A soundscape recording, in contrast, ...`.
3. **A sentence whose only job is to lead into what follows is the topic sentence of that paragraph; it is not a paragraph of its own.** [stated by the user]
   - Example: the sentence that defines and divides bird sound classification is the first sentence of the paragraph on the two kinds of recording.
4. **Length is not a reason to split a paragraph, and a sentence is not attached to a neighbouring paragraph because it is short.** [stated by the user]
5. **A surplus summary sentence does not go into the opening; it goes where it is actually used.** [stated by the user]
   - Example: the sentence on the outputs of the two tasks moved from the §2.1 opening to the second sentence of §2.1.1.
6. **What has been said elsewhere is not repeated here.** [stated by the user; one instance in the pilots]
   - Example: a point argued in the introduction (why one source of variation is left out of the thesis) is not written again in the literature review.

## B2. Per-chapter rules

0. **The introduction does not explain mechanisms.** [stated by the user] Chapter 1 says only what the phenomenon is, how serious it is and what follows from it, not why it arises; causes and mechanisms go to chapter 2 or to the task chapters. A "why" about importance, choice and scope may stay (why it matters, why these two come first, why something is not done). The same rule is in the `qe-question-list` skill.
1. **Chapter 1 opens with a motivating sentence.** [stated by the user] First say why the matter is important, then go into the content. Example: `Birds are sensitive indicators of the state of a habitat, and their sounds are therefore a practical way to survey biodiversity without disturbing it.` Do not start with an unmotivated statement such as `Bird sounds carry more than species identity: ...`.
2. **This motivating style is used in chapter 1 only.** [stated by the user] Each literature-review section still opens with a definition or a scope.
   2a. **In §1.1, define directly; do not write `a term used in this report for ...`, `is called ... in this report` or similar explanations.** [stated by the user] Example: `Bird sound classifiers are models that assign species labels to such recordings, and they are the basis of current monitoring pipelines, from the first screening of the audio to the species list of a site.` A name for a phenomenon introduced by this thesis is given the same way (`This tendency is background reliance, ...`) [awaiting the user's confirmation].
3. **Numbers follow the function of the sentence, not the section.** [stated by the user]
   - Opening sentences, lead-in sentences and roadmap sentences carry no numbers. They state the line of the text and usually have no specific citation.
   - Sentences that summarize or classify (one sentence on several works, a grouping of works, a trend) carry no numbers; results are given in words (example: `most tested models fall back on the species that are typical of that background`).
   - A sentence that details one work or one result may carry a number, when the number itself is the evidence for the claim of the paragraph and its conditions are stated (which data, compared with what).
   - All sentences of a background section such as §1.1 are usually of the first two kinds, so it has no numbers.
   - A summary of the thesis's own work: if it is written in the manner of an abstract (it reports results), it has numbers; if it only introduces the contributions, it has none.
4. **The background section keeps to its budget (one page in the pilots).** [stated by the user] **When any draft is over budget, compress first, do not relax the budget by default, and declare which places were compressed.** [stated by the user as a general rule] Report words and approximate pages with every draft.

## C. Process

1. **No separate paragraph plan.** [stated by the user] The Pass A main questions are the paragraph units; for each main question add only one thread line (what connects the answers of its sub-questions into one argument), worked out while writing.
2. **Before writing each section, confirm the order first.** [stated by the user] List the section's questions in their current order; the agent points out where it does not read through; the user decides the order. Reason: when the Pass A questions were arranged, order was not considered.
   2a. **Once the order is fixed, first answer each sub-question in one short sentence, then write paragraphs.** [stated by the user]
   - Purpose: to tighten the sub-questions. From the questions alone it is hard to tell whether two sub-questions overlap; the answers show it.
   - How: list each sub-question in the confirmed order, followed by a one-sentence answer (the claim itself, not "this will discuss ..."). No full paragraphs at this step.
   - The user judges which sub-questions have overlapping answers (merge or delete) and where there is a logical gap (two neighbouring answers do not connect, so a question must be added or the order changed).
   - The agent at the same time marks the overlaps and gaps it sees, and the sub-questions that the present materials cannot answer, for the user's reference; the user decides.
   - After the user's judgement, update the question list, and only then write the text.
3. **When the structure changes, update the question list at the same time,** and add a dated record in its Pass notes. [stated by the user]
4. **The final output is LaTeX in the university's thesis template, and the skill is written for LaTeX; during testing use Markdown first.** [stated by the user]
5. **The task chapters start from the text of the author's own papers,** rewritten on that basis into the conventions of the thesis, not generated anew from the claims. [stated by the user]

## D. Other practices (seven rules, all confirmed) [stated by the user]

1. How the exemplars are used: take as the model the passages of the exemplar documents (named in `project-notes.md`) that tell a line of development; do not imitate their passages that list one paper after another.
2. The first sentence of a paragraph states the paragraph's point and its relation to the paragraph before.
3. Sub-questions are not answered one by one in order; each answer is placed where the thread needs it.
4. Numbers appear only where they support a claim. Test: delete the number; if the claim is weaker without it, keep it, otherwise delete it.
5. Qualifiers appear only where the question list has `[check: caveat]`; content tagged `[check: own framing]` is written as this work's own statement and not attributed to others.
6. The literature review (chapter 2) has no closing question, no gap statement, no "why this thesis does it this way".
7. If readers could easily read two conclusions of a claim as one, write the two conclusions out separately. Example (worked example 2.14): "soundscape models are still weak on faint calls" and "they are not yet better than a pipeline on long recordings" are two statements.

## E. Checks after writing

1. **Blind reading:** a reader who sees only the text and has not seen the question list gives, paragraph by paragraph, the point, stray sentences, hard-to-read sentences, and places where neighbouring sentences do not connect.
2. **Fact check:** numbers and attributions are checked against the full texts of the cited papers. The notes in the reference-check table cannot be used directly as facts.
3. **Report truthfully:** sentences changed after the blind reading and not read again are listed one by one; which of the flagged problems were changed and which were not is written only after checking item by item against the original list.
4. **Coverage check:** whether all sub-questions of the section are written, and whether all references attached to them are used; anything not written or not cited needs a reason.
5. The quality check after the draft is the separate skill `qe-report-check`.

## F. The agent's own mistakes in the pilots (avoid them when writing)

1. Carried out "logical connections should be concise" as "sentences should be short", and cut the content of one sentence into three.
2. Twice decided paragraphs by length: first attached a definition to the end of the paragraph before, later refused to merge paragraphs because "the merged paragraph is long".
3. When reporting the blind-reading result, counted a sentence to which only "Likewise," had been added as rewritten, and counted a sentence that had not been flagged as left unchanged.
4. Added a sentence that was not in the question list and later deleted it. Before adding a sentence, say so.
5. Wrote the first pass of the background section at almost twice its one-page budget with a mean sentence length near 50 words. Before handing in a draft, compute the word count and sentence length with the script; if the draft is over budget or the mean is under 28 words, revise first, while a mean above 35 alone needs no revision.

## I. Figures and tables

1. **Every figure of the thesis is drawn by the author; no figure is taken from a paper as it is.** [stated by the user] The figures and tables of each chapter are listed in a figure and table plan (named in `project-notes.md`). Figures may be redrawn; their information stays.
2. **Both ways of mentioning a figure or table are allowed**: `..., as shown in Figure X` and `Figure X shows / demonstrates ...`. [stated by the user] "Authors are not the subject of the sentence" covers authors, not figures or tables.
3. **Which figure or table to use follows the function of the passage.** [awaiting the user's confirmation]
   - A development told over time: a timeline.
   - An architecture or several approaches: a comparison diagram.
   - Several works compared on the same attributes (corpora, benchmarks, metrics): a summary table.
   - An opening that defines or divides a field may have one overview diagram; roadmap sentences and summarizing paragraphs have none.
   - The background section of chapter 1 has no figure. [stated by the user]
4. **One figure or table belongs to one main question**, recorded in the figure and table plan. [awaiting the user's confirmation]
5. **The text mentions it first, and it is placed after the first mention**, on the same page or the next. [awaiting the user's confirmation]
6. **The text does not repeat the content of a figure or table item by item**; it says what the reader should see in it. Whether a number of a table enters the text is decided by B2, rule 3. [awaiting the user's confirmation]
7. **Tables are typeset in LaTeX; a table is not included as an image.** [stated by the user] **A caption can be read alone and is a noun phrase**: no headline sentence from a slide or evidence page and no page notes such as `Own table` or `This figure serves this question and the next`. [the caption part is awaiting the user's confirmation]
8. **Process**: at the order check, list the figures and tables of the sub-section (from the plan) with the main question of each, and the user confirms them; while testing in Markdown, one placeholder line marks the position. [awaiting the user's confirmation]
9. **A section is drafted from its question list and its figures and tables together.** [stated by the user] Before the order check, load the questions of the section and the figure and table files of the section (SVG, draw.io, PDF), read what they contain, and decide the text with both in view: which answers a float already carries, where each float is mentioned, and whether the names and numbers of the text agree with the float.

## J. Who writes [stated by the user]

1. **The text is written by a Claude Science sub-agent** that works with the full rules of this file and the approved one-line answers.
2. **An external writer was tried and withdrawn.** For one trial the text was written by Gemini through the Antigravity CLI (a custom agent with its own system prompt, called from the author's terminal by `scripts/qe_gemini_draft.py`), with the one-line answers withheld so that the writer would not merely copy them. The author judged the result poor and returned to the sub-agent the same day. The runner and its agent files stay in the skill, unused; see SKILL.md.
