#!/usr/bin/env python3
"""Hand-laid lesson pages (design/lesson-pages.md, design/foundations.md): start one, check it, build it.

    python3 tools/lesson_page.py new <lesson> [--domain D]        write courses/<d>/pages/<id>.html from the lesson (never overwrites)
    python3 tools/lesson_page.py check [<lesson>] [--domain D]    check one page, or every page; exit 1 on a failure
    python3 tools/lesson_page.py build <lesson> --out DIR         one self-contained page (refuses when the check fails)
    python3 tools/lesson_page.py guide --out DIR                  the style guide, from the real stylesheet, icons and script

A page is plain HTML in the design language. The lesson file stays the source of every sentence: `check` compares the two
sentence by sentence (see words()). The build adds what every page shares: part labels, stop boxes, box names and icons,
example numbers, figures with their text from figures.json, numbered notes, the contents list, sources and the tutor dialog.
It reuses build_site.py for what both kinds of page do (lesson text rules, reader numbers, figures, photos, glossary, prompts).
Stdlib only.
"""
from __future__ import annotations

import argparse
import difflib
import html
import inspect
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site as B  # noqa: E402
import quality  # noqa: E402
import study  # noqa: E402

KIT = Path(__file__).resolve().parent / "page"
DESIGN = Path(__file__).resolve().parent.parent / "design"
WHY = "data-why"
LABEL_MAX = 12
PARA_MAX, STOP_MIN, STOP_MAX = 90, 300, 800
BOX_WORDS = {"compare": ("split-drop", "Gasoline vs diesel"), "shop": ("wrench", "In the shop"), "caution": ("triangle", "Caution")}
BOX_LEADS = {"gasoline vs diesel": "compare", "in the shop": "shop", "caution": "caution"}
EX_KINDS = {"worked": ("steps", "Worked example"), "practice": ("pencil", "Practice question"), "solo": ("pencil", "Practice question")}
TRY_TEXT = "Work out your answer, then tell your tutor."
STOP_TEXT = "Stop here and talk this part over with your tutor."
END_TEXT = ("Close this page and go to your tutor. First talk over this last part, then take the end-of-lesson questions on "
            "the whole lesson.")
BUTTON = "Copy a message for your tutor"
# The design language: each element a page may use, with the classes it may carry. Anything else is a deviation.
ALLOWED = {"section": {""}, "h2": {""}, "h3": {""}, "h4": {""}, "p": {"", "aside", "ask", "formula", "lead"},
           "dl": {"defs", "kinds"}, "div": {"", "table"}, "dt": {""}, "dd": {""}, "ol": {"", "grid", "seq"}, "ul": {""},
           "li": {""}, "table": {""}, "thead": {""}, "tbody": {""}, "tr": {""}, "th": {""}, "td": {""}, "caption": {""},
           "details": {"optional", "step", "keep"}, "summary": {""}, "aside": {"box compare", "box shop", "box caution"},
           "figure-slot": {""}, "a": {"", "fn"}, "article": {"ex worked", "ex practice", "ex solo"}, "em": {""},
           "strong": {""}, "dfn": {""}, "sub": {""}, "sup": {""}, "code": {""}, "br": {""}}
ATTRS = {"id", "class", "href", "data-part", "data-covers", "data-toc", WHY, "colspan", "rowspan", "scope"}
BLOCKS = {"p", "li", "dd", "dt", "h1", "h2", "h3", "h4", "h5", "h6", "summary", "td", "th", "caption"}
LABELS = {"h1", "h2", "h3", "h4", "h5", "h6", "summary", "dt"}
VOID = {"br", "img", "hr", "input", "meta", "link", "wbr"}


class PageError(Exception):
    pass


# ---------------------------------------------------------------- a small DOM
class El:
    def __init__(self, tag, attrs=None, kids=None, line=0):
        self.tag, self.a, self.kids, self.line = tag, dict(attrs or {}), list(kids or []), line

    def classes(self):
        return " ".join((self.a.get("class") or "").split())

    def iter(self):
        yield self
        for k in self.kids:
            if isinstance(k, El):
                yield from k.iter()

    def text(self):
        return "".join(k if isinstance(k, str) else k.text() for k in self.kids)


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root, self.comments = El("#root"), []
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        e = El(tag, attrs, line=self.getpos()[0])
        self.stack[-1].kids.append(e)
        if tag not in VOID:
            self.stack.append(e)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].kids.append(El(tag, attrs, line=self.getpos()[0]))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].kids.append(data)

    def handle_comment(self, data):
        self.comments.append(self.getpos()[0])


def parse(src):
    p = _Parser()
    p.feed(src)
    p.close()
    p.root.comments = p.comments
    return p.root


def out(n):
    if isinstance(n, str):
        return html.escape(n, quote=False)
    inner = "".join(n.kids) if n.tag in ("style", "script") else "".join(map(out, n.kids))
    if n.tag == "#root":
        return inner
    at = "".join(f" {k}" if v is None else f' {k}="{html.escape(v)}"' for k, v in n.a.items())
    return f"<{n.tag}{at}>" if n.tag in VOID else f"<{n.tag}{at}>{inner}</{n.tag}>"


def frag(src):
    return parse(src).kids


# ---------------------------------------------------------------- Markdown, as much as the lessons use
INLINE = re.compile(r"`([^`\n]+)`|\[\^([\w-]+)\]|\[([^\]\n]+)\]\(([^)\s]+)\)")
LI = re.compile(r"( {0,3})([-*+]|\d{1,9}[.)])( +|$)")


def _emph(t):
    t = B.SUBSCRIPT.sub(r"\1<sub>\2</sub>", html.escape(t, quote=False))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?![\s*])(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub(r"(?<![\w<])_(?![\s_])(.+?)(?<!\s)_(?!\w)", r"<em>\1</em>", t)


def md_inline(s):
    res, at = [], 0
    for m in INLINE.finditer(s):
        res.append(_emph(s[at:m.start()]))
        if m[1] is not None:
            res.append(f"<code>{html.escape(m[1], quote=False)}</code>")
        elif m[2]:
            res.append(f'<a class="fn" href="#note-{m[2]}"></a>')
        else:
            res.append(f'<a href="{html.escape(m[4])}">{_emph(m[3])}</a>')
        at = m.end()
    return "".join(res + [_emph(s[at:])])


def _indent(line):
    return len(line.expandtabs(4)) - len(line.expandtabs(4).lstrip())


def md_blocks(lines):
    """[(kind, ...)]: ("p", text), ("h", level, text), ("quote", blocks), ("ul"/"ol", [blocks per item]), ("table", rows)."""
    res, para, i = [], [], 0
    lines = [l.expandtabs(4) for l in lines]

    def flush():
        if para:
            res.append(("p", " ".join(x.strip() for x in para)))
            para.clear()
    while i < len(lines):
        line, s = lines[i], lines[i].strip()
        if not s or s == B.GAP:
            flush()
            i += 1
        elif re.match(r"#{2,6} ", s):
            flush()
            res.append(("h", len(s) - len(s.lstrip("#")), s.lstrip("#").strip()))
            i += 1
        elif s.startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(re.sub(r"^\s*> ?", "", lines[i]))
                i += 1
            res.append(("quote", md_blocks(q)))
        elif s.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|?[\s:|-]*-[\s:|-]*", lines[i + 1].strip()):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not re.fullmatch(r"\|?[\s:|-]*-[\s:|-]*", lines[i].strip()):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            res.append(("table", rows))
        elif LI.match(line) and (not para or not LI.match(line)[2][0].isdigit() or LI.match(line)[2][0] == "1"):
            flush()
            first = LI.match(line)
            ordered, base, items = first[2][0].isdigit(), len(first[1]), []
            while i < len(lines):
                m = LI.match(lines[i])
                if not m or m[2][0].isdigit() != ordered or len(m[1]) != base:
                    break
                col = len(m[0]) if m[3] else len(m[1]) + len(m[2]) + 1
                body = [lines[i][m.end():]]
                i += 1
                while i < len(lines):
                    x = lines[i]
                    if not x.strip():
                        k = i
                        while k < len(lines) and not lines[k].strip():
                            k += 1
                        if k < len(lines) and _indent(lines[k]) >= col:
                            body += [""] * (k - i)
                            i = k
                            continue
                        nxt = LI.match(lines[k]) if k < len(lines) else None
                        if nxt and len(nxt[1]) == base and nxt[2][0].isdigit() == ordered:
                            i = k
                        break
                    if _indent(x) >= col:
                        body.append(x[col:])
                    elif LI.match(x) or x.strip().startswith(("#", ">", "|")):
                        break
                    else:
                        body.append(x.strip())
                    i += 1
                items.append(md_blocks(body))
            res.append(("ol" if ordered else "ul", items))
        else:
            para.append(line)
            i += 1
    flush()
    return res


def lead_of(text):
    m = re.match(r"\*\*([^*]+?)\*\*", text)
    return m and m[1].rstrip().endswith((".", ":", "?")) and len(m[1].split()) <= LABEL_MAX and m[1]


def md_html(blocks, scaffold=False, h=0):
    """blocks as HTML. scaffold: the start of a page (boxes for known box leads, which the build names)."""
    res = []
    for b in blocks:
        if b[0] == "p":
            res.append(f"<p>{md_inline(b[1])}</p>")
        elif b[0] == "h":
            n = min(6, max(3, b[1] + h))
            res.append(f"<h{n}>{md_inline(b[2])}</h{n}>")
        elif b[0] == "quote":
            first = b[1][0][1] if b[1] and b[1][0][0] == "p" else ""
            lead = lead_of(first) or ""
            kind = BOX_LEADS.get(lead.rstrip(".:?").lower())
            if scaffold and kind:
                inner = [("p", first[len(lead) + 4:].strip())] + b[1][1:]
                res.append(f'<aside class="box {kind}">{md_html(inner, scaffold, h)}</aside>')
            else:
                res.append(md_html(b[1], scaffold, h))
        elif b[0] in ("ul", "ol"):
            items = []
            for it in b[1]:
                head = md_inline(it[0][1]) if it and it[0][0] == "p" else md_html(it[:1], scaffold, h)
                items.append(f"<li>{head}{md_html(it[1:], scaffold, h)}</li>")
            res.append(f"<{b[0]}>{''.join(items)}</{b[0]}>")
        elif b[0] == "table":
            head, *rows = b[1]
            th = "".join(f"<th>{md_inline(c)}</th>" for c in head)
            body = "".join("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            res.append(f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')
    return "\n".join(res)


# ---------------------------------------------------------------- the lesson as the page sees it
def sections_of(md):
    """[(source heading, lines)] of second-level sections in md."""
    secs, fenced = [], False
    for line in md.split("\n"):
        fenced ^= line.lstrip().startswith("```")
        m = None if fenced else re.match(r"##[ \t]+(.*?)[ \t#]*$", line)
        if m and not line.startswith("###"):
            secs.append([re.sub(r"[*_`]", "", m[1]).strip(), []])
        elif secs:
            secs[-1][1].append(line)
    return secs


def short(heading):
    return heading if ":" in heading else B.HEADING_NOTE.sub("", heading)


class Lesson:
    """One lesson as its page needs it: learner sections grouped into the tutor's parts, notes, leads and hidden sentences."""

    def __init__(self, domain, lesson_id):
        self.domain = domain
        self.folder, self.course = study.load_course(domain)
        found = [l for l in self.course["lessons"] if l["id"] == lesson_id]
        if not found:
            raise PageError(f"No lesson {lesson_id} in {domain}")
        self.l, self.id = found[0], lesson_id
        self.numbers = B.ReaderNumbers(self.course)
        self.raw = (self.folder / self.l["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n")
        self.notes = dict(re.findall(r"^\[\^([\w-]+)\]:[ \t]*(.*)$", self.raw, re.M))
        self.md = B.learner_markdown(self.raw)
        chunks = B.lesson_chunks(self.md)
        self.sections, self.parts = [], []
        last = None
        for head, lines in sections_of(self.md):
            if any(B._norm(head).startswith(B._norm(p)) for p in B.NO_PROMPT):
                continue
            lines = [l for l in lines if not re.match(r"\[\^[\w-]+\]:", l)]
            best = max(((len(B._norm(p)), i) for i, c in enumerate(chunks) for p in c if B._norm(head).startswith(B._norm(p))), default=None)
            chunk = best[1] if best else last if last is not None else 0
            if chunk != last:
                self.parts.append([])
            self.parts[-1].append(head)
            self.sections.append((head, lines))
            last = chunk
        self.figures = [f for s in quality.load_figure_sets(self.folder).values() if s["lesson"] == lesson_id for f in s.get("figures", [])]
        body = "\n".join(l for _, ls in self.sections for l in ls)
        self.leads = {normalize(x) for x in re.findall(r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(?:>[ \t]*)?\*\*([^*]+?[.:?])\*\*", body, re.M)
                      if len(x.split()) <= LABEL_MAX}
        self.leads |= {normalize(x) for x in re.findall(r"(?<=[.!?:] )\*\*([^*]+?:)\*\*", body) if len(x.split()) <= LABEL_MAX}
        self.words_root = parse(md_html(md_blocks(body.split("\n"))))
        full = parse(md_html(md_blocks(re.sub(r"\A# .*\n", "", self.raw).split("\n"))))
        bank = self.folder / (self.l.get("assessment_file") or "-")
        hidden = [s for t, label, _ in chunks_of(full) if not label for s in self.sentences(t)]
        if bank.is_file():
            for q in json.loads(bank.read_text(encoding="utf-8")).get("questions", []):
                for k in ("answer_criteria", "common_misconceptions", "answer", "rubric"):
                    v = q.get(k)
                    for t in (v if isinstance(v, list) else [v] if isinstance(v, str) else []):
                        hidden += self.sentences(str(t))
        mine = {s for t, _, _ in chunks_of(self.words_root) for s in self.sentences(t)}
        self.hidden = {s for s in hidden if s not in mine and len(s.split()) > 2}

    def sentences(self, text):
        """The normalized sentences of a block's text, leads left out (they may become labels or go)."""
        t = self.numbers.text(B.hide_objective_codes(re.sub(r"\s+", " ", text.replace(" ", " "))), self.id)
        res = []
        for s in SENTENCE.findall(normalize(t)):
            s = s.strip()
            for lead in sorted(self.leads, key=len, reverse=True):
                if s == lead or (lead.endswith(":") and s.startswith(lead + " ")):
                    s = s[len(lead):].strip()
                    break
            if s:
                res.append(s)
        return res


SENTENCE = re.compile(r"\S.*?(?:[.!?][\"')\]]*(?=\s|$)|$)")


def normalize(s):
    s = s.replace(" ", " ").translate(str.maketrans({"“": '"', "”": '"', "„": '"', "‘": "'", "’": "'"}))
    return re.sub(r"\s+", " ", s).strip().lower()


def chunks_of(root):
    """[(text, is a label, line)]: the text of every block element and every run of loose text, nested blocks apart."""
    res = []

    def walk(el, label):
        own, at = [], el.line

        def flush():
            t = "".join(own)
            if t.strip():
                res.append((t, label, at))
            own.clear()
        for k in el.kids:
            if isinstance(k, str):
                own.append(k)
            elif k.tag in ("style", "script", "figure-slot"):
                continue
            elif k.tag in BLOCKS or k.tag in ALLOWED and k.tag not in ("em", "strong", "dfn", "sub", "sup", "code", "a", "br"):
                flush()
                walk(k, k.tag in LABELS)
            else:
                own.append(" " if k.tag == "br" else k.text())
        flush()
    walk(root, False)
    return res


# ---------------------------------------------------------------- checks
class Report:
    def __init__(self, name):
        self.name, self.fails, self.devs, self.warns = name, [], [], []

    def lines(self):
        res = [f"{self.name}: FAIL line {l}: {m}" for l, m in self.fails]
        res += [f"{self.name}: deviation line {l}: {m}" for l, m in self.devs]
        res += [f"{self.name}: warning line {l}: {m}" for l, m in self.warns]
        return res + [f"{self.name}: {len(self.fails)} failures, {len(self.devs)} deviations, {len(self.warns)} warnings"]


def words(les, root, rep):
    """Every learner sentence of the lesson on the page once, and nothing else but short labels."""
    want = Counter()
    first = {}
    for t, label, _ in chunks_of(les.words_root):
        if not label:
            for s in les.sentences(t):
                want[s] += 1
    have, where, labels = Counter(), {}, []
    for t, label, line in chunks_of(root):
        for s in les.sentences(t):
            if s in les.hidden:
                rep.fails.append((line, f"hidden from learners (a tutor note, removed section or answer): «{s}»"))
            if label:
                labels.append((s, line))
            else:
                have[s] += 1
                where.setdefault(s, []).append(line)
    missing, extra = want - have, have - want
    for s, line in labels:
        if missing[s]:
            missing[s] -= 1
        elif want[s]:
            rep.fails.append((line, f"a label repeats a sentence of the text: «{s}»"))
        elif len(s.split()) > LABEL_MAX:
            rep.fails.append((line, f"a label of more than {LABEL_MAX} words that is not in the lesson: «{s}»"))
    gone = [s for s in missing.elements()]
    for s in extra.elements():
        lines = ", ".join(map(str, where[s]))
        if want[s]:
            rep.fails.append((where[s][-1], f"on the page {have[s]} times, in the lesson {want[s]} (lines {lines}): «{s}»"))
            continue
        near = difflib.get_close_matches(s, gone, 1, 0.6)
        if near:
            gone.remove(near[0])
            rep.fails.append((where[s][0], f"changed: the lesson says «{near[0]}», the page says «{s}»"))
        else:
            rep.fails.append((where[s][0], f"not in the lesson: «{s}»"))
    for s in gone:
        rep.fails.append((0, f"missing from the page: «{s}»"))


def why(el, parents):
    return el.a.get(WHY) or next((p.a.get(WHY) for p in reversed(parents) if p.tag != "#root" and p.a.get(WHY)), None)


def deviate(rep, el, parents, what):
    reason = why(el, parents)
    if reason:
        rep.devs.append((el.line, f"{what}; why: {reason}"))
    else:
        rep.fails.append((el.line, f"{what}, with no reason: add data-why=\"...\" saying what the reader gains, or use the default"))


def walk_with_parents(root):
    stack = [(root, [])]
    while stack:
        el, parents = stack.pop()
        yield el, parents
        stack += [(k, parents + [el]) for k in reversed(el.kids) if isinstance(k, El)]


def structure(les, root, rep):
    for line in getattr(root, "comments", []):
        rep.fails.append((line, "a comment in the page: nothing hidden from learners may be in it"))
    tops = [k for k in root.kids if isinstance(k, El)]
    secs = [k for k in tops if k.tag == "section"]
    for k in tops:
        if k.tag not in ("section", "style") and not (k.tag == "p" and k.classes() == "lead"):
            rep.fails.append((k.line, f"<{k.tag}> outside any part: every passage belongs to a part and its stop"))
    styles = [e for e in root.iter() if e.tag == "style"]
    if len(styles) > 1:
        rep.fails.append((styles[1].line, "more than one <style> block"))
    # parts: numbered 1..n, covering the tutor's chunks in order
    got = []
    for n, s in enumerate(secs, 1):
        if s.a.get("data-part") != str(n):
            rep.fails.append((s.line, f"part {n} is numbered {s.a.get('data-part')!r}"))
        if not s.a.get("id"):
            rep.fails.append((s.line, "a part needs an id (its anchor)"))
        got.append([B._norm(short(c)) for c in (s.a.get("data-covers") or "").split("|") if c.strip()])
    want = [[B._norm(short(h)) for h in p] for p in les.parts]
    if got != want:
        rep.fails.append((secs[0].line if secs else 0, "the parts do not follow the tutor's stops. data-covers should be, part by part: "
                          + " / ".join("|".join(short(h) for h in p) for p in les.parts)))
    # headings, figures, notes, anchors
    level, ids, figs, notes_used, dfns, boxes_run = 1, Counter(), Counter(), set(), Counter(), 0
    for el, parents in walk_with_parents(root):
        if el.tag == "#root":
            continue
        if re.fullmatch(r"h[1-6]", el.tag):
            n = int(el.tag[1])
            if n == 1 or n > level + 1 or (n == 2 and parents[-1].tag != "section"):
                rep.fails.append((el.line, f"heading <{el.tag}> skips a level or stands outside its place"))
            level = n
        if el.tag == "section":
            level = 1
        if el.a.get("id"):
            ids[el.a["id"]] += 1
        if el.tag == "script":
            rep.fails.append((el.line, "a script in the page"))
        if "hidden" in el.a or el.a.get("aria-hidden") == "true":
            rep.fails.append((el.line, "an element hidden from readers"))
        if len((el.a.get("data-toc") or "").split()) > LABEL_MAX:
            rep.fails.append((el.line, f"a contents label of more than {LABEL_MAX} words"))
        if el.tag == "figure-slot":
            figs[el.a.get("id")] += 1
        if el.tag == "a" and "fn" in el.classes().split():
            label = (el.a.get("href") or "")[len("#note-"):]
            if not (el.a.get("href") or "").startswith("#note-") or label not in les.notes:
                rep.fails.append((el.line, f"a source number points to no note of the lesson: {el.a.get('href')!r}"))
            if el.text().strip():
                rep.fails.append((el.line, "a source number has text: the build writes the number"))
            notes_used.add(label)
        if "caution" in el.classes().split() and el.classes() != "box caution":
            rep.fails.append((el.line, "the caution look on something that is not a caution box"))
        if el.tag == "dfn":
            dfns[normalize(el.text())] += 1
            if dfns[normalize(el.text())] == 2:
                deviate(rep, el, parents, f"<dfn>{el.text()}</dfn> a second time (a word is defined once)")
        if el.tag == "article" and el.classes().startswith("ex") and not any(isinstance(k, El) and k.tag == "h3" for k in el.kids):
            deviate(rep, el, parents, "an example with no title (<h3>)")
        if el.tag == "style":
            if not el.a.get(WHY):
                rep.fails.append((el.line, "a <style> block with no reason: add data-why=\"...\""))
            else:
                rep.devs.append((el.line, f"page styles; why: {el.a[WHY]}"))
            css_of_page(el.text(), el.line, rep)
            continue
        if el.tag not in ALLOWED:
            deviate(rep, el, parents, f"<{el.tag}> is not in the design language")
        elif el.classes() not in ALLOWED[el.tag] and not (el.tag == "section" and el.classes() == ""):
            deviate(rep, el, parents, f"<{el.tag} class=\"{el.classes()}\"> is not in the design language")
        if "style" in el.a:
            if "caution" in el.classes() or re.search(r"--red|#a63c1c|#f0916c", el.a["style"] or ""):
                rep.fails.append((el.line, "the caution box restyled, or its red used elsewhere"))
            deviate(rep, el, parents, f"inline style {el.a['style']!r}")
            css_of_page(f"x{{{el.a['style']}}}", el.line, rep)
        for k in set(el.a) - ATTRS - {"style"}:
            deviate(rep, el, parents, f"attribute {k} on <{el.tag}>")
        kids = [k for k in el.kids if isinstance(k, El)]
        for i, k in enumerate(kids):
            if k.tag == "aside" and all(x.tag == "aside" for x in kids[max(0, i - 2):i + 1]) and i >= 2:
                deviate(rep, k, parents + [el], "three boxes in a row")
        boxes_run = boxes_run
    for fid, n in figs.items():
        if fid not in {f["id"] for f in les.figures}:
            rep.fails.append((0, f"figure-slot {fid!r} is not a figure of this lesson"))
        elif n > 1:
            rep.fails.append((0, f"figure {fid!r} is placed {n} times"))
    for f in les.figures:
        if not figs[f["id"]]:
            rep.fails.append((0, f"figure {f['id']!r} is not placed (add <figure-slot id=\"{f['id']}\"></figure-slot>)"))
        for k in ("look", "about", "caption"):
            for label in re.findall(r"\[\^([\w-]+)\]", f.get(k) or ""):
                if label not in les.notes:
                    rep.fails.append((0, f"figure {f['id']!r} {k}: note [^{label}] is not defined in the lesson"))
                if k != "caption" or not (f.get("look") or f.get("about")):
                    notes_used.add(label)
    for label in set(les.notes) - notes_used:
        rep.fails.append((0, f"note [^{label}] of the lesson is never used on the page"))
    for i, n in ids.items():
        if n > 1:
            rep.fails.append((0, f"id {i!r} is used {n} times"))
    for el in root.iter():
        href = el.a.get("href") or ""
        if el.tag == "a" and href.startswith("#") and not href.startswith("#note-") and href[1:] not in ids:
            rep.fails.append((el.line, f"link to {href!r}, which is not on the page"))
    # plain warnings
    surnames = {w for s in (study.load_catalog(les.folder) or {"sources": []})["sources"]
                for w in re.findall(r"\b([A-Z][a-z]{3,})\b(?:\s*\(|$)", s.get("authors", ""))}
    src = re.compile(r"\bpp?\.\s?\d|\bFig\.\s?\d|\b[A-Z]{2,}[- ]\d[\d-]*\b" + "".join(f"|\\b{w}\\b" for w in surnames))
    for t, label, line in chunks_of(root):
        if not label and len(t.split()) > PARA_MAX:
            rep.warns.append((line, f"a paragraph of {len(t.split())} words (about {PARA_MAX} at most)"))
        m = src.search(t)
        if m and not label:
            rep.warns.append((line, f"a source name or page number in the running text: {m[0]!r} (sources go in notes)"))
    for s in secs:
        n = sum(len(t.split()) for t, label, _ in chunks_of(s) if not label)
        if not STOP_MIN <= n <= STOP_MAX:
            rep.warns.append((s.line, f"part {s.a.get('data-part')}: {n} words before its stop (about {STOP_MIN} to {STOP_MAX})"))


def css_of_page(css, line, rep):
    for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
        if "caution" in sel or re.search(r"var\(--red\)", body):
            rep.fails.append((line, f"page styles touch the caution look or use its red: {sel.strip()}"))
        fg = re.search(r"(?<![\w-])color:\s*(#[0-9a-fA-F]{3,6})\b", body)
        bg = re.search(r"background(?:-color)?:\s*(#[0-9a-fA-F]{3,6})\b", body)
        if fg and bg:
            r = contrast(fg[1], bg[1])
            if r < 4.5:
                rep.fails.append((line, f"{sel.strip()}: text {fg[1]} on {bg[1]} is {r:.2f}:1 (at least 4.5:1)"))
        elif re.search(r"(?<![\w-])(?:color|background(?:-color)?|border(?:-color)?):", body):
            rep.devs.append((line, f"check by eye, in both themes: colours set in {sel.strip() or 'an inline style'}"))


# ---------------------------------------------------------------- the shared stylesheet against the foundations
def rgb(c):
    c = c.lstrip("#")
    c = "".join(x * 2 for x in c) if len(c) == 3 else c
    return [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def mix(a, b, share):
    return "#" + "".join(f"{round((x * share + y * (1 - share)) * 255):02x}" for x, y in zip(rgb(a), rgb(b)))


def contrast(a, b):
    lum = lambda c: sum(w * (x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4) for w, x in zip((0.2126, 0.7152, 0.0722), rgb(c)))
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def tokens():
    """(light, dark, phone, rest of the sheet): the token values of tools/page/lesson.css."""
    css = (KIT / "lesson.css").read_text(encoding="utf-8")
    block, rest = css.split("/* ===== end of tokens ===== */", 1)
    grab = lambda s: dict(re.findall(r"(--[\w-]+):\s*([^;]+?)\s*;", s))
    light = grab(re.search(r":root \{(.*?)\}", block, re.S)[1])
    dark = grab(re.search(r':root\[data-theme="dark"\] \{(.*?)\}', block, re.S)[1])
    media = grab(re.search(r':root:not\(\[data-theme="light"\]\) \{(.*?)\}', block, re.S)[1])
    phone = grab(re.search(r"@media \(max-width: 740px\) \{ :root \{(.*?)\}", block, re.S)[1])
    return light, dark, media, phone, rest


TEXT_ON = [(t, g) for g in ("ground", "surface") for t in ("ink", "body", "muted", "amber", "blue", "link", "green", "red")]
TINTED = [("body", "amber"), ("ink", "amber"), ("amber", "amber"), ("link", "amber"), ("body", "green"), ("green", "green"),
          ("ink", "red"), ("red", "red"), ("ink", "blue")]


def pairs(theme):
    """[(name, ratio)] for every text colour on what it sits on, tinted boxes included."""
    v = lambda k: theme[k] if not theme[k].startswith("var(") else theme[theme[k][4:-1]]
    tint = int(theme["--tint"].rstrip("%")) / 100
    res = [(f"--{t} on --{g}", contrast(v(f"--{t}"), v(f"--{g}"))) for t, g in TEXT_ON]
    res += [(f"--{t} on --{k} box", contrast(v(f"--{t}"), mix(v(f"--{k}"), v("--ground"), tint))) for t, k in TINTED]
    return res + [("--on-fill on --fill (buttons)", contrast(v("--on-fill"), v("--fill")))]


def sheet(rep):
    light, dark, media, phone, rest = tokens()
    if dark != media:
        rep.fails.append((0, "lesson.css: the two dark-theme blocks differ"))
    theme_d = dict(light, **dark)
    for name, theme in (("light", light), ("dark", theme_d)):
        for what, r in pairs(theme):
            if r < 4.5:
                rep.fails.append((0, f"contrast, {name}: {what} is {r:.2f}:1 (at least 4.5:1)"))
    for n, line in enumerate(rest.split("\n"), rest[:0].count("\n") + 1):
        body = re.sub(r"var\([^)]*\)", "", line.split("{", 1)[-1] if "{" in line else line)
        bad = re.findall(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(|(?<![\w-])(?:white|black)(?![\w-])", body)
        bad += re.findall(r"(?<![\w-])(?:font-size|line-height|font):\s*[^;]*?\b\d+(?:\.\d+)?(?:px|rem|em|pt)\b", body)
        bad += re.findall(r"(?<![\w-])(?:margin|padding|gap|row-gap|column-gap|top|left|right|bottom|inset|scroll-margin)[\w-]*:\s*[^;]*?(?<![\w.(-])[1-9]\d*(?:\.\d+)?(?:px|rem|em)\b", body)
        bad += re.findall(r"border-radius:\s*[^;]*?\b[1-9]\d*(?:px|rem|em)\b", body)
        for b in bad:
            rep.fails.append((0, f"lesson.css: a raw value below the tokens: {b.strip()!r} in: {line.strip()[:90]}"))
    found = (DESIGN / "foundations.md").read_text(encoding="utf-8")
    for tok, lt, dk in re.findall(r"^\| `(--[\w-]+)` \| (#[0-9a-f]{6}) \| (#[0-9a-f]{6}) \|", found, re.M):
        if light.get(tok) != lt or dark.get(tok) != dk:
            rep.fails.append((0, f"{tok}: foundations.md says {lt} / {dk}, lesson.css {light.get(tok)} / {dark.get(tok)}"))
    for tok, desk, ph, lh in re.findall(r"^\| `(--t-[\w-]+)` \| (\d+) \| (\d+) \| ([\d.]+) \|", found, re.M):
        lht = light.get("--lh-" + tok[4:])
        if light.get(tok) != desk + "px" or phone.get(tok, light.get(tok)) != ph + "px" or lht != lh:
            rep.fails.append((0, f"{tok}: foundations.md says {desk}/{ph}px, {lh}; lesson.css {light.get(tok)}/{phone.get(tok)}, {lht}"))
    for tok, val in re.findall(r"`(--[sr]\d)` (\d+)", found):
        if light.get(tok) != val + "px":
            rep.fails.append((0, f"{tok}: foundations.md says {val}px, lesson.css {light.get(tok)}"))
    for tok, px in (("--col", "700"), ("--wide", "900"), ("--rail", "216"), ("--rail-gap", "72"), ("--icon", "25")):
        if px + "px" not in found or light.get(tok) != px + "px":
            rep.fails.append((0, f"{tok}: lesson.css {light.get(tok)}, foundations.md {px}px"))


def guide_cover(rep):
    page = re.sub(r"<style\b.*?</style>", "", guide_html(), flags=re.S)     # the markup, and the scripts that add classes as it runs
    css = (KIT / "lesson.css").read_text(encoding="utf-8").split("/* ===== end of tokens ===== */", 1)[1]
    classes = {c for sel in re.findall(r"([^{}]+)\{", css) for c in re.findall(r"\.([a-zA-Z][\w-]*)", sel)}
    for c in sorted(classes):
        if not re.search(rf"[\"' .]{re.escape(c)}[\"' .\]:]", page):
            rep.fails.append((0, f"style guide: class {c!r} of lesson.css is not shown"))
    spec = re.search(r"```html\n(.*?)```", (DESIGN / "lesson-pages.md").read_text(encoding="utf-8"), re.S)[1]
    src = (KIT / "guide.html").read_text(encoding="utf-8")
    for tag, cls in re.findall(r"<([\w-]+)(?:[^>]*?class=\"([^\"]*)\")?", spec):
        if f"<{tag}" not in src or (cls and f'class="{cls}"' not in src):
            rep.fails.append((0, f"style guide: the component <{tag} class=\"{cls}\"> of lesson-pages.md is not shown"))


def check_page(les, src, name=None):
    rep = Report(name or les.id)
    root = parse(src)
    words(les, root, rep)
    structure(les, root, rep)
    return rep


def page_path(les):
    return les.folder / "pages" / f"{les.id}.html"


# ---------------------------------------------------------------- build
def icon(name):
    icons = json.loads((KIT / "icons.json").read_text(encoding="utf-8"))["icons"]
    return f'<svg class="ic" aria-hidden="true" viewBox="0 0 24 24">{icons[name]["svg"]}</svg>'


def figure_css(folder):
    """The figures' own styles as build_site gives them, kept to what can touch a drawing: the old tokens set back inside every
    figure, the rules for figure parts, and the plain element rules (buttons) limited to figures."""
    out_, scope = [], ":where(.fig-block, .fig-fold)"

    def rules(css):
        i = 0
        while i < len(css):
            j = css.find("{", i)
            if j < 0:
                return
            sel, depth, k = css[i:j].strip(), 1, j + 1
            while depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0)
                k += 1
            yield sel, css[j + 1:k - 1]
            i = k

    def keep(css):
        res = []
        for sel, body in rules(css):
            if sel.startswith("@media"):
                inner = keep(body)
                if inner:
                    res.append(f"{sel} {{ {inner} }}")
            elif ":root" in sel:
                decl = "; ".join(d for d in body.split(";") if d.strip().startswith("--"))
                res.append(", ".join(re.sub(r"(:root(?:\[[^\]]*\]|:not\([^)]*\))*)", r"\1 " + scope, s.strip(), count=1) for s in sel.split(",")) + f" {{ {decl} }}")
            elif re.search(r"fig|\.np-|\.vf-names|\.vf-restates|-btns|keybox", sel):
                res.append(f"{sel} {{{body}}}")
            elif all(re.match(r"(button|input|textarea|summary|a)\b|\[tabindex\]", s.strip()) for s in sel.split(",")):
                res.append(", ".join(f"{scope} {s.strip()}" for s in sel.split(",")) + f" {{{body}}}")
        return "\n".join(res)
    lesson_lines = "\n".join(l for l in B.LESSON_CSS.split("\n") if re.match(r"^#lesson .*(vf-names|vf-restates|fig-key)", l) and l.rstrip().endswith("}"))
    figs = folder / "visuals" / "figures.css"
    old = "\n".join([keep(B.PAGE_CSS + B.SHEET_CSS), B.FIGURE_TOKENS, lesson_lines])
    old = re.sub(r"--(s\d|t-[a-z0-9]+|body)\b", r"--x-\1", old)      # the old names that the tokens of lesson.css reuse
    return old + "\n" + (figs.read_text(encoding="utf-8") if figs.exists() else "")


def page_js():
    js = B.PAGE_JS
    terms_js = js[js.index("// Glossary terms"):js.index("// The kinds of block")]
    prompts = js[js.index("  const quote = list"):js.index("  function tutorButton")]
    autoplay = js[js.index("// A figure with a play control starts by itself"):js.index("\n(() => {")] + "\n"
    hint = re.search(r"  const HINT = \{.*?\n  \};\n", js, re.S)[0]
    return ('const data = JSON.parse(document.getElementById("lesson-data").textContent), FIGS = data.figures, TERMS = data.terms;\n'
            + B.FIGURE_JS + terms_js + autoplay + prompts + hint + (KIT / "lesson.js").read_text(encoding="utf-8"))


def dialog():
    return re.search(r'<div class="dialog" id="tutor".*?\n</div>', inspect.getsource(B.lesson_page), re.S)[0]


def compose(root, figures, notes, numbers, here):
    """The page as readers get it: the parts of every page added round the hand-laid ones. Returns (article, lead, toc, notes used)."""
    figs = {f["id"]: f for f in figures}
    order, refs, examples, parts = [], Counter(), 0, [k for k in root.kids if isinstance(k, El) and k.tag == "section"]
    for el, parents in list(walk_with_parents(root)):
        el.a.pop(WHY, None)
        if el.tag == "section" and el in parts:              # drawn figures use data-part for their parts
            el.a.pop("data-part", None)
        if el.tag == "figure-slot":
            f = figs[el.a["id"]]
            look, about = f.get("look"), f.get("about") if f.get("look") or f.get("about") else f.get("caption", "")
            block = parse(f'<section class="fig-block" aria-label="{html.escape(f["title"])}"><header><span class="fig-title">'
                          f'{html.escape(f["title"])}</span>' + (f'<span class="fig-caption">{md_inline(look)}</span>' if look else "")
                          + f'</header><div data-figure="{html.escape(f["id"])}"></div>'
                          + (f'<p class="fig-about">{md_inline(about)}</p>' if about else "") + "</section>").kids[0]
            block.a["data-fold"] = f.get("fold") or ""
            parents[-1].kids[parents[-1].kids.index(el)] = block
    for el, _ in list(walk_with_parents(root)):          # neighbouring figures with the same "fold" text share one closed box
        kids, i = el.kids, 0
        while i < len(kids):
            k = kids[i]
            fold = k.a.pop("data-fold", "") if isinstance(k, El) and "fig-block" in k.classes().split() else ""
            if fold:
                box = El("details", {"class": "fig-fold"}, [El("summary", {}, [fold])])
                kids[i] = box
                j = i + 1
                while True:
                    if fold == k.a.get("aria-label"):
                        k.a["class"] += " vf-dup"
                    box.kids += ["\n", k]
                    n = j
                    while n < len(kids) and isinstance(kids[n], str) and not kids[n].strip():
                        n += 1
                    nxt = kids[n] if n < len(kids) else None
                    if not (isinstance(nxt, El) and nxt.a.get("data-fold") == fold):
                        break
                    k = nxt
                    k.a.pop("data-fold")
                    del kids[j:n + 1]
            i += 1
    for el, parents in list(walk_with_parents(root)):
        if el.tag == "a" and "fn" in el.classes().split():
            label = el.a["href"][len("#note-"):]
            if label not in order:
                order.append(label)
            refs[label] += 1
            rid = f"ref-{label}" + ("" if refs[label] == 1 else f"-{refs[label]}")
            note = numbers.text(re.sub(r"<[^>]+>", "", md_inline(notes[label])), here)
            a = El("a", {"href": f"#note-{label}", "id": rid, "data-note": html.unescape(note), "aria-label": "Note: " + html.unescape(note)},
                   [str(order.index(label) + 1)])
            parents[-1].kids[parents[-1].kids.index(el)] = El("sup", {"class": "fn"}, [a])
        elif el.tag == "aside" and el.classes().startswith("box "):
            ic, word = BOX_WORDS[el.classes().split()[1]]
            el.kids[:0] = frag(f'<p class="box-k">{icon(ic)}{word}</p>')
        elif el.tag == "article" and el.classes().startswith("ex "):
            ic, word = EX_KINDS[el.classes().split()[1]]
            examples += 1
            n = examples
            el.a["class"] = "ex" + (" try" if ic == "pencil" else "")
            kids, run = [], None                              # each run of steps in one box; text written between steps stays between them
            for k in el.kids:
                if isinstance(k, El) and k.tag == "details" and k.classes() == "step":
                    k.a.pop("class")
                    if run is None:
                        run = El("div", {"class": "steps"}, [])
                        kids.append(run)
                    run.kids += ["\n", k]
                elif isinstance(k, str) and not k.strip():
                    kids.append(k)
                else:
                    run = None
                    kids.append(k)
            el.kids = kids
            if ic == "pencil":                                # no answer on the page: say what to do, with the message for the tutor
                q = html.escape(next(k for k in el.kids if isinstance(k, El) and k.tag in ("h3", "h4")).text())
                el.kids += frag(f'<p class="do">{TRY_TEXT} <button type="button" class="tutor-btn" data-stop="ask" data-secs="{q}" '
                                f'aria-label="{BUTTON} about the question {q}">{BUTTON}</button></p>')
            el.kids[:0] = frag(f'<p class="ex-k">{icon(ic)}<span>{word} {n}</span></p>')
        elif el.tag == "#root" or el.tag in ("style", "script"):
            pass
        for i, k in enumerate(el.kids):
            if isinstance(k, str) and el.tag not in ("style", "script"):
                el.kids[i] = re.sub(r"\bLesson (\d+)", "Lesson \\1", numbers.text(k, here))
    lead = "".join(out(k) for k in root.kids if isinstance(k, El) and k.tag == "p" and k.classes() == "lead")
    toc = []
    for n, s in enumerate(parts, 1):
        h2 = next(k for k in s.kids if isinstance(k, El) and k.tag == "h2")
        covers = [c for c in s.a.pop("data-covers", "").split("|") if c]
        anchors = "".join(f'<span id="{B.heading_slug(c)}"></span>' for c in covers if B.heading_slug(c) != s.a.get("id"))
        s.kids[s.kids.index(h2):s.kids.index(h2)] = frag(f'<p class="part">Part {n}</p>{anchors}')
        subs = [k for k in s.kids if isinstance(k, El) and k.tag == "h3" and k.a.get("id")]
        sub = "".join('<li><a href="#%s">%s</a></li>' % (h.a["id"], html.escape(h.a.pop("data-toc", None) or h.text())) for h in subs)
        toc.append('<li><a href="#%s">%s</a>%s</li>' % (s.a["id"], html.escape(h2.text()), f"<ul>{sub}</ul>" if sub else ""))
    article = "\n".join(out(k) for k in root.kids if isinstance(k, El) and k.tag in ("section", "style"))
    return article, lead, "".join(toc), order, parts


def build_page(domain, lesson_id, links=False, cache=None, sources=None, src=None, les=None):
    les = les or Lesson(domain, lesson_id)
    path = page_path(les)
    src = src if src is not None else path.read_text(encoding="utf-8")
    rep = check_page(les, src)
    if rep.fails:
        raise PageError("\n".join(rep.lines()))
    folder, course, numbers, here = les.folder, les.course, les.numbers, les.id
    sets = [s for s in quality.load_figure_sets(folder).values() if s["lesson"] == here]
    figures, js, _ = B.figure_assets(folder, sets)
    figures = numbers.data(figures, here)
    root = parse(src)
    parts_n = len([k for k in root.kids if isinstance(k, El) and k.tag == "section"])
    practice = B.practice_file(here) if B.practice_sections(folder, course, les.l) else None
    for n, s in enumerate([k for k in root.kids if isinstance(k, El) and k.tag == "section"], 1):
        secs = html.escape("|".join(c for c in s.a.get("data-covers", "").split("|") if c))
        end = n == parts_n
        later = ""
        if end and practice:
            later = f'<p class="later">Later, for a spare moment: <a href="{B.practice_file(here)}">practice the names on their own page</a>.</p>'
        s.kids += frag(f'<div class="stop{" end" if end else ""}"><p class="stop-k">{icon("speech-bubble")}'
                       f'{"End of the lesson" if end else f"End of part {n}"}</p><p>{END_TEXT if end else STOP_TEXT}</p>'
                       f'<button type="button" class="tutor-btn" aria-label="{BUTTON} {f"about part {n} and the end-of-lesson questions" if end else f"about part {n}"}" '
                       f'data-stop="{"end" if end else n}" data-secs="{secs}">{BUTTON}</button>{later}</div>')
    article, lead, toc, order, parts = compose(root, figures, les.notes, numbers, here)
    glossary = quality.load_glossary(folder)
    terms = [{"term": e["term"], "match": e.get("match", []), "definition": e["definition"], "also": e.get("also_called", []),
              "verified": e["status"] == "verified"} for e in quality.glossary_terms_in(les.md, glossary)] if glossary else []
    title = numbers.text(les.l["title"], here)
    data = {"domain": domain, "courseTitle": course["title"], "lessonId": here, "lessonName": numbers.name(here), "lessonTitle": title,
            "repoUrl": B.REPO_URL, "lessonPath": f"courses/{domain}/{les.l['lesson_file']}", "bankPath": f"courses/{domain}/{les.l.get('assessment_file')}", "blockPhrases": B.BLOCK_PHRASES}
    photos = B.photo_data(sources or folder / "sources" / "files", [f for s in sets for f in s.get("figures", [])],
                          Path(cache or (study.ROOT / "site" / ".cache")) / "photos", tracked=folder / "visuals" / "photos")
    photos = numbers.data(photos, here)
    notes = "".join(f'<li id="note-{k}">{numbers.text(md_inline(les.notes[k]), here)} <a href="#ref-{k}" aria-label="Back to the text">↩</a></li>' for k in order)
    catalog = {s["id"]: s for s in (study.load_catalog(folder) or {"sources": []})["sources"]}
    refs = next((ls for h, ls in sections_of(les.raw) if B._norm(h).startswith("references")), [])
    cited = [k for k in re.findall(r"^- \*\*([\w.-]+):\*\*", "\n".join(refs), re.M) if k in catalog]
    srcs = "".join(f"<li>{md_inline(catalog[k]['link']) if catalog[k].get('link') else html.escape(catalog[k].get('authors', '')) + ', <em>' + html.escape(catalog[k]['title']) + '</em> (' + str(catalog[k].get('year', '')) + ').'}</li>" for k in cited)
    about = (f'<p><a href="{B.ABOUT_FILE}">About this course</a>: how the lessons were made, who has checked them, and how to study with a tutor.</p>'
             if links else f"<p>{html.escape(B.made_with_ai(course))}</p>")
    words_n = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    minutes = f"About {les.l['time_minutes']} minutes, in " if les.l.get("time_minutes") else "In "
    fill = {"title": html.escape(f"{numbers.name(here)}: {title}"), "fonts": B.FONTS, "figure_css": figure_css(folder),
            "css": (KIT / "lesson.css").read_text(encoding="utf-8"), "course": f'<a href="{B.INDEX_FILE}">{html.escape(course["title"])}</a>' if links else html.escape(course["title"]), "place": numbers.place(here),
            "toc": toc, "heading": html.escape(title), "lead": lead, "article": article,
            "meta": f"{minutes}{words_n[parts_n] if parts_n < len(words_n) else parts_n} parts. At the end of each part, stop and talk it over with your tutor.",
            "notes": f'<ol class="notes">{notes}</ol>', "sources": srcs, "footer": f"<p>{html.escape(B.MANUAL)}</p>\n{about}",
            "dialog": dialog(), "photos": f'<script type="application/json" id="photo-data">{B.esc_json(photos)}</script>\n' if photos else "",
            "figure_js": numbers.script("\n".join(js), here), "js": page_js(), "data": B.esc_json(dict(data, figures=figures, terms=numbers.data(terms, here), practiceUrl=practice))}
    shell = (KIT / "shell.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m[1]], shell)


def write_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    B.write_atomic(path, text, newline="\n")


# ---------------------------------------------------------------- new
def new_page(les):
    heads = [h for h, _ in les.sections]
    home = {f["id"]: next((h for h in heads if B._norm(h).startswith(B._norm(f["after_heading"]))), heads[-1]) for f in les.figures}
    res, k = [], 0
    for n, part in enumerate(les.parts, 1):
        covers = "|".join(short(h) for h in part)
        body = []
        for j, head in enumerate(part):
            lines = les.sections[k][1]
            k += 1
            shown = B.learner_headings("## " + head)[0][3:]
            if j:
                body.append(f'<h3 id="{B.heading_slug(head)}">{html.escape(shown)}</h3>')
            blocks = md_blocks(lines)
            mine = [f for f in les.figures if home[f["id"]] == head]
            html_blocks = [md_html([b], scaffold=True, h=1 if j else 0) for b in blocks]
            slots = {i: [] for i in range(len(blocks) + 1)}
            for f in mine:
                at = len(blocks)
                if f.get("position") == "start":
                    at = 0
                elif f.get("after_text"):
                    want = B._norm(f["after_text"])
                    at = next((i + 1 for i, h in enumerate(html_blocks) if want in B._norm(re.sub(r"<[^>]+>", "", h))), at)
                slots[at].append(f'<figure-slot id="{f["id"]}"></figure-slot>')
            for i in range(len(blocks) + 1):
                body += slots[i] + ([html_blocks[i]] if i < len(blocks) else [])
        first = les.parts[n - 1][0]
        res.append(f'<section id="{B.heading_slug(first)}" data-part="{n}" data-covers="{html.escape(covers)}">\n'
                   f'<h2>{html.escape(B.learner_headings("## " + first)[0][3:])}</h2>\n' + "\n".join(b for b in body if b) + "\n</section>")
    return "\n\n".join(res) + "\n"


# ---------------------------------------------------------------- the style guide
def guide_html():
    """The style guide: tokens, type, space and icons from the real files, and every component built by the real build."""
    les = Lesson(study.domains()[0] if "engine-mechanics" not in study.domains() else "engine-mechanics", "L01")
    light, dark, _, phone, _ = tokens()
    theme_d = dict(light, **dark)
    jobs = dict(re.findall(r"^\| `(--[\w-]+)` \| #\w+ \| #\w+ \| (.*?) \|", (DESIGN / "foundations.md").read_text(encoding="utf-8"), re.M))
    sw = "".join(f'<tr><td><span class="g-sw" style="background:var({t})"></span></td><td><code>{t}</code></td><td>{html.escape(j)}</td></tr>' for t, j in jobs.items())
    con = "".join(f"<tr><td>{html.escape(w)}</td><td>{a:.1f}:1</td><td>{b:.1f}:1</td></tr>"
                  for (w, a), (_, b) in zip(pairs(light), pairs(theme_d)))
    sizes = "".join(f'<p style="font-size:var({t});line-height:var(--lh-{t[4:]});margin:0 0 var(--s3)"><code>{t}</code> {light[t]} / {phone.get(t, light[t])}: '
                    f'Two TDCs in one cycle</p>' for t in light if t.startswith("--t-"))
    space = "".join(f'<p style="margin:0 0 var(--s2)"><code>{t}</code> {light[t]} <span class="g-bar" style="width:var({t})"></span></p>' for t in light if re.fullmatch(r"--s\d", t))
    icons = json.loads((KIT / "icons.json").read_text(encoding="utf-8"))["icons"]
    ics = "".join(f'<li>{icon(n)} <code>{n}</code>: {html.escape(", ".join(v["words"]))}</li>' for n, v in icons.items())
    src = (KIT / "guide.html").read_text(encoding="utf-8")
    les.figures = [f if f["id"] == "strokes" else dict(f, fold=f["title"]) for f in les.figures if f["id"] in ("strokes", "valve-train")]
    les.notes = {"1": "Heywood 1988, p. 10."}
    root = parse(src)
    for n, s in enumerate([k for k in root.kids if isinstance(k, El) and k.tag == "section"], 1):
        end = s.a.pop("data-end", None)
        later = '<p class="later">Later, for a spare moment: <a href="#guide-components">practice the names on their own page</a>.</p>' if end else ""
        s.kids += frag(f'<div class="stop{" end" if end else ""}"><p class="stop-k">{icon("speech-bubble")}'
                       f'{"End of the lesson" if end else f"End of part {n}"}</p><p>{END_TEXT if end else STOP_TEXT}</p>'
                       f'<button type="button" class="tutor-btn" aria-label="{BUTTON} about part {n}" data-stop="{"end" if end else n}" data-secs="{html.escape(s.a.get("data-covers", ""))}">{BUTTON}</button>{later}</div>')
    figures = les.numbers.data(les.figures, "L01")
    article, lead, toc, order, _ = compose(root, figures, les.notes, les.numbers, "L01")
    head = (f'<section id="tokens"><h2>Colour</h2><div class="table"><table><thead><tr><th></th><th>Token</th><th>Job</th></tr></thead><tbody>{sw}</tbody></table></div>'
            f'<h3>Contrast, measured</h3><div class="table"><table><thead><tr><th>Text on</th><th>Light</th><th>Dark</th></tr></thead><tbody>{con}</tbody></table></div>'
            f'</section><section id="type"><h2>Type</h2>{sizes}</section><section id="space"><h2>Space</h2>{space}</section>'
            f'<section id="icons"><h2>Icons</h2><ul>{ics}</ul></section>')
    sets = [s for s in quality.load_figure_sets(les.folder).values() if s["lesson"] == "L01"]
    _, js, _ = B.figure_assets(les.folder, sets)
    terms = [{"term": "TDC", "match": ["TDC"], "definition": "Top dead center: the top limit of piston travel.", "also": [], "verified": True}]
    data = {"domain": "guide", "courseTitle": "Style guide", "lessonId": "L00", "lessonName": "Lesson 1", "lessonTitle": "Style guide",
            "repoUrl": B.REPO_URL, "lessonPath": "-", "bankPath": "-", "blockPhrases": B.BLOCK_PHRASES}
    notes = "".join(f'<li id="note-{k}">{md_inline(les.notes[k])} <a href="#ref-{k}" aria-label="Back to the text">↩</a></li>' for k in order)
    fill = {"title": "Style guide for lesson pages", "fonts": B.FONTS, "figure_css": figure_css(les.folder) + ".g-sw{display:inline-block;width:var(--s7);height:var(--s6);border:1px solid var(--line);border-radius:var(--r1)}.g-bar{display:inline-block;height:var(--s3);background:var(--amber-mark);vertical-align:middle}",
            "css": (KIT / "lesson.css").read_text(encoding="utf-8"), "course": "Design system", "place": "Style guide",
            "toc": '<li><a href="#tokens">Colour, type, space, icons</a></li><li><a href="#guide-components">Components</a></li>' + toc,
            "heading": "Style guide for lesson pages", "lead": lead,
            "article": head + article, "meta": "Built from tools/page/lesson.css, icons.json and lesson.js.", "notes": f'<ol class="notes">{notes}</ol>',
            "sources": '<li><a href="https://openlibrary.org/books/OL2386270M">J. B. Heywood, <em>Internal Combustion Engine Fundamentals</em>, 1st ed.</a> (McGraw-Hill, 1988).</li>',
            "footer": f"<p>{html.escape(B.MANUAL)}</p>", "dialog": dialog(), "photos": "",
            "figure_js": les.numbers.script("\n".join(js), "L01"), "js": page_js(), "data": B.esc_json(dict(data, figures=figures, terms=terms, practiceUrl=None))}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m[1]], (KIT / "shell.html").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- commands
def pages(domain):
    folder, course = study.load_course(domain)
    return [l["id"] for l in course["lessons"] if (folder / "pages" / f"{l['id']}.html").exists()]


def check(domain, lesson=None, shared=True):
    """(ok, report lines) for one page or all of them, with the shared stylesheet and guide when shared."""
    lines, ok = [], True
    if shared:
        rep = Report("lesson.css")
        sheet(rep)
        guide_cover(rep)
        lines += rep.lines()
        ok = not rep.fails
    for lid in [lesson] if lesson else pages(domain):
        les = Lesson(domain, lid)
        if not page_path(les).exists():
            return False, lines + [f"{lid}: no page (python3 tools/lesson_page.py new {lid})"]
        rep = check_page(les, page_path(les).read_text(encoding="utf-8"))
        lines += rep.lines()
        ok = ok and not rep.fails
    return ok, lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["new", "check", "build", "guide"])
    ap.add_argument("lesson", nargs="?")
    ap.add_argument("--domain", default="engine-mechanics")
    ap.add_argument("--out")
    ap.add_argument("--sources", help="the course's source files, for photos with no tracked image")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if a.command == "new":
            les = Lesson(a.domain, a.lesson)
            path = page_path(les)
            if path.exists():
                raise PageError(f"{path} exists; new never overwrites a page")
            write_atomic(path, new_page(les))
            print(f"wrote {path}")
        elif a.command == "check":
            ok, lines = check(a.domain, a.lesson)
            print("\n".join(lines))
            return 0 if ok else 1
        elif a.command == "build":
            if not (a.lesson and a.out):
                raise PageError("build needs a lesson and --out")
            target = Path(a.out) / f"{a.lesson}.html"
            write_atomic(target, build_page(a.domain, a.lesson, sources=a.sources))
            print(f"wrote {target}")
        else:
            if not a.out:
                raise PageError("guide needs --out")
            write_atomic(Path(a.out) / "style-guide.html", guide_html())
            print(f"wrote {Path(a.out) / 'style-guide.html'}")
    except PageError as e:
        print(str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
