# Helpers for the qe-report-check skill. Loading this file only defines functions and word lists.
# The helpers return candidates for a reader to judge. They never edit the draft.
import re
import statistics

QE_VAGUE_TERMS = ("delve", "tapestry", "landscape", "pivotal", "crucial", "foster", "showcase", "testament",
                  "navigate", "leverage", "realm", "embark", "underscore", "multifaceted", "nuanced",
                  "comprehensive", "robust", "intricate", "cornerstone", "paradigm", "synergy", "holistic",
                  "streamline", "cutting-edge", "groundbreaking")
QE_OPENERS = ("in the realm of", "it is important to note that", "it is worth mentioning that",
              "it is worth noting that", "in today's rapidly evolving", "serves as a testament to",
              "it goes without saying", "it should be noted that", "as a matter of fact", "when it comes to",
              "at the end of the day", "with that being said")
QE_META = (r"this (?:section|subsection|chapter|paragraph) (?:will )?(?:discuss|examine|review|present|describe|explore|introduce|cover)\w*",
           r"the following (?:section|subsection|paragraph) \w+",
           r"we now turn (?:our attention )?to")
QE_WORDY = (("in order to", "to"), ("due to the fact that", "because"), ("a large number of", "many"),
            ("at the present time", "now"), ("in the event that", "if"), ("has the ability to", "can"),
            ("have the ability to", "can"), ("with regard to", "about"),
            ("in spite of the fact that", "although"), ("conduct an investigation of", "investigate"))
QE_VAGUE_REFS = ("many studies", "numerous studies", "some researchers", "many researchers", "in recent years",
                 "it is well known that", "it is widely known that", "a significant impact")
QE_ACRONYM_ALLOW = ("PhD", "DOI", "URL", "PDF", "ID", "GPU", "CPU", "USA", "UK", "IEEE", "II", "III", "IV", "VI")
QE_ABBREV = ("et al.", "e.g.", "i.e.", "Fig.", "Figs.", "Eq.", "Eqs.", "Sec.", "vs.", "cf.", "resp.", "approx.", "No.")


def qe_strip_cites(text):
    """Remove numeric, pandoc and LaTeX citations and markdown emphasis marks, for counting words."""
    t = re.sub(r"\\cite\w*\{[^}]*\}", "", text)
    t = re.sub(r"\[(?:\d+(?:\s*[-,\u2013]\s*\d+)*|@[^\]]+)\]", "", t)
    t = re.sub(r"[*_`]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def qe_sentences(text):
    """Split a paragraph into sentences; common abbreviations do not end a sentence."""
    t = re.sub(r"\s+", " ", text).strip()
    for a in QE_ABBREV:
        t = t.replace(a, a.replace(".", "\u2024"))
    parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9\[(\"'])", t)
    return [p.replace("\u2024", ".").strip() for p in parts if p.strip()]


def qe_load_draft(path):
    """Read a Markdown or LaTeX draft and return its prose as a list of dicts:
    {section, para (1-based within the section), kind ('para' or 'caption'), text}.
    HTML comments, LaTeX comments, code blocks, tables, equations and float bodies are left out;
    figure and table captions are kept with kind 'caption'."""
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"```.*?```", "", raw, flags=re.S)
    raw = re.sub(r"(?m)(?<!\\)%.*$", "", raw) if path.endswith(".tex") else raw
    caps = re.findall(r"\\caption\{((?:[^{}]|\{[^{}]*\})*)\}", raw)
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
        if b.startswith("|") or b.startswith("![") or re.match(r"^[-*_]{3,}$", b):
            continue
        kind = "caption" if re.match(r"^\W{0,3}(Figure|Fig\.|Table)\s+\d", b) else "para"
        if kind == "para":
            n += 1
        out.append({"section": section, "para": n if kind == "para" else 0, "kind": kind,
                    "text": re.sub(r"\s+", " ", b)})
    for c in caps:
        out.append({"section": "(captions)", "para": 0, "kind": "caption", "text": re.sub(r"\s+", " ", c)})
    return out


def qe_wording_flags(paras, field_terms=()):
    """Candidates for checks A1-A7 and A9. `field_terms` are words of QE_VAGUE_TERMS that are
    terms of the field in this report (for example 'robust') and are not flagged.
    Returns rows {check, section, para, match, sentence}."""
    rows = []
    skip = {w.lower() for w in field_terms}

    def add(check, p, match, sent):
        rows.append({"check": check, "section": p["section"], "para": p["para"], "match": match, "sentence": sent})

    for p in paras:
        for s in qe_sentences(p["text"]):
            low = s.lower().replace("\u2019", "'")
            for w in QE_VAGUE_TERMS:
                if w not in skip and re.search(r"\b" + re.escape(w) + r"(?:s|d|ed|ing|es)?\b", low):
                    add("A1 vague term", p, w, s)
            if "\u2014" in s or " -- " in s or "---" in s:
                add("A2 em dash", p, "\u2014", s)
            if s.count(";") >= 2:
                add("A2 semicolons", p, str(s.count(";")) + " semicolons", s)
            for o in QE_OPENERS:
                if o in low:
                    add("A3 opener", p, o, s)
            for pat in QE_META:
                m = re.search(pat, low)
                if m:
                    add("A4 meta-commentary", p, m.group(0), s)
            for wordy, short in QE_WORDY:
                if wordy in low:
                    add("A5 wordy", p, wordy + " -> " + short, s)
            for v in QE_VAGUE_REFS:
                if v in low:
                    add("A6 vague reference", p, v, s)
            m = re.match(r"(This|These|It) (is|was|are|were|has|have|shows?|means|makes?|allows?|leads?|suggests?|enables?|results?)\b", s)
            if m:
                add("A7 bare pronoun subject", p, m.group(0), s)
            m = re.search(r"\b\w+n't\b|\b(?:it|that|there|we|they|you|let)'(?:s|re|ve|ll|d)\b", low)
            if m:
                add("A9 contraction", p, m.group(0), s)
    return rows


def qe_acronym_report(paras, allow=()):
    """Check A11 on the paragraphs given (run the abstract and the body separately: each defines its own).
    An acronym counts as defined where it stands in parentheses after its full form, 'full form (ABC)',
    or before it, 'ABC (full form)'. Returns rows {acronym, uses, first_use, defined_at, flag}; flag is
    'not defined', 'not defined, cited name' (never defined but followed by a citation at some use, as the
    names of systems, corpora and benchmarks are), 'used before definition', 'defined N times' or ''.
    Compound names such as 'SD-Eval' or 'GPT-4o' are skipped. Put names that need no definition in `allow`."""
    ok = set(QE_ACRONYM_ALLOW) | set(allow)
    seen = {}
    for i, p in enumerate(paras):
        if p["kind"] != "para":
            continue
        text = re.sub(r"[*_`]", "", p["text"])
        where = p["section"] + " \u00b6" + str(p["para"])
        for m in re.finditer(r"(?<![\w-])[A-Z][A-Z0-9]{1,6}s?\b", text):
            tok = m.group(0)
            key = tok[:-1] if tok.endswith("s") and len(tok) > 2 else tok
            after = text[m.end():m.end() + 60]
            if key in ok or key.isdigit() or re.match(r"-[A-Z0-9]", after):
                continue
            d = seen.setdefault(key, {"uses": 0, "first": (i, m.start(), where), "defs": [], "cited": False})
            d["uses"] += 1
            if re.match(r"\s*(?:\[\d|\[@|~?\\cite)", after):
                d["cited"] = True
            in_paren = text[max(0, m.start() - 1):m.start()] == "(" and re.match(r"\s*[),;]", after)
            lead = re.match(r"\s*\(([a-z][^)]{5,})\)", after)
            if in_paren or lead:
                d["defs"].append((i, m.start(), where))
    rows = []
    for key, d in sorted(seen.items()):
        flag = ""
        if not d["defs"]:
            flag = "not defined, cited name" if d["cited"] else "not defined"
        elif d["defs"][0][:2] > d["first"][:2]:
            flag = "used before definition"
        elif len(d["defs"]) > 1:
            flag = "defined %d times" % len(d["defs"])
        rows.append({"acronym": key, "uses": d["uses"], "first_use": d["first"][2],
                     "defined_at": "; ".join(x[2] for x in d["defs"]), "flag": flag})
    return rows


def qe_float_refs(path):
    """Check D5 on the raw file: every figure and table is mentioned in the text, and every mention has a float.
    Markdown: caption lines 'Figure 2.1 ...' / 'Table 3 ...' against mentions elsewhere.
    LaTeX: \\label{fig:...} / \\label{tab:...} against \\ref, \\autoref and \\cref.
    Returns {floats, not_mentioned, mention_without_float}."""
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    if path.endswith(".tex"):
        labels = set(re.findall(r"\\label\{((?:fig|tab)[^}]*)\}", raw))
        refs = set()
        for grp in re.findall(r"\\(?:auto|c|C)?ref\{([^}]*)\}", raw):
            refs.update(x.strip() for x in grp.split(","))
        refs = {r for r in refs if r.startswith(("fig", "tab"))}
        return {"floats": sorted(labels), "not_mentioned": sorted(labels - refs),
                "mention_without_float": sorted(refs - labels)}
    pat = r"(Figure|Fig\.|Table)\s+(\d+(?:\.\d+)*[a-z]?)"
    caps, mentions = set(), set()
    for block in re.split(r"\n\s*\n", raw):
        b = block.strip()
        m = re.match(r"^\W{0,3}" + pat, b)
        rest = b
        if m:
            caps.add(("Table" if m.group(1) == "Table" else "Figure", m.group(2)))
            rest = b[m.end():]
        for kind, num in re.findall(pat, rest):
            mentions.add(("Table" if kind == "Table" else "Figure", num))
    fmt = lambda s: sorted(k + " " + n for k, n in s)
    return {"floats": fmt(caps), "not_mentioned": fmt(caps - mentions),
            "mention_without_float": fmt(mentions - caps)}


def qe_length_report(paras, words_per_page, budget_pages=None):
    """Check B13 (and the paragraph lengths behind B2). `budget_pages` is a number for the whole unit or a
    dict {section heading: pages}. Words are counted without citations and captions.
    Returns {total_words, total_pages, sections: [...], paragraph_outliers: [...]}. A section is flagged at more
    than 15% from its budget and the whole unit at more than 10%. A paragraph is listed when it has less than
    0.4 times or more than 2 times the unit's median length; that is a prompt to look, not a fault."""
    secs, lens = {}, []
    for p in paras:
        if p["kind"] != "para":
            continue
        w = len(qe_strip_cites(p["text"]).split())
        secs[p["section"]] = secs.get(p["section"], 0) + w
        lens.append((p["section"], p["para"], w))
    total = sum(secs.values())
    med = statistics.median([w for _, _, w in lens]) if lens else 0
    rows = []
    for s, w in secs.items():
        r = {"section": s, "words": w, "pages": round(w / words_per_page, 2)}
        if isinstance(budget_pages, dict) and s in budget_pages:
            dev = w / (budget_pages[s] * words_per_page) - 1
            r.update({"budget_pages": budget_pages[s], "deviation": round(dev, 3), "flag": abs(dev) > 0.15})
        rows.append(r)
    out = {"total_words": total, "total_pages": round(total / words_per_page, 2), "median_paragraph_words": med,
           "sections": rows,
           "paragraph_outliers": [{"section": s, "para": n, "words": w} for s, n, w in lens
                                  if med and (w < 0.4 * med or w > 2 * med)]}
    if isinstance(budget_pages, (int, float)):
        dev = total / (budget_pages * words_per_page) - 1
        out.update({"budget_pages": budget_pages, "deviation": round(dev, 3), "flag": abs(dev) > 0.10})
    return out


def qe_style_stats(paras):
    """Numbers for the style comparison (G8) and for B1, B5 and B6. Run it on the draft and on each exemplar
    text and compare; a difference is something to look at, not a verdict.
    Returns a dict: words, sentences, mean and median sentence length, share of sentences over 40 words,
    mean paragraph length in words and in sentences, share of paragraphs with the modal sentence count,
    em dashes and semicolons per 1,000 words, series of exactly three short items and series of other lengths."""
    sl, pw, ps, three, other, dash, semi = [], [], [], 0, 0, 0, 0
    item = r"[\w-]+(?: [\w-]+){0,3}"
    for p in paras:
        if p["kind"] != "para":
            continue
        text = qe_strip_cites(p["text"])
        ss = qe_sentences(text)
        ps.append(len(ss))
        pw.append(len(text.split()))
        dash += text.count("\u2014")
        semi += text.count(";")
        for s in ss:
            sl.append(len(s.split()))
            for m in re.finditer(r"((?:" + item + r", )+)(" + item + r" )?(?:and|or) " + item, s):
                n = m.group(1).count(",") + (1 if m.group(1).rstrip().endswith(",") and not m.group(2) else 2)
                if n == 3:
                    three += 1
                elif n > 1:
                    other += 1
    words = sum(pw)
    if not sl:
        return {}
    mode = statistics.mode(ps)
    return {"words": words, "sentences": len(sl), "mean_sentence_words": round(statistics.mean(sl), 1),
            "median_sentence_words": statistics.median(sl),
            "share_sentences_over_40": round(sum(1 for x in sl if x > 40) / len(sl), 3),
            "mean_paragraph_words": round(statistics.mean(pw), 1),
            "mean_paragraph_sentences": round(statistics.mean(ps), 1),
            "share_paragraphs_modal_sentence_count": round(ps.count(mode) / len(ps), 2),
            "em_dashes_per_1000_words": round(1000 * dash / words, 2),
            "semicolons_per_1000_words": round(1000 * semi / words, 2),
            "series_of_three": three, "series_other": other}


def qe_number_check(abstract_paras, body_paras):
    """Check D2: every number in the abstract and whether the same number occurs in the body.
    Citations are removed first; thousands separators are ignored; whole numbers below 10 without a
    per-cent sign are skipped. Returns rows {number, sentence, in_body}. A number that is not in the body
    is a candidate: it may be rounded or derived, and a reader decides."""
    pat = r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?\s?%?"

    def norm(x):
        return x.replace(",", "").replace(" ", "")

    body = set()
    for p in body_paras:
        body.update(norm(x) for x in re.findall(pat, qe_strip_cites(p["text"])))
    rows = []
    for p in abstract_paras:
        for s in qe_sentences(qe_strip_cites(p["text"])):
            for x in re.findall(pat, s):
                n = norm(x)
                if "%" not in n and "." not in n and int(n) < 10:
                    continue
                rows.append({"number": n, "sentence": s, "in_body": n in body})
    return rows
