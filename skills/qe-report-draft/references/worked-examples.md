# Worked examples

The rules of this skill were worked out on pilot sections of a real thesis: the background section of chapter 1 (§1.1) and the opening and first sub-section of a literature review (§2.1, §2.1.1). The examples below keep the lessons and the kind of edit, but the text is **fictional**: it is written for the same invented thesis that `qe-question-list`'s `format.md` uses (site-robust bird sound classification for passive acoustic monitoring). Names, numbers and citations are invented and illustrate the form only.

Citation numbers are kept as numbers here, as the pilots were written. In new drafts use `[@key]` citations while testing (see SKILL.md, Output format).

Replace or extend these examples with paragraphs of your own thesis once you have approved drafts: the agent learns your standard best from your own text.

## 1. Final text of key paragraphs

### §1.1 Background and Motivation (two of its three paragraphs)
What it shows: a motivating first sentence (chapter 1 only), direct definitions, no numbers, no figures, paragraphs by function (why it matters; two challenges; why these sources of variation first).
> Birds are sensitive indicators of the state of a habitat, and their sounds are therefore a practical way to survey biodiversity without disturbing it. Passive acoustic monitoring records these sounds with autonomous recorders that stay in the field for weeks, and it produces far more audio than experts can listen to [1–3]. Bird sound classifiers are models that assign species labels to such recordings, and they are the basis of current monitoring pipelines, from the first screening of the audio to the species list of a site [4–6]. However, these classifiers are trained mainly on curated recordings from public archives, which are close-range and clean, whereas field recordings are distant, faint and mixed with wind, rain and insects [5, 7]. As a result, the species lists produced for a site do not match what experts hear there, as shown so far on a few tropical sites [8].
>
> Site-robust bird sound classification faces two challenges. First, classifiers rely on the background of a recording far more than on the call itself: when a species is recorded at an unfamiliar site, most tested models fall back on the species that are typical of that background [9, 10]. This background reliance, also described as shortcut learning or context bias [10, 11], affects detection as well, where faint calls are missed whenever the background differs from the training sites, although only a few evaluations have examined this side [12, 13]. Second, species labels are annotated inconsistently across corpora, as label sets, time resolution and protocols differ between them, so that a model trained on one corpus is scored on another against labels it was never given [14, 15].

### §2.1 opening (one paragraph and a roadmap)
What it shows: the topic sentence that defines and divides the field opens the paragraph on the two kinds of recording; the two kinds are contrasted in one paragraph; a numbered list; several benchmarks in one sentence followed by this thesis's own definition; the roadmap is the only other paragraph.
> Bird sound classification refers to the assignment of species labels to audio recordings [1], and it is divided in this thesis into the focal task and the soundscape task according to the kind of recording that is labelled [1–3]. A focal recording is made close to one bird that is singing or calling, and the corresponding task is clip classification, which assigns one species label to the whole clip. A soundscape recording, in contrast, is made by a recorder that is left in place, and the term typically refers to everything that the recorder picks up [3]. Its content is ordered by source into 1) biophony such as birds, insects and frogs, 2) geophony such as wind and rain, and 3) anthropophony such as traffic and machinery [4]. However, the boundary between the two kinds varies, as recent benchmarks treat insect and frog sounds as background noise [6–8] and some of them also treat distant birds as background [7, 8]. In this thesis, a soundscape recording is any recording in which the target call is not the loudest source, and each source defines a condition that current benchmarks evaluate [9–11].
>
> Based on this division, the rest of this section is organized as follows: Section 2.1.1 reviews how classifiers for focal recordings developed into models for soundscapes, Section 2.1.2 describes their architectures, and Section 2.1.3 reviews how background sounds are handled.

## 2. Before and after, with the lesson of each

### 2.1 Authors as subject  (rule A1)
**Lesson.** Make the term or the method the subject; the citation follows the claim.
- Before:

  > Smith et al. [3] describe a soundscape as everything that a recorder picks up, and order its content by source: biophony such as birds, insects and frogs, geophony such as wind and rain, and anthropophony such as traffic and machinery.
- After:

  > A soundscape recording, in contrast, is made by a recorder that is left in place, and the term typically refers to everything that the recorder picks up [3].

### 2.2 Numbered lists  (rule A2)
**Lesson.** A list whose items carry an explanation is numbered inside the sentence.
- Before: the same sentence as in 2.1.
- After:

  > Its content is ordered by source into 1) biophony such as birds, insects and frogs, 2) geophony such as wind and rain, and 3) anthropophony such as traffic and machinery [4].

### 2.3 Numbered lists (second case)  (rule A2)
**Lesson.** The same rule for three model types; each item keeps its relative clause and citation.
- Before:

  > Template matching made this possible by comparing each segment with reference calls of every species [16]. Hidden Markov models added the order of syllables within a song that template matching leaves out [17], and convolutional networks learned the features from the spectrogram and needed no templates at all [18].
- After:

  > Its main types are 1) template matching, which compares each segment with reference calls of every species [16]; 2) hidden Markov models, which add the order of syllables within a song that template matching does not model [17]; and 3) convolutional networks, which learn the features from the spectrogram and need no hand-made templates [18].

### 2.4 Roundabout sentence  (rules A3, A5)
**Lesson.** No clause as subject and no figure of speech; a plain connective and the evidence in the same sentence.
- Before:

  > Where the line between a focal and a soundscape recording falls is a matter of convention, and recent benchmarks draw it more narrowly. Benchmark A [6] and Benchmark B [7] set insect and frog sounds apart as noise and count distant birds as background. Benchmark C [8] also sets insects apart, but counts every audible bird as a target.
- After:

  > However, the boundary between the two kinds varies, as recent benchmarks treat insect and frog sounds as background noise [6–8] and some of them also treat distant birds as background [7, 8].
- Note: the first version spent three sentences on three benchmarks; the final text gives them in one sentence, and the next sentence states this thesis's definition.

### 2.5 Chopped sentences  (rules A4, F1)
**Lesson.** A definition and what follows from it go into one sentence; short sentences are not the same as concise logic. In the pilots, drafts with a mean of about 20 words per sentence were rejected as having no continuity.
- Before:

  > A template-matching system consists of separately made parts. Its detector marks the segments with high energy. Each segment is compared with reference calls. The species with the highest similarity is chosen [13].
- After:

  > For focal recordings, classification was first built from separately made parts: a detector marks the segments whose energy exceeds a threshold, and each segment is assigned the species whose reference calls it resembles most [13].

### 2.6 Chopped sentences (second case)  (rule A4)
**Lesson.** Join a fact to the sentence it belongs to with a colon or 'and'.
- Before:

  > Second, weakly labelled training removed the need for segment labels. The model is trained on recordings that are labelled per file only. It is applied to new sites without fine-tuning.
- After:

  > Second, weakly labelled training removed the need for segment labels: the model is trained on recordings that are labelled per file only, and it is applied to new sites without fine-tuning [22].

### 2.7 Over-long sentences  (rules A4, B2-4, F5)
**Lesson.** Cut what the sentence does not need, and check the word count and the mean sentence length by script before showing the draft. In the pilots, a first pass of §1.1 had almost twice the words of its one-page budget and a mean of about 50 words per sentence; the approved draft kept to the page with a mean of about 29.
- Before:

  > In a pipeline of a detector, a classifier trained on archive recordings and a species list for the site, only the loudest calls reach the classifier, so that faint and distant calls are lost [5, 7], whereas soundscape models receive the whole recording but still often confuse the background with the call [9, 10]. As a result, the species list does not fit the site: the same call is assigned another species when it is recorded in a different habitat, and a model that has seen only archive recordings cannot correct it, as shown so far on a few tropical sites [8].
- After:

  > However, these classifiers are trained mainly on curated recordings from public archives, which are close-range and clean, whereas field recordings are distant, faint and mixed with wind, rain and insects [5, 7]. As a result, the species lists produced for a site do not match what experts hear there, as shown so far on a few tropical sites [8].

### 2.8 Paragraph cut by length  (rules B1, B2, B4, F2)
**Lesson.** Divide by function in the argument; length is no reason to split or to refuse a merge, and a short sentence is not hung onto a neighbouring paragraph.
- Before (end of one paragraph | start of the next):

  > A focal recording is made close to one bird that is singing or calling, and the corresponding task is clip classification, which assigns one species label to the whole clip.  ¶  A soundscape recording is made by a recorder that is left in place, and the term typically refers to everything that the recorder picks up [3].
- After (one paragraph):

  > A focal recording is made close to one bird that is singing or calling, and the corresponding task is clip classification, which assigns one species label to the whole clip. A soundscape recording, in contrast, is made by a recorder that is left in place, and the term typically refers to everything that the recorder picks up [3].
- Note: in the final text the definition of the field, the two kinds of recording, the sources, the benchmark boundary and this thesis's definition form one long paragraph; the roadmap sentence is the second paragraph.

### 2.9 Motivating opening for chapter 1  (rules B2-1, B2-2)
**Lesson.** Chapter 1 (and only chapter 1) opens by saying why the matter is important; literature-review sections open with a definition or scope.
- Before:

  > Bird sounds carry more than species identity: besides the call itself, a field recording contains other animals, wind, rain and the noise of the site [1–4].
- After:

  > Birds are sensitive indicators of the state of a habitat, and their sounds are therefore a practical way to survey biodiversity without disturbing it.

### 2.10 Repeated words  (rule A6)
**Lesson.** An instance the user raised. Repeated words are changed only where the user points them out; the agent does not scan for them. Terms keep one name.
- Before:

  > Birds are a natural indicator of the state of a habitat, and their sounds are therefore also a natural indicator for surveys.
- After:

  > Birds are sensitive indicators of the state of a habitat, and their sounds are therefore a practical way to survey biodiversity without disturbing it.

### 2.11 'A term used in this report'  (rule B2-2a)
**Lesson.** Define directly; no 'a term used in this report' or 'is called ... in this report'.
- Before:

  > These pipelines are now built on bird sound classifiers, a term used in this report for any model that assigns species labels to audio, for focal recordings as well as for soundscapes [4–6].
- After:

  > Bird sound classifiers are models that assign species labels to such recordings, and they are the basis of current monitoring pipelines, from the first screening of the audio to the species list of a site [4–6].

### 2.12 Four sentences on one phenomenon reduced to two  (rules A2 (all five), B2-0, B2-3)
**Lesson.** Say one thing once; refer to a described phenomenon by its name; let the naming sentence move the argument; of two paired sides add only the new one; keep what later text uses; no mechanism in the introduction.
- Before (four sentences):

  > First, classifiers rely on the background of a recording far more than on the call itself: when a species is recorded at an unfamiliar site, most tested models fall back on the species that are typical of that background [9, 10]. This tendency is background reliance, in which the acoustic context outweighs the call, and it has also been described as shortcut learning or context bias [10, 11]. It holds back classification and detection alike, since most classifiers are trained on archive recordings whose background is correlated with the species [11]. In classification, the label follows where the call was recorded and not what was sung [9, 11], and in detection, faint calls are missed whenever the background differs from the training sites, although only a few evaluations have examined this side [12, 13].
- After (two sentences):

  > First, classifiers rely on the background of a recording far more than on the call itself: when a species is recorded at an unfamiliar site, most tested models fall back on the species that are typical of that background [9, 10]. This background reliance, also described as shortcut learning or context bias [10, 11], affects detection as well, where faint calls are missed whenever the background differs from the training sites, although only a few evaluations have examined this side [12, 13].

### 2.13 Report → thesis  (rule A7)
**Lesson.** The text calls itself a thesis.
- Before:

  > ..., and it is divided in this report into the focal task and the soundscape task according to the kind of recording that is labelled [1–3].
- After:

  > ..., and it is divided in this thesis into the focal task and the soundscape task according to the kind of recording that is labelled [1–3].

### 2.14 Two conclusions kept apart  (rule D7)
**Lesson.** If readers can merge two conclusions into one, state them separately.
- Before:

  > However, current benchmarks have not yet shown this advantage.
- After:

  > However, current benchmarks show that soundscape models are still weak on faint calls and are not yet better than a pipeline of a detector and a clip classifier on long recordings.
- Note: in the pilot, every blind reading of the earlier drafts summarized the paragraph as one merged claim that the sources did not make.

### 2.15 Summary sentence moved to where it is used  (rule B5)
**Lesson.** A surplus summary sentence leaves the opening and goes where it is used.
- Before (in the §2.1 opening):

  > The focal task and the soundscape task also differ in their output: clip classification outputs one species label, whereas a soundscape task outputs 1) the list of species present, 2) time-stamped detections, or 3) call counts per species [2].
- After: the same sentence, without "also", as the second sentence of §2.1.1, where the development of both tasks is told.

## 3. Mean sentence length across the pilot drafts

| Draft | Mean words per sentence | The author's verdict |
|---|---|---|
| first draft | about 23 | authors as subject, long lists, roundabout sentences |
| second and third drafts | about 20 | "every sentence is so short, there is no continuity" |
| fourth draft | about 32 | not judged separately |
| fifth draft | about 32 | "feels quite good" |
| the exemplar documents | about 24–28 | |
| **target range** | **28–35** | stated by the author; a mean above 35 is allowed |

The splitter of `qe_draft_sentence_stats` also ends a sentence before a lower-case name (for example a model name written in lower case), so its counts can differ slightly from another splitter on the same text. Set your own target in `project-notes.md`.
