# qe-thesis-skills

Six agent skills for working out and writing a PhD Qualifying Examination (QE) report or a thesis together with an AI agent: from the first discussion of a chapter, to an evidence page your supervisor can review, to drafting the prose section by section and checking it.

> **What these skills are, and what they are not.**
> They are skills for working out a QE report or thesis *with* an AI agent. They are **not** skills that write a QE report or thesis for you.
> You take part in every step and you make every decision: what each chapter argues, which questions stay, when a pass is final, which references hold, which figures your supervisor sees, and, once drafting starts, the order of each section's questions and the one-sentence answer to every sub-question before any prose is written. The agent carries out the time-consuming work in between — searching for references, checking metadata and quotes against the sources, proofreading the question list for consistency, cropping figures and tables, turning the answers you approved into prose by the writing rules you agreed, checking that prose against the sources and for readability — and reports back so that you can decide.
>
> **这套 skill 是什么、不是什么。** 它是和 AI agent 一起把 QE / Thesis 想清楚、写出来的 skill，不是替人写 QE / Thesis 的 skill。全程需要人深度参与，所有决定都由人来做：每章论证什么、留哪些问题、哪些文献站得住、导师看哪些图；起草时，每一节的问题顺序和每个子问题的一句话回答，也都由你定了才动笔。AI agent 只帮忙执行耗时的检索、确认、校对、裁切，以及按你批准的回答和你定的写作规则起草、核对、检查正文，做完报告给人，由人决定。

## Workflow and gates

**[Open the interactive workflow map →](https://pengyizhou.github.io/qe-thesis-skills/)** (中文 / English)

The map shows the eight steps, the 33 gates between them, who passes each gate (you, the agent's own check, a script, or an independent sub-agent), and where a failed gate sends the work back. It also has a tutorial on the constraints for the literature-review chapter.

| Step | Skill | What it leaves |
|---|---|---|
| 1. Pass A: main questions per chapter, after a discussion of the flow | `qe-question-list` | main questions per chapter, approved by you |
| 2. Pass B: sub-questions at an agreed grain, overlaps merged | `qe-question-list` | the question list, finalized by you |
| 3. References: discovery per main question, metadata check, two-tier full-text reading, quote check | `qe-references` | bibliography, verification table, claims table, reference notes |
| 4. Consolidation: you decide every sub-question whose premise the reading did not support | `qe-references` → `qe-question-list` | final question list with reference tags |
| 5. Slide assets: figures and tables behind each main question | `qe-slide-assets` | assets CSV and crops |
| 6. Evidence page for your supervisor | `qe-evidence-page` | the page |
| 7. Drafting, one sub-section at a time: order check and one-line answers (you decide at both), writer sub-agent, script checks, blind reading, fact check against the full texts | `qe-report-draft` | a draft per sub-section with an exact report |
| 8. Quality check: a chapter check per drafted chapter, then a final check on the assembled report | `qe-report-check` | check reports with located issues and suggested fixes; the draft is never edited |

## Before anything goes to your supervisor

Run an automatic check first: [supervisor-agent](https://github.com/FabianRitter/supervisor-agent) by Fabian Ritter Gutierrez simulates supervisor feedback, calibrated on Prof. Chng Eng Siong's six-step thesis writing method. Its `list-of-questions` skill reviews a chapter-by-chapter question list with page budgets, which is what steps 1–2 here produce, for the structural points a supervisor raises: sections that go from broad to narrow, page budgets that add up, an explicit mapping from the literature review to the contribution chapters, and one-clause questions. Use it on the Pass A export before you show it to your supervisor (M1 on the map), and on the finalized list. See its README for setup.

Where its advice on the literature review differs from `qe-question-list`, follow `qe-question-list`. supervisor-agent asks for research gaps at the end of each literature sub-section and for a history-and-relevance question in every sub-section; here, gap statements belong to chapter 1 and to each task chapter's introduction, and history sits in one evolution sub-section per section of the review.

## What is in this repository

| Path | What it is |
|---|---|
| `skills/qe-question-list/` | Five-stage discussion that turns a report into a chapter-by-chapter question list, in two passes (main questions, then sub-questions). `references/` holds the output format with a fictional worked example, discussion probes per chapter type, and a template for your own storyline. |
| `skills/qe-references/` | The reference step: discovery with sub-agents, de-duplication, metadata check against Crossref and arXiv, full-text reading in two tiers, quote matching against the PDF text, open checks that only you can clear. `kernel.py` holds the helper functions. |
| `skills/qe-slide-assets/` | Chooses, crops and reviews the figures and tables a supervisor needs for each main question, and writes the assets CSV. `kernel.py` holds the cropping helpers. |
| `skills/qe-evidence-page/` | Builds the supervisor-facing evidence page: one card per main question, evidence folded under each sub-question, references per card. |
| `skills/qe-report-draft/` | Drafts the thesis one sub-section at a time from the question list, its references, full texts and planned figures and tables. `references/writing-rules.md` holds the writing rules with their status, `references/worked-examples.md` before/after edits (for a fictional thesis), `references/writer-subagent-task.md` the task for the writer sub-agent, `kernel.py` the script checks, the LaTeX and table helpers. `scripts/` and the two `gemini-agent-*.md` files are an external-writer route that was tried once and is not in use. |
| `skills/qe-report-check/` | Quality check of drafted prose, run after drafting: wording, sentence and paragraph shape, whole-document consistency, figures, and a style comparison with exemplar theses. Writes a report; never edits the draft. `kernel.py` holds the script pass (standard library only). |
| `agent-profile/QE_QUESTION_LIST.md` | Description and instructions for a dedicated question-list coach agent. |
| `docs/index.html` | The interactive workflow map, published with GitHub Pages. |

### Files you fill in yourself

Five files ship as templates. The skills read them and, with your agreement, write what you decide into them as you go; they hold your own thesis's context and state, not rules of the skills.

- `skills/qe-question-list/references/storyline-context.md` — your storyline, tasks, chapter structure, fixed terms and supervisor guidance.
- `skills/qe-references/references/project-notes.md` — your reference folder, naming, numbering and the state of your collection.
- `skills/qe-slide-assets/references/project-notes.md` — your asset folders and the state of the assets table.
- `skills/qe-report-draft/references/project-notes.md` — words per page of your template, your sentence-length target, the figure and table plan, section decisions, open items, and source notes found wrong.
- `skills/qe-report-check/references/project-notes.md` — your chapter types, the checks you switch off, page budgets and exemplar theses.

The writing rules (`skills/qe-report-draft/references/writing-rules.md`) are defaults that one author agreed with the agent; go through them with the agent before the first draft and record what you change in the drafting project notes. Add your own approved paragraphs to `worked-examples.md` as you go.

Optionally, a complete question list from a peer (used with their permission) can be saved as `skills/qe-question-list/references/example-question-list.md` as a standard for granularity. None is included here.

## Installing

Each folder under `skills/` is one skill; keep the folder name as the skill name and keep `kernel.py` at the skill's root.

- **Claude Science**: open **Capabilities → Skills**, click **Add skill**, and choose one of:
  - **Import from GitHub** — add the skills from this repository (`pengyizhou/qe-thesis-skills`).
  - **Upload a skill** — zip one folder under `skills/` (for example `skills/qe-references/`, with its `kernel.py` and `references/`) and drop the `.zip`; repeat for each of the six skills. Uploading `SKILL.md` alone would leave out the helper code and reference files.

  After adding them, check that the six `qe-` skills are switched on in the Skills list. If you work with a restricted specialist (such as the question-list coach in `agent-profile/`), attach the skills to it under **Specialists** as well.
- **Claude Code**: copy the six folders into `~/.claude/skills/` (or a project's `.claude/skills/`).
- **Other agent workspaces**: give the folders to an agent there and ask it to create each skill from its folder. A restricted agent profile needs each skill attached before it can load it.

The `kernel.py` helpers need PyMuPDF (`pymupdf`), Pillow and pandas in the Python environment. `qe-report-draft` is written for Claude Science: it dispatches the writer with `host.delegate` and the blind reading with `host.reasoning_model()`; in another workspace, use that agent's own sub-agent tool for these two steps.

## State of testing

- `qe-question-list`: in regular use since November 2026.
- `qe-references`: helpers tested on a 197-entry bibliography (parsing), a 14-entry metadata sample, and quote matching on real page-marked texts. Not yet run end to end; the sub-agent task texts have not been used as written.
- `qe-slide-assets`: the automatic crop agreed with 207 hand-reviewed crops within 10 points in 137 cases, within 25 points in 24, was clearly wrong in 40 and found nothing in 6. Every crop still has to be viewed.
- `qe-evidence-page`: in use for one report.
- `qe-report-draft`: in use for one thesis since late November 2026 (introduction and literature review). The rules come from pilot sections written by the lead agent; the writer sub-agent has drafted the sections since. Rewriting the task chapters from the author's papers has not been tried. The external-writer runner was never run against its CLI.
- `qe-report-check`: the helpers are tested on drafted sections; a complete chapter check and the final check have not yet been run end to end.

## License

Released under the NANYANG TECHNOLOGICAL UNIVERSITY - NTUITIVE PTE LTD Dual License Agreement: free for non-commercial use (teaching, academic research, personal experimentation); commercial use needs a separate license. See [`LICENSE`](LICENSE). For a commercial license, contact yizhou004@e.ntu.edu.sg.
