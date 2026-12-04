"""Helpers for the qe-report-draft skill. Standard library only. Every public name starts with qe_draft_.
Each docstring states inputs and outputs. They read Markdown (the testing stage) and simple LaTeX."""
import re
import statistics

QE_DRAFT_ABBREV = ("et al.", "e.g.", "i.e.", "Fig.", "Figs.", "Eq.", "Eqs.", "Sec.", "vs.", "cf.", "resp.", "approx.", "No.")

QE_DRAFT_BANNED = (r"\ba term used in this report\b", r"\bis called\b[^.;]{0,60}\bin this report\b",
                   r"\bin this report\b", r"\bthis report\b", r"\b(?:the|our) report\b", r"\bReport Outline\b")

QE_DRAFT_STOPWORDS = (
    "a", "about", "above", "after", "again", "against", "all", "almost", "along", "already", "also", "although",
    "always", "among", "an", "and", "another", "any", "are", "around", "as", "at", "be", "because", "been",
    "before", "being", "below", "besides", "between", "both", "but", "by", "can", "cannot", "could", "did", "do",
    "does", "doing", "down", "during", "each", "either", "else", "even", "every", "first", "for", "from",
    "further", "had", "has", "have", "having", "he", "her", "here", "hers", "him", "his", "how", "however", "if",
    "in", "into", "is", "it", "its", "itself", "just", "least", "less", "like", "likewise", "many", "may", "might",
    "more", "most", "much", "must", "namely", "neither", "no", "nor", "not", "now", "of", "off", "often", "on",
    "once", "one", "only", "onto", "or", "other", "others", "otherwise", "our", "out", "over", "own", "per",
    "rather", "same", "second", "several", "shall", "she", "should", "since", "so", "some", "still", "such",
    "than", "that", "the", "their", "theirs", "them", "themselves", "then", "there", "therefore", "these", "they",
    "third", "this", "those", "though", "three", "through", "throughout", "thus", "to", "too", "two", "under",
    "until", "up", "upon", "us", "very", "via", "was", "we", "well", "were", "what", "whatever", "when",
    "whereas", "where", "whether", "which", "while", "who", "whom", "whose", "why", "will", "with", "within",
    "without", "would", "yet", "you", "your", "instead", "whereby", "four", "five", "ten",
)


def qe_draft_strip_cites(text):
    """Remove citations for counting: numeric `[12]`, `[1–3]`, `[7, 8]`, pandoc `[@key; @key2]`, LaTeX `\\cite{..}`,
    and Markdown emphasis marks. Returns the cleaned string with single spaces."""
    t = re.sub(r"\\cite\w*\{[^}]*\}", "", text)
    t = re.sub(r"\[(?:\d+(?:\s*[-,\u2013]\s*\d+)*|@[^\]]+)\]", "", t)
    t = re.sub(r"[*_`]", "", t)
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


def qe_draft_words(text):
    """Word tokens of `text` after citations are removed (whitespace split, the count the pilots used)."""
    return qe_draft_strip_cites(text).split()


def qe_draft_sentences(text):
    """Split a paragraph into sentences (citations kept). Common abbreviations (QE_DRAFT_ABBREV) do not end a
    sentence; a new sentence may start with an upper-case letter, a digit, a bracket or a lower-case system name
    such as 'wav2vec'. Returns a list of strings."""
    t = re.sub(r"\s+", " ", text).strip()
    for a in QE_DRAFT_ABBREV:
        t = t.replace(a, a.replace(".", "\u2024"))
    parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Za-z0-9\[(\"'])", t)
    return [p.replace("\u2024", ".").strip() for p in parts if p.strip()]


def qe_draft_load(path, part="A"):
    """Read a draft file and return its prose paragraphs as [{section, para, text}].
    If the file has a '## Part A' heading (the pilot layout: text in Part A, notes and checks after it), only
    that part is read; pass part=None to read the whole file. Headings set `section`; figure placeholders
    ('*[Figure ...]*', '![...]'), paragraphs wholly in italics (editorial notes), tables, rules, block quotes,
    HTML and LaTeX comments, code blocks and LaTeX floats are left out. LaTeX \\section-type commands are read
    as headings."""
    raw = open(path, encoding="utf-8").read()
    if part:
        m = re.search(r"(?m)^## Part " + re.escape(part) + r"\b.*$", raw)
        if m:
            rest = raw[m.end():]
            n = re.search(r"(?m)^## Part [A-Z]\b", rest)
            raw = rest[: n.start()] if n else rest
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"```.*?```", "", raw, flags=re.S)
    if path.endswith(".tex"):
        raw = re.sub(r"(?m)(?<!\\)%.*$", "", raw)
        raw = re.sub(r"\\begin\{(figure|table|equation|align|tabular)\*?\}.*?\\end\{\1\*?\}", "", raw, flags=re.S)
        raw = re.sub(r"\\(?:chapter|section|subsection|subsubsection)\*?\{([^}]*)\}", r"\n\n# \1\n\n", raw)
    out, section, n = [], "(start)", 0
    for block in re.split(r"\n\s*\n", raw):
        b = block.strip()
        if not b:
            continue
        if b.startswith("#"):
            section, n = b.lstrip("#").strip(), 0
            continue
        if b.startswith(("|", "![", "*[", "_[", ">")) or re.match(r"^[-*_]{3,}$", b):
            continue
        if re.fullmatch(r"\*[^*].*[^*]\*|_[^_].*[^_]_", b, flags=re.S):
            continue  # a paragraph wholly in italics is an editorial note, not text
        n += 1
        out.append({"section": section, "para": n, "text": re.sub(r"\s+", " ", b)})
    return out


def qe_draft_as_paras(x):
    """Accept a path, a plain string (paragraphs split on blank lines) or a list from qe_draft_load; return the list."""
    if isinstance(x, list):
        return x
    if isinstance(x, str) and "\n" not in x and x.endswith((".md", ".tex", ".txt")):
        return qe_draft_load(x)
    return [{"section": "(text)", "para": i + 1, "text": re.sub(r"\s+", " ", b.strip())}
            for i, b in enumerate(re.split(r"\n\s*\n", x)) if b.strip()]


def qe_draft_length(paras, words_per_page=430, budget_pages=None):
    """Words and pages. `paras`: path, text or qe_draft_load list. `budget_pages`: a number for the whole text or
    a dict {section heading: pages}. Words are counted without citations.
    Returns {total_words, total_pages, sections: [{section, words, pages, paragraph_words, budget_pages,
    over_budget_words}], ...}; `over_budget_words` is positive when the text is longer than its budget."""
    paras = qe_draft_as_paras(paras)
    secs = {}
    for p in paras:
        secs.setdefault(p["section"], []).append(len(qe_draft_words(p["text"])))
    rows = []
    for s, ws in secs.items():
        r = {"section": s, "words": sum(ws), "pages": round(sum(ws) / words_per_page, 2), "paragraph_words": ws}
        if isinstance(budget_pages, dict) and s in budget_pages:
            r["budget_pages"] = budget_pages[s]
            r["over_budget_words"] = round(sum(ws) - budget_pages[s] * words_per_page)
        rows.append(r)
    total = sum(r["words"] for r in rows)
    out = {"total_words": total, "total_pages": round(total / words_per_page, 2), "words_per_page": words_per_page,
           "sections": rows}
    if isinstance(budget_pages, (int, float)):
        out["budget_pages"] = budget_pages
        out["over_budget_words"] = round(total - budget_pages * words_per_page)
    return out


def qe_draft_sentence_stats(paras, target=None, by_section=False):
    """Sentence statistics without citations: {sentences, mean, median, longest, longest_sentence, lengths,
    in_target}. `target` is an optional (low, high) pair of words per sentence; `in_target` is then True or False (a mean above the
    range is allowed by rule A4 and is only reported).
    With by_section=True, returns {section: stats} plus the key '(all)'."""
    paras = qe_draft_as_paras(paras)

    def stats(ps):
        lens, sents = [], []
        for p in ps:
            for s in qe_draft_sentences(p["text"]):
                lens.append(len(qe_draft_words(s)))
                sents.append(s)
        if not lens:
            return {"sentences": 0}
        i = max(range(len(lens)), key=lambda k: lens[k])
        r = {"sentences": len(lens), "mean": round(sum(lens) / len(lens), 1), "median": statistics.median(lens),
             "longest": lens[i], "longest_sentence": sents[i][:120], "lengths": lens}
        if target:
            r["in_target"] = target[0] <= r["mean"] <= target[1]
        return r

    if not by_section:
        return stats(paras)
    out = {}
    for s in dict.fromkeys(p["section"] for p in paras):
        out[s] = stats([p for p in paras if p["section"] == s])
    out["(all)"] = stats(paras)
    return out


def qe_draft_norm_word(w):
    """Lower-case a token, drop punctuation and a possessive or plural 's' (helper of qe_draft_repeats)."""
    w = re.sub(r"[^A-Za-z0-9\-]", "", w.replace("\u2019", "'").split("'")[0]).lower().strip("-")
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    return w


def qe_draft_same_family(a, b):
    """True when two normalized words are the same word or derivatives (shared prefix of at least 5 letters and
    at least 70% of the shorter word), e.g. carrier/carries, respond/response, different/difference."""
    if a == b:
        return True
    if min(len(a), len(b)) < 5:
        return False
    k = 0
    for x, y in zip(a, b):
        if x != y:
            break
        k += 1
    return k >= 5 and k >= 0.7 * min(len(a), len(b))


def qe_draft_repeats(paras, whitelist=(), cross_paragraph=True):
    """Scan for the same content word (or a derivative) twice in one sentence or in two neighbouring sentences.
    `whitelist`: terms that are kept on purpose (rule: one concept, one word), e.g. ('bird', 'call',
    'soundscape', 'recording'); a whitelisted word and its derivatives are not reported. Stop words
    (QE_DRAFT_STOPWORDS), numbers and words under three letters are ignored. With cross_paragraph=True the last
    sentence of a paragraph and the first of the next (same section) count as neighbours.
    Returns a list of candidates {section, para, where ('same sentence' | 'neighbouring'), words, sentence}.
    A candidate is a prompt to look: intended contrasts ('short-term' / 'long-term') stay.
    Rule A6: run this only when the user asks for a scan; repeated words are changed only where the
    user points them out."""
    paras = qe_draft_as_paras(paras)
    wl = [qe_draft_norm_word(w) for w in whitelist]
    stop = set(QE_DRAFT_STOPWORDS)
    seq = []
    for p in paras:
        for s in qe_draft_sentences(p["text"]):
            toks = []
            for raw in qe_draft_strip_cites(s).split():
                w = qe_draft_norm_word(raw)
                if len(w) < 3 or w in stop or re.fullmatch(r"[\d\-]+", w):
                    continue
                if any(qe_draft_same_family(w, x) for x in wl):
                    continue
                toks.append((w, raw.strip(".,;:()[]\"'")))
            seq.append((p["section"], p["para"], s, toks))
    out = []
    for i, (sec, par, s, toks) in enumerate(seq):
        seen = set()
        for a in range(len(toks)):
            for b in range(a + 1, len(toks)):
                if toks[a][0] not in seen and qe_draft_same_family(toks[a][0], toks[b][0]):
                    seen.add(toks[a][0])
                    out.append({"section": sec, "para": par, "where": "same sentence",
                                "words": (toks[a][1], toks[b][1]), "sentence": s[:100]})
        if i + 1 < len(seq):
            sec2, par2, s2, toks2 = seq[i + 1]
            if sec2 != sec or (par2 != par and not cross_paragraph):
                continue
            seen2 = set()
            for w, r in toks:
                for w2, r2 in toks2:
                    if w not in seen2 and qe_draft_same_family(w, w2):
                        seen2.add(w)
                        out.append({"section": sec, "para": par, "where": "neighbouring",
                                    "words": (r, r2), "sentence": s[:60] + " || " + s2[:60]})
    return out


def qe_draft_author_subject(paras):
    """Scan for authors as the subject of a sentence: 'et al.' followed (after an optional citation or year) by a
    lower-case word, as in 'Smith et al. [1] describe ...'. Returns [{section, para, sentence}]."""
    paras = qe_draft_as_paras(paras)
    pat = re.compile(r"\bet al\.\s*(?:\[[^\]]*\]|\\cite\w*\{[^}]*\}|\(\d{4}\w?\))?\s*,?\s+(?:also\s+|further\s+)?"
                     r"(?!and\b|in\b|of\b|for\b|at\b|on\b|with\b)[a-z]+")
    out = []
    for p in paras:
        for s in qe_draft_sentences(p["text"]):
            if pat.search(s):
                out.append({"section": p["section"], "para": p["para"], "sentence": s[:120]})
    return out


def qe_draft_banned(paras, patterns=None):
    """Scan for phrases the rules exclude: 'a term used in this report', 'is called ... in this report',
    'in this report', 'this report', 'the/our report', 'Report Outline' (the text calls itself a thesis).
    `patterns`: optional regex tuple replacing QE_DRAFT_BANNED. Case-insensitive.
    Returns [{section, para, match, sentence}]; a shorter pattern inside a longer match is not repeated."""
    paras = qe_draft_as_paras(paras)
    pats = QE_DRAFT_BANNED if patterns is None else patterns
    out = []
    for p in paras:
        for s in qe_draft_sentences(p["text"]):
            spans = []
            for pt in pats:
                for m in re.finditer(pt, s, flags=re.I):
                    if not any(a <= m.start() and m.end() <= b for a, b in spans):
                        spans.append((m.start(), m.end()))
                        out.append({"section": p["section"], "para": p["para"], "match": m.group(0),
                                    "sentence": s[:120]})
    return out


def qe_draft_digits(paras):
    """For a section that must not contain numbers: list every digit outside citation brackets.
    Returns [{section, para, token, in_name, sentence}]; `in_name` is True when the digit is part of a name
    (letters attached, as in GPT-4o or wav2vec), which is not a result figure."""
    paras = qe_draft_as_paras(paras)
    out = []
    for p in paras:
        for s in qe_draft_sentences(p["text"]):
            for tok in qe_draft_strip_cites(s).split():
                if re.search(r"\d", tok):
                    clean = tok.strip(".,;:()\"'")
                    out.append({"section": p["section"], "para": p["para"], "token": clean,
                                "in_name": bool(re.search(r"[A-Za-z]", clean.replace("%", ""))),
                                "sentence": s[:100]})
    return out


def qe_draft_result_numbers(paras):
    """Numbers that may be result figures, grouped by paragraph, for the rule 'numbers follow the function of
    the sentence' (B2-3): opening, lead-in, roadmap, summarizing and classifying sentences carry none; a sentence
    that details one work or one result may carry a number when it is the evidence for the paragraph's claim.
    Left out: digits inside names (GPT-4o), in-sentence list markers '1)', numbers after Section/Figure/Table/
    Chapter/Equation and dotted section numbers (2.1.1), and a version number right after a name that itself has a digit (wav2vec 2.0); other version numbers
    (HuBERT 1.0) are listed and are dismissed by reading.
    Four-digit years are kept and marked kind='year'. Numbers written as words ('ten minutes') are not found.
    Returns [{section, para, n, numbers: [{token, kind ('number' | 'year'), sentence}]}], one row per paragraph,
    including paragraphs with no number. The script cannot tell the function of a sentence: read each sentence
    listed and decide whether it details one work."""
    paras = qe_draft_as_paras(paras)
    ref_words = {"section", "sections", "figure", "figures", "fig", "table", "tables", "chapter", "chapters",
                 "equation", "eq", "and", "to"}
    out = []
    for p in paras:
        row = {"section": p["section"], "para": p["para"], "numbers": []}
        for s in qe_draft_sentences(p["text"]):
            toks = qe_draft_strip_cites(s).split()
            in_ref = False
            for i, tok in enumerate(toks):
                clean = tok.strip(".,;:()\"'")
                low = clean.lower().rstrip(".")
                if not re.search(r"\d", tok):
                    in_ref = low in ref_words and (in_ref or low not in ("and", "to"))
                    continue
                if re.search(r"[A-Za-z]", clean.replace("%", "")):      # part of a name
                    in_ref = False
                    continue
                if re.fullmatch(r"\(?\d{1,2}\)[,;]?", tok):               # list marker 1)
                    continue
                if in_ref or re.fullmatch(r"\d+\.\d+\.\d+", clean):      # Section 2.1 and 2.2, 2.1.1
                    continue
                prev = toks[i - 1].strip(".,;:()\"'") if i else ""
                if re.fullmatch(r"\d+\.\d+", clean) and re.search(r"\d", prev) and re.search(r"[A-Za-z]", prev):
                    continue                                              # wav2vec 2.0
                kind = "year" if re.fullmatch(r"(19|20)\d\d", clean) else "number"
                row["numbers"].append({"token": clean, "kind": kind, "sentence": s[:100]})
        row["n"] = len(row["numbers"])
        out.append(row)
    return out



# ---------------------------------------------------------------------------------------------------------------
# Figures and tables (rule part I): the section's planned floats, what they contain, tables typeset from SVG
# ---------------------------------------------------------------------------------------------------------------

def qe_draft_floats(plan_csv, block=None, min_ratio=0.75):
    """Rows of the figure-and-table plan (a CSV with at least `main_question` and `file`; the user's file also has
    chapter, section, question_no, placement, type, file_pdf, file_drawio, title_on_page, caption_on_page, status,
    redraw, notes). With `block` (from qe_draft_block) only the rows of that block are returned, matched by the
    WORDING of the main question (difflib ratio >= min_ratio), because `section` and `question_no` of the plan can
    follow an older state of the question list. Each row gains `key` (file name without folder and extension),
    `matched_question` and `match_ratio`. Rows whose main_question starts with '(' (notes such as '(replaces ...)')
    are matched through their `question_no` to a row that did match."""
    import csv, difflib, os
    with open(plan_csv, newline="", encoding="utf-8") as f:
        rows = [dict(r) for r in csv.DictReader(f)]
    for r in rows:
        r["key"] = os.path.splitext(os.path.basename(r.get("file", "") or ""))[0]
    if block is None:
        return rows
    def norm(q):
        return re.sub(r"^(starter[^:]*:\s*)", "", re.sub(r"\*\*", "", q or "").strip(), flags=re.I).lower()
    qs = [l["question"] for l in block.get("lines", []) if l.get("bold")]
    out, nos = [], {}
    for r in rows:
        best, ratio = None, 0.0
        for q in qs:
            s = difflib.SequenceMatcher(None, norm(r.get("main_question")), norm(q)).ratio()
            if s > ratio:
                best, ratio = q, s
        if ratio >= min_ratio:
            r["matched_question"], r["match_ratio"] = best, round(ratio, 2)
            out.append(r)
            nos[r.get("question_no")] = best
    for r in rows:
        if r not in out and (r.get("main_question") or "").startswith("(") and r.get("question_no") in nos:
            r["matched_question"], r["match_ratio"] = nos[r["question_no"]], None
            out.append(r)
    return out


def qe_draft_float_sources(row_or_path):
    """Files that exist for one float: the plan row's `file`, `file_pdf`, `file_drawio`, and the files with the same
    stem and another extension next to them (.svg, .drawio, .pdf, .tex, .png). Returns {extension: path} plus
    `current`: the file to read for what the float contains NOW. For a plan row this is the draw.io file when the
    row names one (a redrawn figure: the .svg and .png of the same stem are then the old version), else the .svg,
    else the .pdf, else the .png. Read the row's `status` and `notes` as well; they say which file is current."""
    import os
    is_row = not isinstance(row_or_path, str)
    paths = [row_or_path.get(k) for k in ("file", "file_pdf", "file_drawio")] if is_row else [row_or_path]
    found = {}
    for p in [p for p in paths if p]:
        stem = os.path.splitext(p)[0]
        for ext in (".svg", ".drawio", ".pdf", ".tex", ".png"):
            if os.path.exists(stem + ext):
                found.setdefault(ext[1:], stem + ext)
        if os.path.exists(p):
            found.setdefault(os.path.splitext(p)[1][1:], p)
    order = ("drawio", "svg", "pdf", "png") if (not is_row or row_or_path.get("file_drawio")) else ("svg", "pdf", "png")
    for ext in order:
        if ext in found:
            found["current"] = found[ext]
            break
    return found


def qe_draft_svg_items(svg_path):
    """Text elements of an SVG with position and style: [{x, y, t, bold, fill, size}], in file order."""
    import xml.etree.ElementTree as ET
    root = ET.parse(svg_path).getroot()
    out = []
    def walk(el, inh):
        a = dict(inh)
        for k2 in ("fill", "font-weight", "font-size"):
            if el.get(k2):
                a[k2] = el.get(k2)
        for k2, v in re.findall(r"([\w-]+)\s*:\s*([^;]+)", el.get("style") or ""):
            a[k2] = v.strip()
        if el.tag.split("}")[-1] == "text":
            t = "".join(el.itertext()).strip()
            if t:
                def num(v):
                    try:
                        return float(re.match(r"-?[\d.]+", v).group(0))
                    except Exception:
                        return None
                out.append({"x": num(el.get("x") or ""), "y": num(el.get("y") or ""), "t": t,
                            "bold": a.get("font-weight", "") in ("700", "bold", "600"), "fill": a.get("fill", ""),
                            "size": a.get("font-size", "")})
            return
        for ch in el:
            walk(ch, a)
    walk(root, {})
    return out


def qe_draft_float_text(path):
    """The words a figure or table file contains, as a list of strings in reading order, so that the text of the
    thesis can be written against the float: .svg (text elements, top to bottom), .drawio (cell labels; compressed
    diagrams are inflated), .tex (commands removed), .pdf (needs PyMuPDF). A .png cannot be read here: look at it
    with host.view_image, or read the .svg / .pdf next to it (qe_draft_float_sources)."""
    import os
    ext = os.path.splitext(path)[1].lower()
    if ext == ".svg":
        items = [d for d in qe_draft_svg_items(path)]
        items.sort(key=lambda d: (d["y"] if d["y"] is not None else 0, d["x"] if d["x"] is not None else 0))
        return [d["t"] for d in items]
    if ext == ".drawio":
        import xml.etree.ElementTree as ET, base64, zlib, html, urllib.parse
        root = ET.parse(path).getroot()
        out = []
        for dg in root.iter("diagram"):
            models = list(dg.iter("mxGraphModel"))
            if not models and (dg.text or "").strip():
                raw = zlib.decompress(base64.b64decode(dg.text.strip()), -15).decode("utf-8")
                models = [ET.fromstring(urllib.parse.unquote(raw))]
            for mdl in models:
                for cell in mdl.iter():
                    v = cell.get("value") or cell.get("label")
                    if v:
                        v = re.sub(r"<br\s*/?>|</div>|</p>", " ", v)
                        v = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", v))).strip()
                        if v:
                            out.append(v)
        return out
    if ext == ".tex":
        s = open(path, encoding="utf-8").read()
        s = re.sub(r"(?m)^%.*$", "", s)
        s = re.sub(r"\\(cite|label|ref)\{[^}]*\}", " ", s)
        s = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", s)
        return [x.strip() for x in re.split(r"\\\\|&|\n", re.sub(r"[{}$~]", " ", s)) if x.strip()]
    if ext == ".pdf":
        try:
            import pymupdf
        except ImportError:
            raise RuntimeError("qe_draft_float_text: reading a PDF needs PyMuPDF (pip install pymupdf)")
        return [ln.strip() for pg in pymupdf.open(path) for ln in pg.get_text().split("\n") if ln.strip()]
    raise ValueError("qe_draft_float_text: cannot read text from %s; view the image or use the .svg/.pdf next to it" % ext)


def qe_draft_svg_table(svg_path):
    """Rebuild a table that was drawn as SVG text (the layout of the user's table figures: a title and a subtitle
    at the left margin, a header row, body rows whose cells are wrapped over several text lines, notes at the left
    margin below). Columns are the x positions of the header; a new row starts where the vertical gap is larger
    than 1.5 line pitches; wrapped lines are joined with a space, or with nothing after a hyphen.
    Returns {title, subtitle, header, rows, notes}; rows = [[{name, sub}, cell, cell, ...]], where `name` is the bold
    text of the first column and `sub` its non-bold lines (an author-year line or a remark)."""
    import collections
    items = [d for d in qe_draft_svg_items(svg_path) if d["x"] is not None and d["y"] is not None]
    items.sort(key=lambda d: (d["y"], d["x"]))
    x0 = min(d["x"] for d in items)
    grid = [d for d in items if d["x"] > x0]
    head_y = min(d["y"] for d in grid)
    header = [d for d in grid if d["y"] == head_y]
    cols = [d["x"] for d in header]
    body = [d for d in grid if d["y"] > head_y and d["x"] in cols]
    margin = [d for d in items if d["x"] == x0]
    top = [d["t"] for d in margin if d["y"] < head_y]
    ys = sorted(set(d["y"] for d in body))
    gaps = [b - a for a, b in zip(ys, ys[1:])]
    pitch = collections.Counter(gaps).most_common(1)[0][0] if gaps else 0
    starts = [ys[0]] + [b for a, b in zip(ys, ys[1:]) if b - a > 1.5 * pitch]
    def join(lines):
        s = ""
        for t in lines:
            s = t if not s else (s + t if s.endswith("-") else s + " " + t)
        return s
    rows = []
    for i, y0 in enumerate(starts):
        y1 = starts[i + 1] if i + 1 < len(starts) else float("inf")
        cells = []
        for ci, x in enumerate(cols):
            ds = [d for d in body if d["x"] == x and y0 <= d["y"] < y1]
            if ci == 0:
                cells.append({"name": join([d["t"] for d in ds if d["bold"]]), "sub": join([d["t"] for d in ds if not d["bold"]])})
            else:
                cells.append(join([d["t"] for d in ds]))
        rows.append(cells)
    return {"title": top[0] if top else "", "subtitle": top[1] if len(top) > 1 else "", "header": [d["t"] for d in header],
            "rows": rows, "notes": [d["t"] for d in margin if d["y"] > ys[-1]], "column_x": cols}


def qe_draft_tex_escape(s):
    """Escape plain text for LaTeX and turn the draft's own marks into commands: `[@key]` or `[@a; @b]` becomes
    `~\\cite{a,b}` (attached to the word before it), and a dagger or double dagger becomes \\tnote{a} or \\tnote{b}."""
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("§", r"\S{}"), ("·", r"\textperiodcentered{}")):
        s = s.replace(a, b)
    s = re.sub(r"\s*\[@([^\]]+)\]", lambda m: "~\\cite{" + ",".join(k.strip().lstrip("@") for k in m.group(1).split(";")) + "}", s)
    s = re.sub(r"\s*†", r"\\tnote{a}", s)
    s = re.sub(r"\s*‡", r"\\tnote{b}", s)
    s = re.sub(r"(?<![\w$])-(\d)", r"$-$\1", s)
    return s


def qe_draft_table_tex(table, widths, caption, label, name_cites=None, subs=None, keep_sub=None, notes=None,
                       font="\\tablefont", tabcolsep="4pt", source=""):
    """LaTeX for a table from qe_draft_svg_table: booktabs rules, left-aligned paragraph columns `L{fraction}` (the
    column type of the tables preamble in project-notes.md), threeparttable notes. The cell text is copied unchanged
    except for what the arguments name:
    `widths`: fractions of the text width, one per column, summing to 1.
    `name_cites`: {first-column name: BibTeX key}; the name gets its \\cite, and its author-year line is dropped.
    `subs`: {text as in the source: replacement}, applied to every cell and first-column name; write citations in
    the replacement as `[@key]`.
    `keep_sub`: {sub line as in the source: replacement} for first-column sub lines that stay (small type).
    `notes`: [(mark, text)], mark 'a', 'b' or '' (the source's dagger marks become \\tnote{a}, \\tnote{b}).
    Returns the LaTeX string. Check it with qe_draft_table_check and compile it before handing it over."""
    name_cites, subs, keep_sub, notes = name_cites or {}, subs or {}, keep_sub or {}, notes or []
    if len(widths) != len(table["header"]) or abs(sum(widths) - 1) > 1e-6:
        raise ValueError("qe_draft_table_tex: widths must have one fraction per column and sum to 1")
    def sub_all(s):
        for a, b in subs.items():
            s = s.replace(a, b)
        return s
    L = ["% typeset from " + source if source else "% typeset by qe_draft_table_tex", "\\begin{table}[tbp]", "\\centering", font,
         "\\setlength{\\tabcolsep}{%s}" % tabcolsep, "\\begin{threeparttable}", "\\caption{%s}" % qe_draft_tex_escape(caption),
         "\\label{%s}" % label, "\\begin{tabular}{" + "".join("L{%.2f}" % w for w in widths) + "}", "\\toprule",
         " & ".join(qe_draft_tex_escape(h) for h in table["header"]) + " \\\\", "\\midrule"]
    for ri, r in enumerate(table["rows"]):
        name, sub = r[0]["name"], r[0]["sub"]
        first = qe_draft_tex_escape(sub_all(name))
        if name in name_cites:
            first += " \\cite{%s}" % name_cites[name]          # breakable space: a narrow first column may need two lines
        if sub:
            if sub in keep_sub:
                first += "\\newline{\\scriptsize %s}" % qe_draft_tex_escape(keep_sub[sub])
            elif name not in name_cites:
                first += "\\newline{\\scriptsize %s}" % qe_draft_tex_escape(sub_all(sub))
        cells = [first] + [qe_draft_tex_escape(sub_all(c)) for c in r[1:]]
        L.append(" & ".join(cells) + " \\\\" + ("" if ri == len(table["rows"]) - 1 else "\\addlinespace"))
    L += ["\\bottomrule", "\\end{tabular}"]
    if notes:
        L.append("\\begin{tablenotes}[flushleft]\\scriptsize")
        L += [("\\item[%s] " % m if m else "\\item[] ") + qe_draft_tex_escape(t) for m, t in notes]
        L.append("\\end{tablenotes}")
    L += ["\\end{threeparttable}", "\\end{table}", ""]
    return "\n".join(L)


def qe_draft_table_check(table, tex):
    """Compare the words of a typeset table (between \\toprule and \\bottomrule, commands and citations removed) with
    the words of its source (header and cells of qe_draft_svg_table). Returns {source_words, table_words,
    only_in_source, only_in_table}; every word in the two lists must be one the arguments of qe_draft_table_tex
    explain (an author-year line replaced by \\cite, a named substitution). Notes are not compared."""
    import collections
    body = tex[tex.index("\\toprule"):tex.index("\\bottomrule")]
    body = re.sub(r"[~ ]?\\cite\{[^}]*\}", "", body)
    body = re.sub(r"\\tnote\{[^}]*\}", "", body)
    body = body.replace("\\newline{\\scriptsize", " ").replace("\\addlinespace", " ").replace("\\\\", " ")
    body = body.replace("\\&", " ").replace("&", " ").replace("\\%", "%").replace("$-$", "-").replace("\\S{}", "§")
    body = re.sub(r"\\[a-zA-Z]+", " ", body).replace("{", " ").replace("}", " ").replace("$", "")
    src = " ".join(table["header"]) + " " + " ".join(" ".join([r[0]["name"], r[0]["sub"]] + r[1:]) for r in table["rows"])
    tok = lambda s: collections.Counter(re.findall(r"[A-Za-z0-9%+.,'§-]+", s.replace("†", " ").replace("‡", " ").replace("&", " ")))
    a, b = tok(src), tok(body)
    return {"source_words": sum(a.values()), "table_words": sum(b.values()),
            "only_in_source": sorted((a - b).elements()), "only_in_table": sorted((b - a).elements())}


def qe_draft_float_names(names, floats, text=None):
    """Where each name (a system, corpus, benchmark or term of the section's questions) appears.
    `floats`: {float key: list of strings from qe_draft_float_text}; `text`: the draft as one string (optional).
    Returns [{name, on_floats: [keys], in_text: True | False | None}]. A name the questions use but no float
    carries, or a name a float carries but the text never uses, is put to the user at the order check; matching is
    case-insensitive on whole words, so a name written differently on the figure is reported as missing."""
    out = []
    for n in names:
        pat = re.compile(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", re.I)
        on = [k2 for k2, lines in floats.items() if any(pat.search(l) for l in lines)]
        out.append({"name": n, "on_floats": on, "in_text": (bool(pat.search(text)) if text is not None else None)})
    return out


def qe_draft_float_mentions(text, keys):
    """Check a draft (the raw text, not qe_draft_load, which drops placeholder lines) against the section's floats.
    While testing in Markdown a float is mentioned as `Figure [key]` or `Table [key]` and placed with one line
    `[Figure: key | caption]` or `[Table: key | caption]`; in LaTeX the mention is \\ref{fig:key} or \\ref{tab:key}
    and the placement \\label{...:key} or \\input{key}. Returns [{key, mentions, placed, mention_before_place}]."""
    out = []
    for k2 in keys:
        e = re.escape(k2)
        place = re.search(r"\[(?:Figure|Table):\s*" + e + r"\s*\|[^\]\n]*\]|\\label\{(?:fig|tab):" + e + r"\}|\\input\{" + e + r"\}", text)
        ment = [m.start() for m in re.finditer(r"(?:Figures?|Tables?)[ ~]\[" + e + r"\]|\\ref\{(?:fig|tab):" + e + r"\}", text)]
        out.append({"key": k2, "mentions": len(ment), "placed": bool(place),
                    "mention_before_place": (bool(ment) and bool(place) and ment[0] < place.start()) if place else None})
    return out



# ---------------------------------------------------------------------------------------------------------------
# External writer (rule part J): the packet for the writer, the gate on its text, plain text to LaTeX
# ---------------------------------------------------------------------------------------------------------------

QE_DRAFT_MARK_OPEN, QE_DRAFT_MARK_CLOSE = "<<<SECTION", "SECTION>>>"


def qe_draft_packet(out_dir, block, answers, threads, refcheck_rows=None, floats=None, fulltext_sources=(),
                    words_per_page=430, budget_pages=None, sentence_target=(28, 35), notes="", give_answers=True,
                    must_say=()):
    """Write the task packet for the external writer (rule J): everything the drafting agent sees for one section.
    NOT IN USE since the user returned to a sub-agent writer (rule J1); kept from the Gemini trial.
    With give_answers=False the approved one-line answers are NOT given to the writer, so that it
    writes from the sources: it gets the questions, the threads, the sources and the floats, and only the answers
    that are positions of this thesis (lines tagged own work or own framing, and the questions listed in
    `must_say`). The answers, with the reference notes, go to `<out_dir>.checklist.md` next to the packet folder,
    which the writer cannot read: the user checks the finished text against it by hand. give_answers=True is the
    earlier, guided form (every answer and note in the task; coverage checked per sub-question).
    `block`: qe_draft_block(...) in the order the user confirmed. `answers`: {sub-question or main question text:
    the one-line answer the user approved}. `threads`: {main question text: thread line}. `refcheck_rows`: rows of
    qe_draft_refcheck_rows (their notes are leads). `floats`: rows of qe_draft_floats. `fulltext_sources`: folders or
    .zip files that hold `<key>.txt`. `budget_pages` defaults to the block's budget.
    Creates in `out_dir`: task.md (the prompt), meta.csv (what the gate needs), sources/<key>.txt, floats/<files>.
    Returns {task_chars, questions, unanswered (lines without an approved answer), missing_fulltexts, float_keys,
    files}. The packet goes to a third party: read task.md before it leaves, and put nothing in `notes` that should
    not go."""
    import csv, os, shutil, zipfile
    os.makedirs(os.path.join(out_dir, "sources"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "floats"), exist_ok=True)
    budget_pages = block.get("budget_pages") if budget_pages is None else budget_pages
    budget_words = int(round(budget_pages * words_per_page)) if budget_pages else None
    lines, floats = block["lines"], floats or []
    by_q = {}
    for r in (refcheck_rows or []):
        by_q.setdefault((r.get("sub_question") or r.get("main_question") or "").strip().lower(), []).append(r)
    keys, meta, unanswered = [], [], []
    T = ["# Task", "", "Write the text of this thesis section: **%s**" % re.sub(r"\s*\(.*$", "", block["heading"].lstrip("# ")), ""]
    if budget_words:
        T.append("Length: at most %d words (%.1f pages at %d words per page); figures and tables do not count." % (budget_words, budget_pages, words_per_page))
    T += ["Mean sentence length: aim for %d to %d words; longer is allowed, shorter is not." % sentence_target, "",
          "## Questions, in the order to follow", "",
          ("Each main question is one line of argument (its thread). Each sub-question has the answer that was agreed: it fixes WHAT is said. You decide the wording and where each answer sits along the thread; do not answer the sub-questions one by one as a list."
           if give_answers else
           "Each main question is one line of argument; its thread says what the passage has to establish. The sub-questions mark the ground the passage covers. They are not an outline: find the answers in the sources, choose the facts, examples and details yourself, and order and group them as the argument needs. A line `Position of this thesis` is a decision of the author that no source contains; keep it."), ""]
    main, check_rows, groups = None, [], {}
    for l in lines:
        q = l["question"]
        a = answers.get(q)
        refs = list(l.get("refs") or [])
        for k2 in refs:
            if k2 not in keys:
                keys.append(k2)
        chk = " ".join(l.get("checks") or [])
        tagtxt = (" ".join(l.get("tags") or []) + " " + chk).lower()
        own = "own work" in tagtxt or "own framing" in tagtxt or q in must_say
        show = give_answers or own
        label = "Agreed answer" if give_answers else "Position of this thesis"
        if l.get("bold"):
            main = q
            T += ["", "### Main question: %s" % q, "Thread: %s" % threads.get(q, "(none given)")]
            meta.append(("main", q, ""))
            if a and show:
                T.append("%s: %s" % (label, a))
        else:
            T.append("- Sub-question: %s" % q)
            if show:
                T.append("  - %s: %s" % (label, a or "(none)"))
            if not a:
                unanswered.append(q)
        groups.setdefault(main, [])
        groups[main] += [k2 for k2 in refs if k2 not in groups[main]]
        check_rows.append((main, q, a or "", "yes" if show else "no", " / ".join((r.get("note") or "").strip() for r in by_q.get(q.strip().lower(), []) if (r.get("note") or "").strip())))
        if refs:
            T.append("  - References: %s" % ", ".join("[@%s]" % k2 for k2 in refs))
        if chk:
            T.append("  - Check tag: %s" % chk)
        if l.get("structural"):
            T.append("  - Structural question: it is answered by how the text is built, not by a sentence of its own.")
        for r in (by_q.get(q.strip().lower(), []) if give_answers else []):
            if (r.get("note") or "").strip():
                T.append("  - Reference note (a lead, can be wrong; verify in sources/): %s" % r["note"].strip())
            if (r.get("basis") or "").strip():
                T.append("  - Basis: %s" % r["basis"].strip())
        meta.append(("line", q, ";".join(refs)))
    # full texts
    missing = []
    for k2 in keys:
        dst = os.path.join(out_dir, "sources", k2 + ".txt")
        found = False
        for src in fulltext_sources:
            if os.path.isdir(src) and os.path.exists(os.path.join(src, k2 + ".txt")):
                shutil.copy(os.path.join(src, k2 + ".txt"), dst)
                found = True
            elif str(src).lower().endswith(".zip") or zipfile.is_zipfile(src):
                with zipfile.ZipFile(src) as z:
                    names = [n for n in z.namelist() if os.path.basename(n) == k2 + ".txt"]
                    if names:
                        open(dst, "wb").write(z.read(names[0]))
                        found = True
            if found:
                break
        if not found:
            missing.append(k2)
    T += ["", "## Sources", "",
          "The full text of every reference above is in `sources/<key>.txt` (page markers `===== page N =====`). Read the source before you state a fact or a number from it; cite only what the source supports."]
    if missing:
        T.append("No full text in this packet for: %s. State from these only what the agreed answers and notes give." % ", ".join(missing))
    # floats
    fkeys = []
    if floats:
        T += ["", "## Figures and tables of this section", "",
              "Write the text against them: the same names, grouping and order; a number that a table has is copied from the table. Do not repeat a figure or table item by item: say what the reader should see in it.", ""]
    for r in floats:
        src = qe_draft_float_sources(r)
        cur = src.get("current")
        if not r.get("key") or not cur:
            continue
        key = r["key"]
        fkeys.append(key)
        kind = "Table" if "table" in (r.get("type") or "").lower() else "Figure"
        meta.append(("float", key, kind))
        copied = []
        redrawn = cur.endswith(".drawio")          # then the .svg and .png of the same stem are the OLD version: leave them out
        for ext in (("drawio", "pdf", "tex") if redrawn else ("svg", "drawio", "pdf", "png", "tex")):
            if ext in src:
                shutil.copy(src[ext], os.path.join(out_dir, "floats", os.path.basename(src[ext])))
                copied.append("floats/" + os.path.basename(src[ext]))
        pdf = src.get("pdf")
        if pdf and (cur.endswith(".drawio") or cur.endswith(".pdf") or "png" not in src):
            try:
                import pymupdf
                pg = pymupdf.open(pdf)[0]
                pg.get_pixmap(dpi=150).save(os.path.join(out_dir, "floats", key + ".current.png"))
                copied.append("floats/" + key + ".current.png (image of the current version)")
            except Exception:
                copied.append("(no image of the current version: PyMuPDF not available; open the PDF)")
        T += ["### %s [%s]" % (kind, key), "Belongs to: %s" % (r.get("matched_question") or r.get("main_question") or ""),
              "Files: %s (current version: %s)" % (", ".join(copied), "floats/" + os.path.basename(cur))]
        if (r.get("status") or "").strip():
            T.append("Status: %s" % r["status"].strip())
        try:
            if kind == "Table" and cur.endswith(".svg"):
                tb = qe_draft_svg_table(cur)
                T.append("Content (rows of the table):")
                T.append("| " + " | ".join(tb["header"]) + " |")
                for row in tb["rows"]:
                    T.append("| " + " | ".join([row[0]["name"]] + row[1:]) + " |")
                T += ["Note: " + n for n in tb["notes"]]
            else:
                T.append("Content (text on the figure, in reading order): " + " / ".join(qe_draft_float_text(cur)))
        except Exception as e:
            T.append("Content: not readable as text (%s); look at the file." % type(e).__name__)
        T.append("")
    if notes:
        T += ["", "## Notes for this section", "", notes.strip()]
    T += ["", "## What to return", "",
          "The text of the section between a line `%s` and a line `%s`, as the system prompt describes: plain text, paragraphs separated by a blank line, citations as `[@key]`, mentions as `Figure [key]` or `Table [key]`, one placement line `[Figure: key | caption]` or `[Table: key | caption]` after the paragraph of the first mention. After the closing marker, a `NOTES:` block." % (QE_DRAFT_MARK_OPEN, QE_DRAFT_MARK_CLOSE), ""]
    task = "\n".join(T)
    open(os.path.join(out_dir, "task.md"), "w", encoding="utf-8").write(task)
    with open(os.path.join(out_dir, "meta.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["field", "name", "value"])
        w.writerow(["section", block["heading"].lstrip("# ").strip(), ""])
        w.writerow(["budget_words", "", budget_words or ""])
        w.writerow(["words_per_page", "", words_per_page])
        w.writerow(["sentence_low", "", sentence_target[0]])
        w.writerow(["sentence_high", "", sentence_target[1]])
        w.writerow(["coverage", "", "sub" if give_answers else "main"])
        w.writerows(meta)
        w.writerows(("group", m or "", ";".join(ks)) for m, ks in groups.items())
    cl = ["# Content checklist (for the author; not part of the packet, the writer does not see it)", "",
          "Section: %s" % block["heading"].lstrip("# ").strip(), "",
          "For each line, check the finished text by hand: said, said differently, missing, or contradicted.", ""]
    last = None
    for m, q, a, shown, note in check_rows:
        if m != last:
            cl += ["", "## %s" % m, ""]
            last = m
        cl.append("- **%s**" % q)
        cl.append("  - approved answer: %s" % (a or "(none)"))
        cl.append("  - given to the writer: %s" % shown)
        if note:
            cl.append("  - reference note: %s" % note)
    open(out_dir.rstrip("/\\") + ".checklist.md", "w", encoding="utf-8").write("\n".join(cl) + "\n")
    files = sorted(os.path.relpath(os.path.join(d, n), out_dir) for d, _, ns in os.walk(out_dir) for n in ns)
    return {"task_chars": len(task), "questions": len(lines), "unanswered": unanswered, "missing_fulltexts": missing,
            "float_keys": fkeys, "files": files}


def qe_draft_extract(reply):
    """The section text and the NOTES block from a writer's reply. Returns (text, notes, marked): the text between the
    markers (the whole reply when the markers are missing; then marked is False)."""
    m = re.search(re.escape(QE_DRAFT_MARK_OPEN) + r"\s*\n(.*?)\n\s*" + re.escape(QE_DRAFT_MARK_CLOSE), reply, re.S)
    if not m:
        return reply.strip(), "", False
    return m.group(1).strip(), reply[m.end():].strip(), True


def qe_draft_read_meta(meta_csv):
    """meta.csv of a packet as {section, budget_words, words_per_page, sentence_low, sentence_high, lines: [(question,
    [keys])], mains: [question], floats: {key: kind}}."""
    import csv
    out = {"lines": [], "mains": [], "floats": {}}
    with open(meta_csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            fld, name, val = r["field"], r["name"], r["value"]
            if fld == "line":
                out["lines"].append((name, [k2 for k2 in val.split(";") if k2]))
            elif fld == "main":
                out["mains"].append(name)
            elif fld == "float":
                out["floats"][name] = val
            elif fld == "group":
                out.setdefault("groups", []).append((name, [k2 for k2 in val.split(";") if k2]))
            elif fld == "section":
                out["section"] = name
            else:
                out[fld] = int(val) if str(val).strip().isdigit() else val
    return out


def qe_draft_gate(text, meta):
    """Script gate on a writer's text (rule J3). `meta`: qe_draft_read_meta(...). Returns {passed, blocking: [str],
    report: [str], words, mean_sentence}. Blocking: over the word budget; mean sentence length under the lower
    target (above the upper target is allowed); a banned phrase; authors as subject; LaTeX or Markdown markup; a key
    that is not in the packet; a main question none of whose references is cited (in the guided form: a
    sub-question none of whose references is cited); a planned
    figure or table that is not mentioned, not placed, or placed before its mention. Reported only: single
    references not cited, the paragraphs that carry numbers. Whether every sub-question is really answered is
    judged by reading, not here."""
    body = "\n\n".join(p for p in re.split(r"\n\s*\n", text) if not re.match(r"\s*\[(Figure|Table):", p))
    paras = qe_draft_as_paras(body)
    blocking, report = [], []
    words = qe_draft_length(paras)["total_words"]
    st = qe_draft_sentence_stats(paras)
    bw = meta.get("budget_words")
    if bw and words > bw:
        blocking.append("Over the length budget: %d words, limit %d. Compress (say each thing once, cut what later text does not use); keep every sub-question; list in NOTES what you compressed." % (words, bw))
    low = meta.get("sentence_low", 28)
    if st.get("sentences") and st["mean"] < low:
        blocking.append("Mean sentence length is %.1f words; it must be at least %s. Join a definition with what follows from it and related statements into one sentence; do not join unrelated things." % (st["mean"], low))
    for b in qe_draft_banned(paras):
        blocking.append("Banned phrase '%s' in: %s" % (b["match"], b["sentence"][:140]))
    for b in qe_draft_author_subject(paras):
        blocking.append("Authors as the subject of the sentence: %s" % b["sentence"][:140])
    if re.search(r"\\[a-zA-Z]+\{|\*\*|^#{1,6} |^\s*[-*] |\$[^$\n]+\$", text, re.M):
        blocking.append("LaTeX or Markdown markup found; return plain text only (no \\commands, **bold**, headings, bullet lists, $math$).")
    cited = qe_draft_cited_keys(paras)
    known = set(k2 for _, ks in meta["lines"] for k2 in ks)
    for k2 in cited:
        if k2 not in known:
            blocking.append("Citation key not in the packet: [@%s]. Cite only keys given under the questions." % k2)
    if meta.get("coverage", "sub") == "main":      # free form (rule J6): coverage is required per main question only
        for q, ks in meta.get("groups", []):
            if ks and not any(k2 in cited for k2 in ks):
                blocking.append("This main question seems untouched (none of its references is cited): %s" % q)
        sub = [q for q, ks in meta["lines"] if ks and q not in meta["mains"] and not any(k2 in cited for k2 in ks)]
        if sub:
            report.append("Sub-questions none of whose references is cited (for the author's reading; not a fault by itself): " + " | ".join(sub))
    else:
        for q, ks in meta["lines"]:
            if ks and not any(k2 in cited for k2 in ks):
                blocking.append("This sub-question seems unanswered (none of its references %s is cited): %s" % (", ".join("[@%s]" % k2 for k2 in ks), q))
    notc = [k2 for k2 in sorted(known) if k2 not in cited]
    if notc:
        report.append("References of the packet not cited: " + ", ".join(notc))
    for m in qe_draft_float_mentions(text, list(meta["floats"])):
        kind = meta["floats"][m["key"]]
        if not m["mentions"]:
            blocking.append("%s [%s] is never mentioned; mention it as `%s [%s]` where the text uses it." % (kind, m["key"], kind, m["key"]))
        if not m["placed"]:
            blocking.append("%s [%s] has no placement line `[%s: %s | caption]`." % (kind, m["key"], kind, m["key"]))
        elif m["mention_before_place"] is False:
            blocking.append("%s [%s] is placed before its first mention; put the placement line after the paragraph that first mentions it." % (kind, m["key"]))
    for m in re.finditer(r"\[(?:Figure|Table):\s*([^|\]\s]+)|(?:Figures?|Tables?)[ ~]\[([^\]@]+)\]", text):
        k2 = m.group(1) or m.group(2)
        if k2 not in meta["floats"]:
            blocking.append("Unknown figure or table key: %s" % k2)
    nums = [(r["para"], [x["token"] for x in r["numbers"] if x["kind"] == "number"]) for r in qe_draft_result_numbers(paras) if r["n"]]
    if nums:
        report.append("Paragraphs with numbers (check each against its source): " + "; ".join("P%s: %s" % (p, ", ".join(t)) for p, t in nums if t))
    blocking = list(dict.fromkeys(blocking))
    return {"passed": not blocking, "blocking": blocking, "report": report, "words": words, "mean_sentence": st.get("mean")}


def qe_draft_to_latex(text, section_title=None, level=None, label=None, figure_dir="figures", table_dir="tables",
                      table_labels=None, figure_width="\\textwidth"):
    """Turn the writer's plain text into the LaTeX body of one section (to be \\input into the thesis template; the
    template itself is not touched). `[@a; @b]` -> ~\\cite{a,b}; `Figure [key]` -> Figure~\\ref{fig:key};
    `Table [key]` -> Table~\\ref{<label>}, where the label comes from `table_labels` {key: label} or, when the file
    <table_dir>/<key>.tex exists, from its \\label, else tab:<key>; `[Figure: key | caption]` -> a figure environment
    with \\includegraphics{<figure_dir>/<key>}; `[Table: key | caption]` -> \\input{<table_dir>/<key>} (a typeset table
    carries its own caption). Special characters are escaped; straight double quotes become `` and ''.
    `section_title` with `level` ('chapter', 'section', 'subsection', 'subsubsection', 'paragraph') adds the heading
    and \\label{`label`}. Returns the LaTeX string."""
    import os
    table_labels = dict(table_labels or {})
    def tab_label(key):
        if key in table_labels:
            return table_labels[key]
        p = os.path.join(table_dir, key + ".tex")
        if os.path.exists(p):
            m = re.search(r"\\label\{([^}]+)\}", open(p, encoding="utf-8").read())
            if m:
                return m.group(1)
        return "tab:" + key
    def esc(s):
        s = s.replace("\\", r"\textbackslash{}")
        for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"), ("^", r"\^{}"), ("~", r"\textasciitilde{}")):
            s = s.replace(a, b)
        s = re.sub(r'"([^"\n]+)"', r"``\1''", s)
        return s.replace("\u201c", "``").replace("\u201d", "''").replace("\u2018", "`").replace("\u2019", "'").replace("\u2014", "---").replace("\u2013", "--")
    def inline(p):
        hold = []
        def keep(tex):
            hold.append(tex)
            return "\x00%d\x00" % (len(hold) - 1)
        p = re.sub(r"\s*\[@([^\]]+)\]", lambda m: keep("~\\cite{" + ",".join(k2.strip().lstrip("@") for k2 in m.group(1).split(";")) + "}"), p)
        p = re.sub(r"(Figures?)[ ~]\[([^\]]+)\]", lambda m: keep(m.group(1) + "~\\ref{fig:" + m.group(2).strip() + "}"), p)
        p = re.sub(r"(Tables?)[ ~]\[([^\]]+)\]", lambda m: keep(m.group(1) + "~\\ref{" + tab_label(m.group(2).strip()) + "}"), p)
        p = esc(p)
        return re.sub(r"\x00(\d+)\x00", lambda m: hold[int(m.group(1))], p)
    out = []
    if section_title and level:
        out.append("\\%s{%s}" % (level, esc(section_title)) + ("\\label{%s}" % label if label else ""))
        out.append("")
    for p in [x.strip() for x in re.split(r"\n\s*\n", text.strip()) if x.strip()]:
        for ln in p.split("\n") if re.search(r"(?m)^\s*\[(Figure|Table):", p) else [p]:
            m = re.match(r"\s*\[(Figure|Table):\s*([^|\]]+?)\s*\|\s*(.*?)\]\s*$", ln)
            if m and m.group(1) == "Figure":
                out += ["\\begin{figure}[tbp]", "\\centering", "\\includegraphics[width=%s]{%s/%s}" % (figure_width, figure_dir, m.group(2)),
                        "\\caption{%s}" % inline(m.group(3)), "\\label{fig:%s}" % m.group(2), "\\end{figure}", ""]
            elif m:
                out += ["\\input{%s/%s}" % (table_dir, m.group(2)), ""]
            elif ln.strip():
                out += [inline(" ".join(ln.split())), ""]
    return "\n".join(out).rstrip() + "\n"


def qe_draft_probe_png(path, code, scale=12):
    """Write a PNG that shows the digits of `code` in black on white (standard library only). Used to check that
    the external writer really sees image files as pixels: the number is in no text it receives."""
    import struct, zlib
    font = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
            "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111"}
    digits = str(code)
    w, h = (len(digits) * 4 + 1) * scale, 7 * scale
    rows = []
    for y in range(h):
        gy = y // scale - 1
        row = bytearray(b"\xff" * w)
        if 0 <= gy < 5:
            for i, d in enumerate(digits):
                for gx in range(3):
                    if font[d][gy * 3 + gx] == "1":
                        x0 = (1 + i * 4 + gx) * scale
                        row[x0:x0 + scale] = b"\x00" * scale
        rows.append(b"\x00" + bytes(row))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b"")
    open(path, "wb").write(png)
    return path


def qe_draft_parse_keylist(md):
    """Parse a key to the citation numbers ('1. `key`: ...' lines, the pilot layout) from a path or a string.
    Returns {number: key}."""
    if "\n" not in md and md.endswith(".md"):
        md = open(md, encoding="utf-8").read()
    return {int(n): k for n, k in re.findall(r"(?m)^\s*(\d+)\.\s+`([^`]+)`", md)}


def qe_draft_expand_numbers(inner):
    """'1–3, 7' -> [1, 2, 3, 7] (helper for numeric citation brackets)."""
    nums = []
    for part in re.split(r"\s*,\s*", inner.strip()):
        m = re.match(r"^(\d+)\s*[-\u2013]\s*(\d+)$", part)
        if m:
            nums.extend(range(int(m.group(1)), int(m.group(2)) + 1))
        elif part.isdigit():
            nums.append(int(part))
    return nums


def qe_draft_numbers_to_keys(text, keylist):
    """Turn numeric citations into pandoc ones with a {number: key} map: '[6–8]' -> '[@a; @b; @c]'."""
    def rep(m):
        return "[" + "; ".join("@" + keylist[n] for n in qe_draft_expand_numbers(m.group(1))) + "]"
    return re.sub(r"\[(\d+(?:\s*[-,\u2013]\s*\d+)*)\]", rep, text)


def qe_draft_render_cites(text, style="numeric", order=None):
    """Render pandoc citations `[@key]`, `[@a; @b]` in `text`.
    style='numeric': numbers in order of first appearance; numbers inside one bracket are sorted, a run of three
    or more consecutive numbers becomes a range with an en dash ('[6–8]'), two become '[7, 8]'.
    style='latex': '\\cite{a,b}' (keys in the order written).
    `order`: optional list of keys already numbered (e.g. from earlier sections), continued from.
    Returns (rendered_text, ordered_keys)."""
    keys = list(order) if order else []

    def num(m):
        ks = [k.strip().lstrip("@") for k in m.group(1).split(";") if k.strip()]
        if style == "latex":
            return "\\cite{" + ",".join(ks) + "}"
        for k in ks:
            if k not in keys:
                keys.append(k)
        ns = sorted(set(keys.index(k) + 1 for k in ks))
        runs, cur = [], [ns[0]]
        for n in ns[1:]:
            if n == cur[-1] + 1:
                cur.append(n)
            else:
                runs.append(cur)
                cur = [n]
        runs.append(cur)
        parts = []
        for r in runs:
            if len(r) >= 3:
                parts.append(f"{r[0]}\u2013{r[-1]}")
            else:
                parts.extend(str(x) for x in r)
        return "[" + ", ".join(parts) + "]"

    out = re.sub(r"\[(@[^\]]+)\]", num, text)
    if style == "latex":
        keys = []
        for grp in re.findall(r"\[(@[^\]]+)\]", text):
            for k in grp.split(";"):
                k = k.strip().lstrip("@")
                if k and k not in keys:
                    keys.append(k)
    return out, keys


def qe_draft_cited_keys(paras, keylist=None):
    """Keys cited in a draft, in order of first appearance: pandoc `[@key]`, LaTeX `\\cite{..}`, and numeric
    `[n]` when a {number: key} map is given. Returns a list."""
    paras = qe_draft_as_paras(paras)
    keys = []
    for p in paras:
        for m in re.finditer(r"\[(@[^\]]+)\]|\\cite\w*\{([^}]*)\}|\[(\d+(?:\s*[-,\u2013]\s*\d+)*)\]", p["text"]):
            if m.group(1):
                ks = [k.strip().lstrip("@") for k in m.group(1).split(";")]
            elif m.group(2):
                ks = [k.strip() for k in m.group(2).split(",")]
            else:
                ks = [keylist[n] for n in qe_draft_expand_numbers(m.group(3))] if keylist else []
            for k in ks:
                if k and k not in keys:
                    keys.append(k)
    return keys


def qe_draft_block(ql_path, section, include_subsections=False):
    """Extract one section's block from the question list (qe-question-list format).
    `section`: the number as in the heading, e.g. '1.1', '2.1', '2.1.1'. The block runs from that heading to the
    next heading (include_subsections=False, so '2.1' gives only the opening) or to the next heading of the same
    or a higher level (include_subsections=True).
    Returns {heading, budget_pages (first 'N pg' of the heading, the whole section), opening_pages ('opening N pg'
    or None; the budget of the opening when include_subsections=False), lines, refs_all, sub_headings}. Each line: {line_no, depth (0 = top bullet),
    bold (main question), question, starter, connector, tags (every [...] verbatim), refs (keys), checks,
    structural, mirror ('↔ ...' or None), was ('(was ...)' or None), parent (index of the line above it)}."""
    lines = open(ql_path, encoding="utf-8").read().split("\n")
    start, level = None, None
    for i, ln in enumerate(lines):
        m = re.match(r"^(#+)\s+(\d+(?:\.\d+)*)\.?\s", ln)
        if m and m.group(2) == section.rstrip("."):
            start, level = i, len(m.group(1))
            break
    if start is None:
        raise ValueError(f"no heading for section {section}")
    end, subs = len(lines), []
    for j in range(start + 1, len(lines)):
        m = re.match(r"^(#+)\s", lines[j])
        if m and (not include_subsections or len(m.group(1)) <= level):
            end = j
            break
        if m:
            subs.append(lines[j].lstrip("#").strip())
    head = lines[start].lstrip("#").strip()
    bm = re.search(r"\((\d+(?:\.\d+)?)\s*pg", head)
    out, stack = [], []
    for j in range(start + 1, end):
        ln = lines[j]
        m = re.match(r"^(\s*)- (.*)$", ln)
        if not m:
            continue
        depth = len(m.group(1).expandtabs(2)) // 2
        body = m.group(2)
        tags = re.findall(r"\[[^\[\]]*\]", body)
        q = re.split(r"\s+\[|\s+\u2194|\s+\(was ", body)[0].strip()
        bold = q.startswith("**")
        q = q.strip("*").strip()
        refs = []
        for t in tags:
            if t.startswith("[refs:") and "none" not in t:
                refs += [k.strip() for k in t[6:-1].split(",") if k.strip()]
        mir = re.search(r"\u2194\s*([^\[\(]*)", body)
        was = re.search(r"\(was ([^)]*)\)", body)
        while stack and stack[-1][0] >= depth:
            stack.pop()
        out.append({"line_no": j + 1, "depth": depth, "bold": bold, "question": q,
                    "starter": q.lower().startswith("starter"), "connector": q.lower().startswith("connector"),
                    "tags": tags, "refs": refs, "checks": [t for t in tags if t.startswith("[check:")],
                    "structural": any("none \u2014 structural" in t for t in tags),
                    "mirror": mir.group(1).strip() if mir else None, "was": was.group(1) if was else None,
                    "parent": stack[-1][1] if stack else None})
        stack.append((depth, len(out) - 1))
    allrefs = []
    for L in out:
        for k in L["refs"]:
            if k not in allrefs:
                allrefs.append(k)
    om = re.search(r"opening\s+(\d+(?:\.\d+)?)\s*pg", head)
    return {"heading": head, "budget_pages": float(bm.group(1)) if bm else None,
            "opening_pages": float(om.group(1)) if om else None, "lines": out,
            "refs_all": allrefs, "sub_headings": subs}


def qe_draft_refcheck_rows(csv_path, section_prefix):
    """Rows of the reference-check table (one row per sub-question) whose `section` starts with `section_prefix`
    followed by a space, e.g. '1.1' or '2.1.1'. Returns a list of dicts with `refs` split into a list.
    The table can lag behind the question list (sections renamed or moved): compare before relying on it."""
    import csv
    rows = []
    with open(csv_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r.get("section") or "").startswith(section_prefix + " "):
                r = dict(r)
                r["refs"] = [k.strip() for k in (r.get("refs") or "").split(";") if k.strip()]
                rows.append(r)
    return rows


def qe_draft_coverage(block, cited_keys, explained=None):
    """Coverage check: references attached to the section's lines (from qe_draft_block, or a list of refcheck
    rows) against the keys cited in the draft. `explained`: optional {key: reason} for omissions already
    explained to the user. Returns {attached, cited_attached, not_cited (with reasons where given),
    not_explained, cited_not_attached, lines_without_refs, per_line: [{question, refs, missing}]}.
    Whether every sub-question is answered is judged by reading: per_line lists them all, in order."""
    explained = explained or {}
    if isinstance(block, dict):
        items = [(L["question"], L["refs"], L["structural"]) for L in block["lines"]]
    else:
        items = [(r.get("sub_question", ""), r["refs"], not r["refs"]) for r in block]
    attached = []
    for _, refs, _ in items:
        for k in refs:
            if k not in attached:
                attached.append(k)
    cited = set(cited_keys)
    not_cited = [k for k in attached if k not in cited]
    return {"attached": len(attached), "cited_attached": len([k for k in attached if k in cited]),
            "not_cited": [{"key": k, "reason": explained.get(k)} for k in not_cited],
            "not_explained": [k for k in not_cited if k not in explained],
            "cited_not_attached": [k for k in cited_keys if k not in attached],
            "lines_without_refs": [q for q, refs, s in items if not refs],
            "per_line": [{"question": q, "refs": refs, "missing": [k for k in refs if k not in cited]}
                         for q, refs, _ in items]}


def qe_draft_blind_prompt(paras):
    """Build the blind-reading prompt. The reader sees only the text (no question list, no notes, no threads).
    Returns the prompt string; paragraphs are numbered P1, P2, ... within each section."""
    paras = qe_draft_as_paras(paras)
    body, sec = [], None
    for p in paras:
        if p["section"] != sec:
            sec = p["section"]
            body.append(f"\n### {sec}\n")
        body.append(f"P{p['para']}. {p['text']}\n")
    return (
        "You are reading a passage of a PhD thesis. You see only the text below; you have no outline, no notes "
        "and no knowledge of what the author intended. Read it once, as an examiner would.\n\n"
        "For each paragraph, give:\n"
        "1. Claim: the point of the paragraph in one sentence of your own, or 'no single claim' if you cannot "
        "state one.\n"
        "2. Stray sentences: sentences that do not serve that point (quote their first five words).\n"
        "3. Hard to read: sentences you had to read twice or could not parse (first five words, and what made "
        "them hard).\n"
        "4. Disconnected: pairs of neighbouring sentences, including the last sentence of the paragraph before, "
        "where the step from one to the next does not follow (first words of both, and why).\n"
        "Write 'none' where there is nothing to report. Do not rewrite the text and do not judge the facts.\n"
        "Finish with one line per section that summarizes what the section says.\n\n"
        "TEXT\n" + "".join(body))


def qe_draft_blind_read(paras, max_tokens=32000):
    """Run the blind reading through host.llm with model=host.reasoning_model(). Raises RuntimeError when the
    reply was cut off (stop_reason 'max_tokens'), because a truncated reading misses the last paragraphs.
    Returns {text, model, stop_reason, prompt}."""
    prompt = qe_draft_blind_prompt(paras)
    try:
        r = host.llm(prompt, model=host.reasoning_model(), max_tokens=max_tokens)
    except RuntimeError as e:
        if "max_tokens" in str(e):
            raise RuntimeError("blind reading truncated (stop_reason=max_tokens); rerun with a larger max_tokens "
                               "or fewer paragraphs") from e
        raise
    if r.get("stop_reason") == "max_tokens" or not r.get("text"):
        raise RuntimeError("blind reading truncated (stop_reason=%s); rerun with a larger max_tokens or fewer "
                           "paragraphs" % r.get("stop_reason"))
    return {"text": r["text"], "model": r.get("model"), "stop_reason": r.get("stop_reason"), "prompt": prompt}
