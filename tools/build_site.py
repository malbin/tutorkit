#!/usr/bin/env python3
"""Build static lesson pages: approved lesson text + the lesson's interactive figures + messages to paste into a tutor.

    python3 tools/build_site.py [--domain D] [--lesson L] [--out DIR]

Writes DIR/<lesson>.html (one self-contained file per teachable lesson), DIR/index.html and DIR/about.html, and for every lesson with a
names practice (METHOD.md section 14) DIR/<lesson>-practice.html: only that lesson's
practice sets, each opened ready to use, for a spare moment without the lesson text (see practice_page). DIR is the
destination itself; without --out it is site/<domain>. Only when the repository holds several courses and no --domain is
given does one run build them all, each into DIR/<domain>.
The lesson Markdown is embedded and rendered in the browser (marked, from cdnjs), so the page always shows the validated
text. What the page does not show the learner (tutor notes, Explore questions, sections that give away answers) is left out
of the embedded text too (learner_markdown), so the page source does not hold it either. One more change: lesson ids are creation labels, so readers see each lesson's place in the curriculum's study order
instead ("Lesson 3"; class ReaderNumbers). File names, links and commands keep the ids. Figure sets come from courses/<d>/visuals/figures.json and are inlined. Learner state is never
included. Stdlib only.

Photo figures: a figures.json entry with a "photo" object shows a source image with labels drawn over it (module
visuals/photo-figures.js). "file" is the source image's path relative to courses/<d>/sources/files/, or "pdf": {"file",
"page", "image"} takes a 1-bit figure out of a scanned PDF (tools/scan/pdf_figure.py). Optional "sha256" pins the exact
source file the labels were placed on; "crop" [x, y, w, h] and label points are in the source image's pixels. The image
comes from the first of these that has it:

1. courses/<d>/visuals/photos/ (tracked in git): the ready-made image, already cropped and resized, so a fresh clone
   builds complete pages with nothing but Python. Only images whose license allows redistribution are kept there, with
   their credits (CREDITS.md). photos.json lists each one with its checksum, the region of the source image it covers, and
   the source, checksum, crop and width it was made from; it is used only while all of those match the figure's entry.
2. courses/<d>/sources/files/ (local only, never committed: it holds copyrighted books). The image is cropped and
   downscaled to "max_width" pixels and re-encoded as JPEG when a resizer is available (Pillow if installed, else
   System.Drawing on Windows); otherwise a small file is inlined as it is and a large one is left out.

Each image is inlined as a data URI. If neither place has a usable image, the page shows a "photo not available on this
machine" placeholder, and the labels and credit still show. tools/export_photos.py writes the tracked images.

Figures that follow one another and have the same "fold" text are shown in one box with that text as its title, closed
until the learner opens it or a names practice leads into it. Use it when a section would otherwise grow long.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quality  # noqa: E402
import study    # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent / "scan"))
import pdf_figure  # noqa: E402

PHOTO_MAX_WIDTH = 1400          # default output width in pixels for a resized photo
PHOTO_ASIS_LIMIT = 700_000      # without a resizer, inline a file as it is only up to this size (bytes)
PAGE_PHOTO_BUDGET = 2_600_000   # inlined image bytes per page (before base64); later photos are left out past this
PHOTO_MISSING = "Photo not available on this machine"

# Where the project is published. The index page links to it, and the "chat app" prompt on every lesson page sends a chat
# tutor there (with TUTOR.md at its root). Change it here only.
REPO_URL = "https://github.com/malbin/tutorkit"
TOOL_NAME = "tutorkit"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">')

# Every page says its character set first, so that "0°" and the like show as written also when a page is opened from disk.
CHARSET = '<meta charset="utf-8">'

MARKED = "https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js"

# How the learner reads a lesson: one chunk at a time, chatting with the tutor after each, then a closing session.
# Each chunk lists heading prefixes (matched case-insensitively against the section heading, in lesson order).
# Sections matching no chunk and no tutor-facing prefix are shown as they are, in place.
CHUNKS = [
    ["Orientation", "Objectives", "Prerequisites"],
    ["Core definitions"],
    ["Core mechanism"],
    ["Worked examples"],
    ["Counterexamples and boundary", "Shop connection"],
]
# A lesson can split a long chunk: a section whose heading starts with a chunk prefix followed by CONTINUED (for example
# "Core mechanism, continued: <subject words>") forms a chunk of its own, with its own stop, right after the chunk it continues.
CONTINUED = ", continued"
# Tutor-facing sections kept on the page, but collapsed after the closing session. None at present: the list of common
# misconceptions used to be here, and was removed because reading it before the questions gives away what they test.
TUTOR_FACING = []
# Sections removed from the learner page entirely (they show answers or criteria before the learner has tried the questions,
# or, for the misconceptions, the wrong ideas the tutor will probe together with their corrections).
REMOVED = ["Advancement criteria", "Check for understanding", "Common misconceptions"]
# Sections outside the reading parts that get no tutor button of their own: nobody goes back to a tutor from the reference list.
NO_PROMPT = ["References"]
# Labelled lines in a lesson's header and orientation that serve the tutor and the planner, not the reader: the session plan,
# the lesson links (the lessons are taken in order anyway) and where the lesson connects (the tutor's Orient step says it).
# learner_markdown drops each such line.
TUTOR_LINES = ["Curriculum status", "Duration", "Prerequisite lessons", "Where it connects"]

PAGE_CSS = """
/* The page frame shared by every page (lesson, practice, index, About). SHEET_CSS (all pages) and LESSON_CSS (lesson pages)
   follow it and set the type, grid and spacing; FIGURE_TOKENS gives the figures back their own colours.
   The figure scripts use --bg, --panel, --ink, --muted, --line, --brass and --display: inside a figure those keep the values in
   FIGURE_TOKENS. Rules for the page frame use child selectors (article > ...) where a figure inside the article could otherwise be touched.
   Page palette: the figures' own family (the same cool grey ground, hairline, ink and brass), so that a figure plate and the page
   read as one sheet; the two accents are brass (where you are and what you do) and blue (what you can look up). */
:root {
  --bg: #eef0ee; --panel: #f8f9f7; --ink: #1c2326; --muted: #5b676b; --line: #c9cfcc; --brass: #a8752a;
  --ok: #2e7d4f; --warn: #a8752a; --bad: #b5532e;
  --paper: #fbfbf9; --rule: #dde1de; --link: #1d5872; --brass-ink: #7f5416; --shadow: none;
  --display: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif;
  --body: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, "Cascadia Mono", Consolas, monospace;
  --vf-body: #353c3e; --vf-hair: #dde1de; --vf-edge: #9aa3a1; --vf-fill: #7f5416; --vf-on-fill: #ffffff;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) { --bg: #161b1d; --panel: #1e2427; --ink: #e4e8e6; --muted: #9aa6aa; --line: #343d41;
    --brass: #d39a45; --ok: #5fbf86; --warn: #d39a45; --bad: #e2805a; color-scheme: dark;
    --paper: #1a2022; --rule: #2a3235; --link: #8cc6de; --brass-ink: #e0ad62; --shadow: none;
    --vf-body: #cbcfce; --vf-hair: #2a3235; --vf-edge: #4f5a5e; --vf-fill: #d39a45; --vf-on-fill: #1a1304; }
}
:root[data-theme="dark"] { --bg: #161b1d; --panel: #1e2427; --ink: #e4e8e6; --muted: #9aa6aa; --line: #343d41;
  --brass: #d39a45; --ok: #5fbf86; --warn: #d39a45; --bad: #e2805a; color-scheme: dark;
  --paper: #1a2022; --rule: #2a3235; --link: #8cc6de; --brass-ink: #e0ad62; --shadow: none;
  --vf-body: #cbcfce; --vf-hair: #2a3235; --vf-edge: #4f5a5e; --vf-fill: #d39a45; --vf-on-fill: #1a1304; }
[hidden] { display: none !important; }
html, body { margin: 0; }
html { -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body { background: var(--bg); color: var(--ink); font-family: var(--body); font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased; }
a { color: var(--link); text-decoration-thickness: 1px; text-underline-offset: 3px; }
a:hover { text-decoration-thickness: 2px; }
::selection { background: color-mix(in srgb, var(--brass) 35%, transparent); }
.page { max-width: 1180px; margin: 0 auto; padding-block: 20px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }
.crumbs { font-family: var(--mono); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--brass-ink);
  padding-bottom: 10px; border-bottom: 1px solid var(--line); margin-bottom: 22px; }
.crumbs a { color: inherit; text-decoration: none; }
.crumbs a:hover { text-decoration: underline; }
h1 { font-family: var(--display); font-weight: 700; font-size: clamp(34px, 5.5vw, 54px); line-height: 1.02; letter-spacing: -.005em; margin: 0 0 14px; text-wrap: balance; }
.duration { color: var(--muted); font-size: 15px; margin: 0 0 16px; }
.layout { display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 36px; align-items: start; }
@media (max-width: 900px) { .layout { grid-template-columns: minmax(0, 1fr); gap: 20px; } .toc { position: static !important; } }
.toc { position: sticky; top: calc(16px + env(safe-area-inset-top, 0px)); font-size: 14px; line-height: 1.35;
  max-height: calc(100vh - 32px); overflow-y: auto; }
.toc .label { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-bottom: 8px; }
.toc summary.label { list-style: none; }
.toc summary.label::-webkit-details-marker { display: none; }
.toc-links { display: grid; gap: 1px; }
.toc a { display: block; color: var(--muted); text-decoration: none; padding: 4px 0 4px 12px; border-left: 2px solid var(--rule); }
.toc a:hover { color: var(--ink); border-left-color: var(--line); }
.toc a.here { color: var(--ink); border-left-color: var(--brass); font-weight: 500; }
.toc a.stop { font-family: var(--mono); font-size: 12px; letter-spacing: .02em; }
@media (min-width: 901px) { .toc summary.label { pointer-events: none; } }
@media (max-width: 900px) {
  .toc-box { border: 1px solid var(--line); border-radius: 6px; background: var(--panel); }
  .toc summary.label { pointer-events: auto; cursor: pointer; margin: 0; padding: 12px 14px; min-height: 20px; display: flex; justify-content: space-between; align-items: center; }
  .toc summary.label::after { content: ""; width: 7px; height: 7px; border-right: 2px solid currentColor; border-bottom: 2px solid currentColor; transform: translateY(-2px) rotate(45deg); }
  .toc-box[open] summary.label::after { transform: translateY(2px) rotate(-135deg); }
  .toc-links { padding: 0 14px 12px; }
  .toc a { padding: 6px 0 6px 12px; }
}
article { min-width: 0; }
article > :not(.fig-block, .fig-fold) { max-width: 70ch; }
article h2 { font-family: var(--display); font-weight: 600; font-size: 30px; letter-spacing: .01em; margin: 40px 0 8px;
  display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; text-wrap: balance; scroll-margin-top: 16px; }
article > h2:not(.fig-block), article > h3:not(.fig-block), article > .howto:not(.fig-block), article > .stop-box:not(.fig-block) { max-width: 44rem; }
article > h2 { line-height: 1.1; margin: 52px 0 12px; padding-top: 16px; border-top: 1px solid var(--line); }
article > .howto + h2 { margin-top: 28px; }
article table { display: block; overflow-x: auto; border-collapse: collapse; margin: 14px 0 18px; font-size: 15px; font-variant-numeric: tabular-nums; }
article th, article td { border: 1px solid var(--line); padding: 6px 9px; text-align: right; vertical-align: bottom; }
article th:first-child, article td:first-child { text-align: left; }
/* a table wider than the text column scrolls inside its own box; the :not() outweighs the 70ch rule above, whose 70ch can be wider than a phone */
article > table:not(.fig-block) { width: max-content; max-width: min(100%, 70ch); border: 1px solid var(--line); border-radius: 6px; background: var(--paper); margin: 18px 0 22px; }
article > table th, article > table td { border-width: 0 0 1px 0; border-color: var(--rule); padding: 7px 12px; }
article > table th { background: var(--panel); border-bottom: 1px solid var(--line); font-weight: 600; line-height: 1.35; }
article > table tr:last-child td { border-bottom: 0; }
@media (max-width: 560px) { article table { font-size: 13px; } article th, article td { padding: 5px 6px; } article > table th, article > table td { padding: 6px 8px; } }
article h3 { font-family: var(--display); font-size: 22px; margin: 24px 0 6px; }
article > h3 { margin-top: 30px; }
article p, article li { margin: 0 0 10px; }
article > p, article > ul, article > ol { margin-bottom: 14px; }
article ul, article ol { padding-left: 22px; }
article li::marker { color: var(--muted); }
article strong { font-weight: 600; }
article sub { font-size: .72em; line-height: 0; }
article code { font-family: var(--mono); font-size: .9em; background: var(--panel); border: 1px solid var(--line); border-radius: 3px; padding: 0 4px; }
article pre { font-family: var(--mono); font-size: 13px; line-height: 1.45; background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 12px; overflow-x: auto; }
article pre code { border: 0; padding: 0; background: none; }
article > blockquote { margin: 16px 0; padding: 4px 0 4px 16px; border-left: 3px solid var(--line); color: var(--muted); }
article > hr { border: 0; border-top: 1px solid var(--line); margin: 28px 0; }
.howto { max-width: 70ch; margin: 0 0 18px; padding: 12px 16px; border: 1px solid var(--line); border-left: 4px solid var(--brass); border-radius: 6px; background: var(--panel); display: grid; gap: 10px; }
.howto p { margin: 0; }
.howto, .stop-box { box-sizing: border-box; }
.stop-box { max-width: 70ch; margin: 36px 0 12px; padding: 16px 20px 18px; border: 1px solid var(--line); border-top: 4px solid var(--brass); border-radius: 6px;
  background: var(--panel); box-shadow: var(--shadow); display: grid; gap: 8px; }
.stop-box .kicker { font-family: var(--mono); font-size: 11.5px; letter-spacing: .08em; text-transform: uppercase; color: var(--brass-ink); }
.stop-box strong { font-family: var(--display); font-size: 24px; font-weight: 600; line-height: 1.15; }
.stop-box p { margin: 0; color: var(--ink); }
.stop-box .tutor-btn { justify-self: start; margin-top: 6px; }
article details.after { max-width: 70ch; margin: 28px 0; border: 1px solid var(--line); border-radius: 6px; padding: 8px 14px; background: var(--panel); }
article details.after > summary { cursor: pointer; font-family: var(--display); font-size: 22px; font-weight: 600; }
article details.after h2 { font-size: 24px; margin-top: 20px; }
/* The two kinds of tutor button: a small one beside a section heading, and the main one in a stop box. */
.tutor-btn { font-family: var(--mono); font-size: 12px; font-weight: 400; letter-spacing: 0; color: var(--muted); background: var(--paper); border: 1px solid var(--line);
  border-radius: 4px; padding: 3px 10px; cursor: pointer; line-height: 1.4; }
.tutor-btn:hover { color: var(--ink); border-color: var(--brass); }
.stop-box .tutor-btn, .dialog .row button.primary { font-family: var(--body); font-size: 15px; font-weight: 600; color: var(--paper); background: var(--ink); border: 1px solid var(--ink);
  border-radius: 6px; padding: 9px 16px; min-height: 44px; }
.stop-box .tutor-btn:hover, .dialog .row button.primary:hover { background: color-mix(in srgb, var(--ink) 86%, var(--brass)); }
button { font-family: var(--body); font-size: 14px; font-weight: 500; color: var(--ink); background: var(--bg); border: 1px solid var(--line); border-radius: 4px; padding: 7px 12px; cursor: pointer; }
button:hover { border-color: var(--muted); }
button.primary { background: var(--ink); color: var(--panel); border-color: var(--ink); }
button:focus-visible, a:focus-visible, input:focus-visible, summary:focus-visible, textarea:focus-visible, [tabindex]:focus-visible { outline: 2px solid var(--brass); outline-offset: 2px; }
.fig-block { margin: 22px 0 28px; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 16px; }
article > .fig-block, .fig-fold { box-shadow: var(--shadow); }
.fig-fold { margin: 22px 0 28px; border: 1px solid var(--line); border-radius: 8px; padding: 0 12px; background: var(--panel); }
.fig-fold > summary { cursor: pointer; padding: 14px 4px; font-family: var(--display); font-weight: 600; font-size: 19px; }
.fig-fold:not(.set) > summary { list-style: none; display: flex; align-items: center; gap: 12px; }
.fig-fold:not(.set) > summary::-webkit-details-marker { display: none; }
.fig-fold:not(.set) > summary::before { content: ""; flex: none; width: 7px; height: 7px; margin: 0 3px; border-right: 2px solid var(--brass); border-bottom: 2px solid var(--brass);
  transform: rotate(-45deg); transition: transform .15s; }
.fig-fold:not(.set)[open] > summary::before { transform: rotate(45deg); }
.fig-fold > summary:hover { color: var(--brass-ink); }
.fig-fold > .fig-block { margin: 0 0 12px; }
.fig-block > header { display: grid; gap: 2px; margin-bottom: 12px; max-width: 75ch; }
.fig-block .fig-title { font-family: var(--display); font-weight: 600; font-size: 22px; }
.fig-block .fig-caption { color: var(--muted); font-size: 14px; }
.fig { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: 20px; align-items: start; }
@media (max-width: 760px) { .fig { grid-template-columns: 1fr; } }
.fig-engine { position: relative; min-width: 0; }
.fig-engine svg { width: 100%; height: auto; display: block; max-height: 620px; }
.fig-hint { font-size: 13px; color: var(--muted); margin: 6px 0 0; }
.fig-part { cursor: help; outline: none; }
.fig-part.fig-hot { filter: drop-shadow(0 0 3px var(--brass)); }
.fig-tip { position: absolute; z-index: 5; background: var(--ink); color: var(--panel); border-radius: 6px; padding: 8px 10px; font-size: 13px;
  line-height: 1.4; display: grid; gap: 2px; pointer-events: none; box-shadow: 0 4px 14px rgba(0,0,0,.25); }
.fig-tip strong { font-weight: 600; color: inherit; }   /* not the page's colour for bold words: that is the tip's own background */
.fig-side { display: grid; gap: 14px; min-width: 0; align-content: start; }
.fig-readout { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 16px; margin: 0; }
.fig-readout div { display: grid; min-width: 0; }
.fig-readout dt { font-family: var(--mono); font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); }
.fig-readout dd { margin: 0; font-family: var(--display); font-size: 24px; font-weight: 600; font-variant-numeric: tabular-nums; }
.fig-readout dd.small { font-family: var(--body); font-size: 15px; font-weight: 500; }
.fig-state { border-left: 3px solid var(--brass); padding-left: 10px; min-height: 3.2em; margin: 0; }
.fig-controls { display: flex; flex-wrap: wrap; gap: 8px; }
.fig-speed { display: grid; gap: 4px; font-family: var(--mono); font-size: 12px; color: var(--muted); }
.fig-speed input { width: 100%; accent-color: var(--brass); }
.fig-strip svg { width: 100%; height: auto; display: block; touch-action: none; cursor: ew-resize; }
.fig-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 13px; color: var(--muted); }
.fig-feedback { min-height: 3em; margin: 0; }
.fig-feedback.good { border-left: 3px solid var(--ok); padding-left: 10px; }
.fig-feedback.bad { border-left: 3px solid var(--bad); padding-left: 10px; }
.dialog { position: fixed; inset: auto 0 0 0; z-index: 20; background: var(--panel); border-top: 3px solid var(--brass);
  padding: 16px max(16px, env(safe-area-inset-right, 0px)) calc(16px + env(safe-area-inset-bottom, 0px)) max(16px, env(safe-area-inset-left, 0px));
  box-shadow: 0 -8px 28px rgba(0,0,0,.22); display: grid; gap: 10px; max-height: 85vh; overflow-y: auto; }
.dialog > * { width: 100%; max-width: 760px; justify-self: center; box-sizing: border-box; }
.dialog .dlg-title { font-family: var(--display); font-size: 22px; font-weight: 600; line-height: 1.15; }
.dialog .dlg-hint { margin: -4px 0 0; color: var(--muted); font-size: 14px; }
.dialog textarea { width: 100%; min-height: 4.5em; resize: vertical; font-family: var(--mono); font-size: 13px; line-height: 1.5; background: var(--paper); color: var(--ink); border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px; }
.dialog .row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.dialog .row button { min-height: 44px; border-radius: 6px; padding: 9px 16px; font-size: 15px; background: var(--paper); }
.dialog .row button.primary { background: var(--ink); }
.dialog [data-a=status] { font-size: 14px; color: var(--muted); }
.dialog .dlg-choice { display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 0; padding: 0; border: 0; font-size: 15px; }
.dialog .dlg-choice legend { padding: 0; margin-bottom: 4px; font-size: 14px; color: var(--muted); }
.dialog .dlg-choice label { display: inline-flex; align-items: center; gap: 8px; min-height: 36px; cursor: pointer; }
.dialog .dlg-choice input { accent-color: var(--brass); width: 18px; height: 18px; margin: 0; }
.gl { text-decoration: underline dotted var(--brass); text-underline-offset: 3px; cursor: help; }
.gl:focus-visible { outline: 2px solid var(--brass); outline-offset: 2px; border-radius: 2px; }
.gl-tip { position: absolute; z-index: 20; background: var(--ink); color: var(--panel); border-radius: 6px; padding: 8px 10px;
  font-size: 13px; line-height: 1.45; display: grid; gap: 2px; box-shadow: 0 4px 16px rgba(0,0,0,.18); }
.gl-tip[hidden] { display: none; }
footer { margin-top: 56px; padding-top: 16px; border-top: 1px solid var(--line); color: var(--muted); font-size: 13px; max-width: 80ch; display: grid; gap: 6px; }
footer p { margin: 0; }
@media (max-width: 560px) {
  h1 { margin-bottom: 12px; }
  article > h2 { font-size: 27px; margin-top: 44px; }
  .stop-box { padding: 14px 16px 16px; }
  .stop-box strong { font-size: 22px; }
  .stop-box .tutor-btn { justify-self: stretch; }
}
@media (prefers-reduced-motion: reduce) { * { scroll-behavior: auto !important; transition: none !important; } }
"""

# The figures' own colours and lettering face, set back inside every figure block and fold, in both themes. Every drawing,
# scan and photo reads these variables, so inside a plate it renders exactly as before the page took its own type and grid.
# Keep these values as they are: the drawings were made and checked against them.
FIGURE_TOKENS = """
.fig-block, .fig-fold { --bg: #eef0ee; --panel: #f8f9f7; --ink: #1c2326; --muted: #5b676b; --line: #c9cfcc; --brass: #a8752a; --ok: #2e7d4f; --warn: #a8752a; --bad: #b5532e;
  --paper: #fbfbf9; --rule: #dde1de; --link: #1d5872; --brass-ink: #7f5416; --shadow: 0 1px 2px rgba(28,35,38,.06), 0 2px 8px rgba(28,35,38,.05);
  --display: "Barlow Condensed", "Arial Narrow", "Roboto Condensed", sans-serif; --vf-hair: #c9cfcc; }
/* and the text size and line height the figures were laid out at */
.fig-block, .fig-fold { font-size: 16px; line-height: 1.6; }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) .fig-block, :root:not([data-theme="light"]) .fig-fold { --bg: #161b1d; --panel: #1e2427; --ink: #e4e8e6; --muted: #9aa6aa; --line: #343d41;
    --brass: #d39a45; --ok: #5fbf86; --warn: #d39a45; --bad: #e2805a; --paper: #1a2022; --rule: #2a3235; --link: #8cc6de; --brass-ink: #e0ad62;
    --shadow: 0 1px 2px rgba(0,0,0,.3); --vf-hair: #343d41; }
}
:root[data-theme="dark"] .fig-block, :root[data-theme="dark"] .fig-fold { --bg: #161b1d; --panel: #1e2427; --ink: #e4e8e6; --muted: #9aa6aa; --line: #343d41;
  --brass: #d39a45; --ok: #5fbf86; --warn: #d39a45; --bad: #e2805a; --paper: #1a2022; --rule: #2a3235; --link: #8cc6de; --brass-ink: #e0ad62;
  --shadow: 0 1px 2px rgba(0,0,0,.3); --vf-hair: #343d41; }
"""

# Type, spacing and the parts every page shares: one sheet with two edges. Prose runs down the reading edge,
# names hang on the label edge to its left, figures span both, and the figure plate is the page's only surface.
# Type scale 1.25 (label 12, small 14.5, body 18, lead 22.5, h2 35, h1 55); space scale s1..s7 (4 8 16 24 40 64 104).
SHEET_CSS = """
:root { --vf-label: 224px; --vf-gap: 32px; --vf-text: 688px; --vf-wide: 944px; --vf-over: 24px; --vf-pad: 16px;
  --s1: 4px; --s2: 8px; --s3: 16px; --s4: 24px; --s5: 40px; --s6: 64px; --s7: 104px;
  --t-label: 12px; --t-small: 14.5px; --t-body: 18px; --t-lead: 22.5px; --t-h2: 35px; --t-h1: 55px; }
html { scroll-padding-top: 24px; }
body { background: var(--bg); color: var(--vf-body); font-family: var(--body); font-size: var(--t-body); line-height: 1.667;
  font-feature-settings: "kern", "liga", "calt"; text-rendering: optimizeLegibility; }
::selection { background: color-mix(in srgb, var(--brass) 38%, transparent); }
a { color: var(--link); text-decoration-thickness: 1px; text-underline-offset: 3px; transition: color .14s ease-out; }
button, .toc a, .gl, summary { transition: color .14s ease-out, background-color .14s ease-out, border-color .14s ease-out, box-shadow .14s ease-out; }
button:focus-visible, a:focus-visible, input:focus-visible, summary:focus-visible, textarea:focus-visible, [tabindex]:focus-visible { outline: 2px solid var(--brass); outline-offset: 3px; border-radius: 3px; }
.crumbs { font: 500 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; color: var(--brass-ink); border: 0; padding: 0; margin: 0 0 var(--s3); }
h1 { font: 600 var(--t-h1)/1.05 var(--body); letter-spacing: -.022em; color: var(--ink); margin: 0 0 var(--s5); max-width: var(--vf-wide); text-wrap: balance; }
/* the one ornament: the lesson's length drawn as a dimension line */
.duration { font: 400 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); margin: 0 0 var(--s6);
  max-width: var(--vf-wide); display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; column-gap: var(--s3); }
.duration::before, .duration::after { content: ""; height: 9px; background: linear-gradient(var(--vf-edge), var(--vf-edge)) center / 100% 1px no-repeat; }
.duration::before { border-left: 1px solid var(--vf-edge); }
.duration::after { border-right: 1px solid var(--vf-edge); }
article strong { font-weight: 600; color: var(--ink); }
.gl { text-decoration: underline dotted var(--link); text-decoration-thickness: 1.5px; text-underline-offset: 4px; }
.gl:hover, .gl:focus-visible { color: var(--link); }
.gl:focus-visible { outline: 2px solid var(--brass); outline-offset: 2px; border-radius: 3px; }
.gl-tip { background: var(--ink); color: var(--bg); border-radius: 8px; padding: 10px 12px; font-size: var(--t-small); line-height: 1.5; box-shadow: 0 6px 24px rgba(0,0,0,.22); }
.tutor-btn { font: 500 12px/1.4 var(--mono); color: var(--muted); background: none; border: 1px solid var(--vf-edge); border-radius: 6px; padding: 4px 10px; }
footer { margin-top: var(--s7); padding-top: var(--s4); border-top: 1px solid var(--vf-edge); max-width: var(--vf-text); font-size: var(--t-small); line-height: 1.55; color: var(--muted); gap: var(--s2); }
.dialog { background: var(--panel); border-top: 1px solid var(--vf-edge); box-shadow: 0 -12px 40px rgba(0,0,0,.24); font-size: 16px; line-height: 1.5; color: var(--ink); }
.dialog .dlg-title { font: 600 var(--t-lead)/1.25 var(--body); letter-spacing: -.01em; }
.dialog textarea { background: var(--bg); border-color: var(--vf-edge); border-radius: 8px; }
.dialog .row button { border-radius: 8px; background: transparent; border-color: var(--vf-edge); color: var(--ink); font-weight: 500; }
.dialog .row button.primary { background: var(--vf-fill); border-color: var(--vf-fill); color: var(--vf-on-fill); font-weight: 600; }
.dialog .row button.primary:hover { background: color-mix(in srgb, var(--vf-fill) 86%, #fff); }
/* a figure: the plate (the original panel and frame line), its title and caption in the page's type; the drawing is not touched */
.fig-block .fig-title { font: 600 var(--t-lead)/1.25 var(--body); letter-spacing: -.01em; color: var(--ink); }
.fig-block .fig-caption { font-size: var(--t-small); line-height: 1.5; color: var(--muted); }
.fig-block > header { gap: 6px; max-width: var(--vf-text); }
.fig-fold > summary { font-family: var(--body); }
/* the list of the names lettered on a drawing: closed under it (foldNameLists); its own box, and a figure's own list box, look alike */
.fig-block details.vf-names:not([open]) ~ :is(.fig-key, .fig-key-desc) { display: none; }
.fig-block .vf-restates { display: none !important; }
.fig-block details.vf-names { margin: var(--s3) 0 0; }
.fig-block :is(details.vf-names, details[class$="keybox"]) > summary { cursor: pointer; width: fit-content; min-height: 24px; padding: 2px 0;
  font: 500 var(--t-small)/1.5 var(--body); color: var(--ink); }
.fig-block :is(details.vf-names, details[class$="keybox"]) > summary:hover { color: var(--link); }
.fig-block details.vf-names[open] ~ .fig-key { margin-top: var(--s2); }
.np-on details.vf-names { display: none !important; }
@media (max-width: 740px) {
  :root { --t-label: 11.5px; --t-small: 14px; --t-body: 17px; --t-lead: 20px; --t-h2: 27px; --t-h1: 34px; --vf-over: 16px; }
  body { line-height: 1.65; }
  .crumbs { font-size: 11px; letter-spacing: .05em; }
  h1 { margin-bottom: var(--s4); }
  .duration { margin-bottom: var(--s5); }
  footer { margin-top: var(--s6); }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  * { transition: none !important; }
  .vf-progress { display: none !important; animation: none !important; }
}
"""

# The lesson page: one grid. Desktop (1300 px and up), 1216 px wide: | label 224 | gap 32 | text 688 | gap 64 | contents 208 |.
# text = the reading column; wide = label + gap + text (headings, chunks with a hanging name, the stop line); the plate = wide
# plus 24 px each side. Rows (.vf-row), chunks (.vf-chunk) and symbols (.vh-*) are added by tagBlocks in PAGE_JS.
LESSON_CSS = """
.page { max-width: calc(var(--vf-wide) + 64px + 208px); padding-top: var(--s6); padding-bottom: var(--s7); box-sizing: content-box;
  padding-left: max(40px, env(safe-area-inset-left, 0px)); padding-right: max(40px, env(safe-area-inset-right, 0px)); }
.layout { display: grid; grid-template-columns: var(--vf-wide) 208px; column-gap: 64px; }
.toc { grid-column: 2; grid-row: 1; top: 40px; max-height: calc(100vh - 80px); font-size: var(--t-small); line-height: 1.4; }
#lesson { grid-column: 1; grid-row: 1; }
#lesson > * { box-sizing: border-box; max-width: none; width: var(--vf-text); margin-left: calc(var(--vf-label) + var(--vf-gap)); margin-right: 0; }
#lesson > h2, #lesson > .vf-chunk, #lesson > .vf-rows, #lesson > .stop-box, #lesson > .howto, #lesson > details.after { width: var(--vf-wide); max-width: none; margin-left: 0; }
#lesson > .fig-block, #lesson > .fig-fold { width: calc(var(--vf-wide) + 2 * var(--vf-over)); margin-left: calc(-1 * var(--vf-over)); }
footer { margin-left: calc(var(--vf-label) + var(--vf-gap)); }

/* contents rail */
.toc .label { font: 500 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; color: var(--muted); margin-bottom: var(--s3); }
.toc-links { gap: 0; counter-reset: vf-toc; }
.toc a { counter-increment: vf-toc; display: grid; grid-template-columns: 26px minmax(0, 1fr); }
.toc a::before { content: counter(vf-toc, decimal-leading-zero); font: 500 11px/1.85 var(--mono); letter-spacing: .04em; color: var(--muted); }
.toc a[href="#tie-it-together"] { counter-increment: none; }
.toc a[href="#tie-it-together"]::before { content: ""; }
.toc a.here::before { color: var(--brass-ink); }
.toc a { color: var(--muted); padding: 6px 0 6px 14px; border-left: 0; box-shadow: inset 1px 0 0 var(--vf-hair); }
.toc a:hover { color: var(--ink); border-left: 0; box-shadow: inset 1px 0 0 var(--vf-edge); }
.toc a.here { color: var(--ink); font-weight: 500; box-shadow: inset 2px 0 0 var(--brass); }

/* prose; its rules stop at the plate: inside a figure the figure's own styles apply */
#lesson > p, #lesson > ul, #lesson > ol { margin-top: 0; margin-bottom: var(--s3); }
#lesson p:not(.fig-block *) { margin-top: 0; margin-bottom: var(--s3); }
#lesson li:not(.fig-block *) { margin-top: 0; margin-bottom: var(--s2); }
#lesson code { font-family: var(--mono); font-size: .86em; background: none; border: 0; padding: 0; color: var(--ink); }
#lesson > h2 { display: block; font: 600 var(--t-h2)/1.15 var(--body); letter-spacing: -.015em; color: var(--ink); margin: var(--s7) 0 var(--s4); padding: 0; border: 0; text-wrap: balance; scroll-margin-top: 32px; }
#lesson > .howto + h2 { margin-top: var(--s6); }
#lesson > h2 .vf-num { display: block; font: 500 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; color: var(--brass-ink); margin-bottom: var(--s2); }
#lesson > h2 .tutor-btn { margin-left: var(--s3); vertical-align: middle; }
#lesson h3 { font: 600 var(--t-lead)/1.3 var(--body); letter-spacing: -.01em; color: var(--ink); margin: var(--s5) 0 var(--s2); }

/* lists: markers hang in the gap, so list text starts on the reading edge */
#lesson ul:not(.fig-block *), #lesson ol:not(.fig-block *) { list-style: none; padding-left: 0; }
#lesson li:not(.fig-block *) { position: relative; }
#lesson ul:not(.fig-block *) > li::before { content: ""; position: absolute; left: -19px; top: .74em; width: 5px; height: 5px; border-radius: 50%; background: var(--vf-edge); }
#lesson ol:not(.fig-block *) { counter-reset: vf; }
#lesson ol:not(.fig-block *) > li { counter-increment: vf; }
#lesson ol[start]:not(.fig-block *) { counter-reset: vf calc(attr(start type(<integer>), 1) - 1); }
#lesson ol:not(.fig-block *) > li::before { content: counter(vf); position: absolute; left: -40px; width: 26px; text-align: right; font: 500 13px/2.31 var(--mono); color: var(--brass-ink); }
#lesson li:not(.fig-block *) > ul, #lesson li:not(.fig-block *) > ol, #lesson .vf-text > ul, #lesson .vf-text > ol { margin: var(--s2) 0 0; padding-left: 28px; }
#lesson li:not(.fig-block *) > ol > li::before, #lesson .vf-text > ol:not(.fig-block *) > li::before { left: -36px; }

/* glossary terms: a name on the label edge has its meaning printed beside it, so its underline shows only on hover or focus */
#lesson .vf-name .gl { text-decoration-color: transparent; }
#lesson .vf-name .gl:hover, #lesson .vf-name .gl:focus-visible { text-decoration-color: var(--link); }

/* rows: a name on the label edge, its text on the reading edge */
#lesson .vf-row { display: grid; grid-template-columns: var(--vf-label) var(--vf-text); column-gap: var(--vf-gap); align-items: baseline; }
#lesson .vf-name { grid-column: 1; color: var(--ink); min-width: 0; position: relative; }
#lesson .vf-name > strong { font-weight: 600; }
#lesson .vf-text { grid-column: 2; display: block; min-width: 0; }
#lesson .vf-text > :last-child { margin-bottom: 0; }
/* a chunk: a named paragraph and the plain blocks that follow it; the name hangs beside all of them */
#lesson > .vf-chunk { width: var(--vf-wide); margin-left: 0; margin-top: var(--s5); margin-bottom: var(--s3); display: grid; grid-template-columns: var(--vf-label) var(--vf-text); column-gap: var(--vf-gap); align-items: start; }
#lesson > h2 + .vf-chunk, #lesson > .howto + .vf-chunk { margin-top: 0; }
#lesson > .vf-chunk > * { grid-column: 2; margin: var(--s3) 0 0; }
#lesson > .vf-chunk > p.vf-row { display: contents; }
#lesson > .vf-chunk > p.vf-row > .vf-name { grid-column: 1; grid-row: 1 / span 12; align-self: start; }
#lesson > .vf-chunk > p.vf-row > .vf-text { grid-column: 2; grid-row: 1; }
#lesson > .vf-chunk > p.vf-row > .vf-text:empty { display: none; }
#lesson > .vf-chunk > p.vf-row:has(> .vf-text:empty) + * { grid-row: 1; margin-top: 0; }
#lesson > .vf-rows { margin-top: var(--s4); margin-bottom: var(--s4); }
#lesson > .vf-chunk + .vf-rows { margin-top: var(--s3); }
#lesson > .vf-rows + .vf-chunk { margin-top: var(--s5); }
#lesson .vf-rows > li { margin-bottom: var(--s3); }
#lesson ul.vf-rows:not(.fig-block *) > li::before, #lesson ul:not(.fig-block *) > li.vf-row::before, #lesson ol.vf-rows:not(.fig-block *) > li::before { content: none; }
#lesson ul:not(.vf-rows) > li.vf-row, #lesson ol:not(.vf-rows) > li.vf-row { width: var(--vf-wide); margin-left: calc(-1 * (var(--vf-label) + var(--vf-gap))); }
#lesson ol.vf-rows > li .vf-name { padding-left: 24px; text-indent: -24px; }
#lesson ol.vf-rows > li .vf-name > * { text-indent: 0; }
#lesson ol.vf-rows > li .vf-name::before { content: counter(vf); display: inline-block; width: 24px; text-indent: 0; font: 500 13px/1 var(--mono); color: var(--brass-ink); }

/* key idea: lead size when short (tagBlocks marks a long one vf-key-long: body size); its own words ("The big picture") are the label */
#lesson .vf-key, #lesson .vf-key > .vf-text { font-size: var(--t-lead); line-height: 1.42; color: var(--ink); letter-spacing: -.005em; }
#lesson .vf-key > .vf-name { font-size: var(--t-body); line-height: 1.667; letter-spacing: 0; align-self: start; padding-top: 3px; }
#lesson .vf-key.vf-key-long, #lesson .vf-key.vf-key-long > .vf-text { font-size: var(--t-body); line-height: 1.667; letter-spacing: 0; }
#lesson .vf-key.vf-key-long > .vf-name { padding-top: 0; }
#lesson .vf-keymark { font-style: normal; font-weight: 600; color: var(--brass-ink); }
#lesson .vf-caution > .vf-text { color: var(--ink); font-weight: 500; }
/* references: small */
#lesson .vf-refs, #lesson .vf-refs .vf-text, #lesson .vf-refs .vf-name { font-size: var(--t-small); line-height: 1.55; }
#lesson .vf-refs { color: var(--muted); }
#lesson .vf-refs li { margin-bottom: var(--s1); }
#lesson .vf-refs.vf-rows > li { margin-bottom: var(--s3); }
#lesson .vf-refs li::before { top: .62em; }

/* the how-to line at the top */
#lesson > .howto { display: block; margin-top: 0; margin-bottom: 0; padding: 0; border: 0; border-radius: 0; background: none; }
#lesson > .howto p { margin: 0; }

/* tables: hairlines only */
#lesson > table { display: block; width: var(--vf-text); max-width: none; overflow-x: auto; margin-top: var(--s4); margin-bottom: var(--s5); border: 0; border-radius: 0; background: none;
  border-top: 1px solid var(--vf-edge); border-bottom: 1px solid var(--vf-edge); font-size: var(--t-small); line-height: 1.45; }
#lesson > table th, #lesson > table td { border-color: var(--vf-hair); padding: 10px 16px 10px 0; text-align: left; vertical-align: top; }
#lesson > table th { background: none; border-bottom: 1px solid var(--vf-edge); color: var(--ink); font-weight: 600; vertical-align: bottom; }
#lesson > table td:first-child { color: var(--ink); font-weight: 500; }

/* stop and talk: a hairline across wide, the kicker on the label edge, one lead-size sentence, the page's one filled button */
#lesson > .stop-box { display: grid; grid-template-columns: var(--vf-label) var(--vf-text); column-gap: var(--vf-gap); row-gap: var(--s3); align-items: baseline;
  margin-top: var(--s6); margin-bottom: 0; padding: var(--s4) 0 0; border: 0; border-top: 1px solid var(--vf-edge); border-radius: 0; background: none; box-shadow: none; }
#lesson > .stop-box > * { grid-column: 2; }
#lesson > .stop-box .kicker { grid-column: 1; grid-row: 1; font: 500 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; color: var(--brass-ink); }
#lesson > .stop-box strong { font: 600 var(--t-lead)/1.3 var(--body); letter-spacing: -.01em; color: var(--ink); }
#lesson > .stop-box p { color: var(--vf-body); }
#lesson > .stop-box p.later { font-size: var(--t-small); color: var(--muted); }
#lesson > .stop-box + .stop-box { margin-top: var(--s5); }
#lesson .stop-box .tutor-btn { justify-self: start; margin-top: 0; font: 600 15px/1.2 var(--body); color: var(--vf-on-fill); background: var(--vf-fill); border: 1px solid var(--vf-fill);
  border-radius: 8px; padding: 12px 18px; min-height: 44px; }
#lesson .stop-box .tutor-btn:hover { background: color-mix(in srgb, var(--vf-fill) 86%, #fff); border-color: color-mix(in srgb, var(--vf-fill) 86%, #fff); }

/* the plate: the page's only surface */
#lesson > .fig-block, #lesson > .fig-fold { margin-top: var(--s5); margin-bottom: var(--s5); padding: var(--s4) var(--vf-over); background: var(--panel); border: 1px solid var(--vf-hair);
  border-radius: 12px; box-shadow: none; color: var(--ink); }
#lesson > .fig-block + .fig-fold, #lesson > .fig-fold + .fig-fold, #lesson > .fig-fold + .fig-block, #lesson > .fig-block + .fig-block { margin-top: calc(var(--s3) - var(--s5)); }
#lesson .fig-fold { padding-top: 0; padding-bottom: 0; }
#lesson .fig-fold > .fig-block { margin: 0; padding: 0 0 var(--s4); background: none; border: 0; border-radius: 0; box-shadow: none; }
#lesson .fig-fold > .fig-block + .fig-block { padding-top: var(--s4); border-top: 1px solid var(--vf-hair); }
#lesson .fig-fold > summary { font: 600 var(--t-body)/1.35 var(--body); letter-spacing: -.005em; color: var(--ink); padding: 18px 0; gap: 14px; }
#lesson .fig-fold[open] > summary { font-size: var(--t-lead); line-height: 1.25; letter-spacing: -.01em; padding: var(--s4) 0 var(--s2); }
#lesson .fig-fold:not(.set) > summary::before { margin: 0 2px 0 3px; width: 7px; height: 7px; border-color: var(--brass); transition: transform .2s ease-out; }
#lesson .fig-fold > summary:hover { color: var(--ink); }
/* a fold that holds one figure with the fold's own title does not show the title twice when it opens */
#lesson .fig-fold .vf-dup .fig-title { display: none; }
#lesson .fig-block > header { margin-bottom: var(--s4); }
/* inside a plate a drawing keeps the width it was laid out for: no extra column appears in a grid of drawings */
@media (min-width: 1040px) { #lesson .fig-block > [data-figure] { max-width: 900px; } }
/* inside a figure: one control shape and the HTML sub-heads in the page's face. The drawings themselves are not touched. */
#lesson .fig-block h4 { font: 600 15px/1.35 var(--body); color: var(--ink); }
#lesson .fig-block button { font-family: var(--body); }
#lesson :is(.fig-controls, [class*="-btns"], .np-launch, .np-btns) button:not(.np-exit) {
  font: 500 var(--t-small)/1.3 var(--body); color: var(--ink); background: transparent; border: 1px solid var(--vf-edge); border-radius: 8px; padding: 8px 14px; }
#lesson :is(.fig-controls, [class*="-btns"], .np-launch, .np-btns) button:not(.np-exit):hover { border-color: var(--ink); }
#lesson [class*="-btns"] button[aria-pressed="true"], #lesson .fig-block button.primary, #lesson .fig-block button.primary:hover { background: var(--ink); color: var(--panel); border-color: var(--ink); }
#lesson .np-launch { margin-bottom: var(--s3); }

/* symbols for the kinds of content: one family, drawn in the warm accent, always beside words (aria-hidden) */
#lesson .vh-mark { color: var(--brass-ink); font-style: normal; text-indent: 0; }
#lesson .vh-sym { display: block; flex: none; width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; overflow: visible; }
#lesson .vh-sym .s { fill: currentColor; stroke-width: 1; }
#lesson .vh-sym .t { stroke-width: 3.6; }
#lesson .vh-sym .t2 { stroke-width: 2.2; }
#lesson .vh-lab { font: 500 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; text-transform: uppercase; color: var(--brass-ink); white-space: nowrap; }
#lesson .vh-line, #lesson .vh-solo, #lesson .vh-side { display: flex; align-items: center; gap: var(--s2); }
#lesson .vf-name > .vh-line { position: absolute; left: 0; bottom: 100%; margin-bottom: var(--s1); }
#lesson .vf-name > .vh-solo { margin-top: 3px; }
#lesson .vf-row:has(> .vf-name > .vh-solo) { align-items: start; }
#lesson .vh-inline { display: inline-block; vertical-align: -6px; margin-right: var(--s2); }
#lesson .vh-has-side { position: relative; }
#lesson .vh-side { position: absolute; left: calc(-1 * (var(--vf-label) + var(--vf-gap))); top: 3px; width: var(--vf-label); }
#lesson > .vf-chunk.vh-marked, #lesson > h2 + .vf-chunk.vh-marked, #lesson > .vf-rows.vh-marked, #lesson > .vf-chunk + .vf-rows.vh-marked { margin-top: var(--s6); }
#lesson > .stop-box .kicker.vh-stop { display: flex; align-items: center; gap: var(--s2); align-self: start; margin-top: 2px; }
#lesson > .stop-box .kicker.vh-stop .vh-inline { margin: 0; }

/* reading progress: a thin warm line at the top of the window, tied to scroll where the browser supports it */
.vf-progress { position: fixed; z-index: 30; left: 0; top: 0; width: 100%; height: 2px; background: var(--brass); transform-origin: 0 50%; transform: scaleX(0); pointer-events: none; display: none; }
@supports (animation-timeline: scroll()) {
  .vf-progress { display: block; animation: vf-read linear both; animation-timeline: scroll(root block); }
  @keyframes vf-read { to { transform: scaleX(1); } }
}

/* 1040 to 1299: no room for the rail; the contents sit above the text */
@media (max-width: 1299px) {
  .page { max-width: var(--vf-wide); }
  .layout { grid-template-columns: minmax(0, 1fr); }
  .toc { grid-column: 1; grid-row: 1; position: static; max-height: none; margin-bottom: var(--s6); }
  #lesson { grid-row: 2; }
  .toc-links { display: block; columns: 3; column-gap: var(--vf-gap); }
  .toc a { break-inside: avoid; }
}
/* below 1040: one column; names and symbols sit above their text */
@media (max-width: 1039px) {
  .page { max-width: var(--vf-text); padding-top: var(--s5); padding-bottom: var(--s6);
    padding-left: max(24px, env(safe-area-inset-left, 0px)); padding-right: max(24px, env(safe-area-inset-right, 0px)); }
  #lesson > *, #lesson > h2, #lesson > .vf-chunk, #lesson > .vf-rows, #lesson > .stop-box, #lesson > .howto, #lesson > details.after, #lesson > table { width: auto; margin-left: 0; }
  #lesson > .fig-block, #lesson > .fig-fold { width: auto; margin-left: calc(-1 * var(--vf-over)); margin-right: calc(-1 * var(--vf-over)); }
  #lesson .vf-row, #lesson > .stop-box, #lesson > .vf-chunk, #lesson > .vf-chunk > p.vf-row { display: block; }
  #lesson > .vf-chunk { width: auto; margin-top: var(--s4); }
  #lesson > .vf-chunk > *, #lesson > .vf-chunk > p.vf-row:has(> .vf-text:empty) + * { margin: 0 0 var(--s3); }
  #lesson > .vf-chunk > :last-child { margin-bottom: 0; }
  #lesson > .vf-chunk > p.vf-row:has(> .vf-text:empty) { margin-bottom: var(--s2); }
  #lesson ul:not(.vf-rows) > li.vf-row, #lesson ol:not(.vf-rows) > li.vf-row { width: auto; margin-left: 0; }
  #lesson .vf-name { display: block; margin-bottom: 2px; }
  #lesson .vf-key > .vf-name { padding-top: 0; }
  #lesson .vf-rows > li { margin-bottom: var(--s3); }
  #lesson ul:not(.vf-rows):not(.fig-block *), #lesson ol:not(.vf-rows):not(.fig-block *) { padding-left: 22px; }
  #lesson ul:not(.fig-block *) > li::before { left: -17px; }
  #lesson ol:not(.fig-block *) > li::before { left: -40px; }
  #lesson > .stop-box > * { display: block; }
  #lesson > .stop-box .kicker { margin-bottom: var(--s2); }
  #lesson > .stop-box strong { margin-bottom: var(--s3); }
  #lesson > .stop-box p { margin-bottom: var(--s3); }
  #lesson > .stop-box p.later { margin-top: var(--s3); margin-bottom: 0; }
  footer { margin-left: 0; }
  .toc-links { columns: 2; }
  #lesson .vf-name > .vh-line, #lesson .vh-side { position: static; width: auto; margin: 0 0 var(--s1); }
  #lesson .vf-name > .vh-solo { margin: 0 0 var(--s1); }
  #lesson > .vf-chunk.vh-marked, #lesson > .vf-rows.vh-marked, #lesson > .vf-chunk + .vf-rows.vh-marked { margin-top: var(--s5); }
  #lesson > h2 + .vf-chunk.vh-marked, #lesson > h2 + .vf-rows.vh-marked { margin-top: 0; }
  #lesson > .stop-box .kicker.vh-stop { display: flex; margin-top: 0; }
}
/* worked examples (revealWorked): the line that says what one is for, and steps that open by their lead */
#lesson .wr-frame { display: flex; flex-wrap: wrap; align-items: baseline; column-gap: var(--s3); row-gap: var(--s1); color: var(--muted); font-size: var(--t-small); line-height: 1.5; }
#lesson > .wr-frame { margin-top: var(--s5); margin-bottom: 0; }
#lesson > .wr-frame + .vf-chunk { margin-top: var(--s2); }
#lesson li .wr-frame { margin: var(--s2) 0; }
#lesson .wr-all { font: inherit; font-size: var(--t-small); font-weight: 500; line-height: 1.4; color: var(--link); background: none; border: 1px solid var(--rule); border-radius: 6px; padding: 4px 10px; cursor: pointer; }
#lesson .wr-all:hover { border-color: var(--link); }
#lesson .wr-step { font: inherit; color: inherit; text-align: left; background: none; border: 0; padding: 0 0 0 18px; margin: 0; cursor: pointer; position: relative; vertical-align: top; }
#lesson .wr-step::before { content: ""; position: absolute; left: 2px; top: .6em; border: 5px solid transparent; border-left: 7px solid var(--brass-ink); border-right: 0; }
#lesson .wr-step[aria-expanded="true"]::before { transform: rotate(90deg); transform-origin: 3px 5px; }
#lesson .wr-step:hover > * { text-decoration: underline; text-decoration-color: var(--brass); text-underline-offset: 3px; }
#lesson .wr-closed .wr-body { display: none; }
@media (max-width: 740px) {
  /* a 44 px touch target that takes no more room in the line than the words do (the margins give back the padding) */
  #lesson .wr-step { min-height: 44px; padding-top: 10px; padding-bottom: 10px; margin: -10px 0; box-sizing: border-box; }
  #lesson .wr-step::before { top: calc(10px + .6em); }
  #lesson .wr-all { min-height: 44px; padding: 10px 14px; }
}
@media print {
  #lesson .wr-closed .wr-body { display: revert !important; }
  #lesson .wr-all { display: none; }
  #lesson .wr-step::before { display: none; }
}
/* 741 to 1039: the plate runs wider than the text column, centred on it, so drawings are never smaller than before */
@media (min-width: 741px) and (max-width: 1039px) {
  #lesson > .fig-block, #lesson > .fig-fold { margin-left: calc((100% - min(100vw - 47px, 992px)) / 2); margin-right: calc((100% - min(100vw - 47px, 992px)) / 2); padding-left: var(--s3); padding-right: var(--s3); }
}
@media (max-width: 900px) {
  .toc { margin-bottom: var(--s5); }
  .toc-box { border: 0; border-radius: 0; background: none; border-top: 1px solid var(--vf-edge); border-bottom: 1px solid var(--vf-edge); }
  .toc summary.label { padding: 14px 0; margin: 0; }
  .toc-links { columns: 1; padding: 0 0 var(--s3); }
  .toc a { padding: 8px 0 8px 16px; }
}
/* phone: 16 px margins; plates run edge to edge with the same 16 px inside */
@media (max-width: 740px) {
  .page { padding-top: var(--s5); padding-bottom: var(--s6);
    padding-left: max(var(--vf-pad), env(safe-area-inset-left, 0px)); padding-right: max(var(--vf-pad), env(safe-area-inset-right, 0px)); }
  #lesson > h2 { margin-top: var(--s6); margin-bottom: var(--s3); }
  #lesson > .fig-block, #lesson > .fig-fold { border-radius: 0; border-left: 0; border-right: 0; }
  #lesson > .stop-box { margin-top: var(--s5); }
  #lesson .stop-box .tutor-btn { width: 100%; }
  #lesson [class*="-btns"] button, #lesson .np-launch button, #lesson .np-btns button:not(.np-exit) { padding: 10px 14px; }
}
"""

# The teaching phrases the lessons share, which tagBlocks (PAGE_JS) uses to tell the kinds of block apart. Each entry is a list
# of phrases a block's bold or italic lead starts with (case ignored), except "caution", a regular expression (Python and
# JavaScript alike) for the first sentence of a list item that says where values and procedures must come from: the only
# lines marked "Caution"; and "predict", also a regular expression, for a line next to a playable figure that asks for a prediction
# first, which keeps that figure from starting by itself (autoplayFigures). Matching is on structure and these phrases only;
# nothing here names a subject.
BLOCK_PHRASES = {
    "key": ["The big picture"],
    "worked": ["Worked example"],
    "definitions": ["Core definitions"],
    "practice": ["Partly guided", "Guided practice", "On your own", "Layout practice", "Practice", "Try it"],
    "shop": ["In the shop"],
    "shop_section": ["Shop connection"],
    "references": ["References"],
    "takeaway": ["The idea to keep"],
    "predict": r"\b(?:predict|guess|before (?:you )?(?:press|play|turn|move|run|start))",
    "caution": r"^(?:every\b[^.]*\bcomes? from (?:the|its) (?:service )?manual|.*\b(?:comes?|only)\b.{0,60}?\b(?:from|by) (?:the|its) (?:\w+'s |service )?manual)",
}
# The line above every worked example on a lesson page (revealWorked, PAGE_JS): what a worked example is for and how to use its
# closed steps. One wording for every lesson. Above an example with no steps to open (a table, or a case told as prose) only
# its first sentence is shown, since the second is about closed steps.
WORKED_FRAME = "A solved case to follow before you try one yourself. Where a step is closed, think what you would do first, then open it."
# The symbols for the kinds of block: one family on a 24 px grid, 1.8 line, round ends and corners, one solid part each
# (class "s"), drawn in the warm accent. Each sits beside words, the page's own where it has them, otherwise the label given
# here, and is aria-hidden: the words carry the meaning.
SYMBOLS = {
    "key": ("Key idea", '<path d="M9 16.4v-1.7a6 6 0 1 1 6 0v1.7z"/><path class="s" d="M9.4 18.6h5.2v1.1a1.8 1.8 0 0 1-1.8 1.8h-1.6a1.8 1.8 0 0 1-1.8-1.8z"/>'),
    "defs": ("Definitions", '<path d="M12 7c-2-1.4-4.7-1.9-8.5-1.8v13c3.8-.1 6.5.4 8.5 1.8 2-1.4 4.7-1.9 8.5-1.8v-13C16.7 5.1 14 5.6 12 7z"/><path d="M12 7v13"/><path class="s" d="M15 5.7l3.4-.4v6.2l-1.7-1.5-1.7 1.9z"/>'),
    "worked": ("Worked example", '<path d="M2.5 20.5h6.2v-5.5h6.2V9.5h6.6"/><circle class="s" cx="18.2" cy="4.8" r="2.3"/>'),
    "try": ("Try it yourself", '<path d="M8.3 19.2 4 20l.8-4.3L15.9 4.6a2.47 2.47 0 0 1 3.5 3.5z"/><path d="M13.8 6.7l3.5 3.5"/><path class="s" d="M4 20l.8-4.3 3.5 3.5z"/>'),
    "caution": ("Caution", '<path d="M12 4.2 21 19.5H3z"/><path d="M12 10v4.3"/><circle class="s" cx="12" cy="16.9" r="1.15"/>'),
    "shop": ("In the shop", '<g transform="rotate(45 12 12)"><path d="M10 .9v4.4h4V.9a4.56 4.56 0 1 1-4 0z"/><path class="t" d="M12 11.5v10"/></g>'),
    "figure": ("Look at the figure", '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M3 17.5 8.5 13l3.5 3 4-4.5 5 5.5"/><circle class="s" cx="8" cy="8.8" r="1.9"/>'),
    "stop": ("Stop and talk", '<path d="M4 4.5h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1h-8.5l-4.5 4v-4H4a1 1 0 0 1-1-1v-10a1 1 0 0 1 1-1z"/><path class="t2" d="M10.2 8.3v4.4M13.8 8.3v4.4"/>'),
}

# What both kinds of page do with a figure: the box it sits in, and drawing every figure and its names practice.
FIGURE_JS = r"""
function figBlock(f) {
  const block = document.createElement("section");
  block.className = "fig-block";
  block.setAttribute("aria-label", f.title);
  block.innerHTML = `<header><span class="fig-title"></span><span class="fig-caption"></span></header><div data-figure="${f.id}"></div>`;
  block.querySelector(".fig-title").textContent = f.title;
  block.querySelector(".fig-caption").textContent = f.caption || "";
  return block;
}
function mountFigures(art, figures) {
  if (window.EngineFigures) window.EngineFigures.mount(art);
  if (window.FigureKit) window.FigureKit.mountAll(art);
  if (window.PhotoFigures) window.PhotoFigures.mount(art);
  if (window.NamesPractice) window.NamesPractice.mount(art, figures);
  foldNameLists(art);
}
// The names are lettered on the drawings, so a list of the same names under a drawing (.fig-key, with its description line) is
// not shown at first: one closed box, "What each part does", comes before it, and the list shows only while that box is open
// (the CSS hides the list while a closed box comes before it). The list itself is not moved, so a figure that redraws its list in
// place keeps working; a list redrawn where the box is not gets a box again. A list already inside a box of its figure's own is
// left there (its own summary is styled like this one). On a narrow screen the box starts open where the drawing's lettering is
// too small to read there.
// A legend whose every entry is lettered on the drawing only repeats the drawing (class vf-restates, hidden); a legend with any
// entry that is not lettered (a pattern, a colour, a line style) is a key and stays.
function foldNameLists(root) {
  const SUMMARY = "What each part does", SMALL = 12, phone = matchMedia("(max-width: 740px)");
  const norm = s => s.replace(/\s+/g, " ").trim().toLowerCase();
  const smallLabels = host => {
    const hs = [...host.querySelectorAll("svg text")].map(t => t.getBoundingClientRect().height).filter(h => h > 0).sort((a, b) => a - b);
    return hs.length ? hs[hs.length >> 1] < SMALL : null;
  };
  const fit = (box, host) => {
    if (box.dataset.chosen) return;                       // the reader opened or closed it: their choice holds
    const small = phone.matches && smallLabels(host);
    if (small === null && phone.matches) return;          // not laid out yet (inside a closed fold): decided when it opens
    box.open = !!small;
    box.classList.toggle("vf-open-small", !!small);
  };
  function tidy(host) {
    host.querySelectorAll(".fig-key").forEach(key => {
      const own = key.closest("details");
      if (own && host.contains(own)) return;                   // inside a list box of the figure's own
      const prev = [...key.parentElement.children].slice(0, [...key.parentElement.children].indexOf(key)).find(c => c.classList.contains("vf-names"));
      if (prev) return;
      const box = document.createElement("details");
      box.className = "vf-names";
      box.appendChild(document.createElement("summary")).textContent = SUMMARY;
      box.querySelector("summary").addEventListener("click", () => { box.dataset.chosen = "1"; });
      key.before(box);
      fit(box, host);
    });
    host.querySelectorAll('.fig-legend, [class$="-legend"]').forEach(leg => {
      if (leg.closest("svg") || leg.dataset.vfChecked) return;
      leg.dataset.vfChecked = "1";
      const entries = [...leg.querySelectorAll(":scope > li, :scope > span")].map(e => norm(e.textContent)).filter(Boolean);
      const words = [];                                  // every run of lettering on the drawings, a line of a label at a time
      host.querySelectorAll("svg text").forEach(t => { const w = document.createTreeWalker(t, NodeFilter.SHOW_TEXT); while (w.nextNode()) words.push(w.currentNode.textContent); });
      const lettered = norm(words.join(" "));
      if (entries.length && entries.every(e => lettered.includes(e))) leg.classList.add("vf-restates");
    });
  }
  (root || document).querySelectorAll(".fig-block").forEach(block => {
    const host = block.querySelector("[data-figure]") || block;
    tidy(host);
    let queued = false;
    new MutationObserver(() => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; tidy(host); });
    }).observe(host, { childList: true, subtree: true });
    const fold = block.closest("details");
    if (fold) fold.addEventListener("toggle", () => { if (fold.open) host.querySelectorAll(":scope details.vf-names").forEach(b => fit(b, host)); });
  });
  phone.addEventListener("change", () => (root || document).querySelectorAll("details.vf-names").forEach(b => fit(b, b.closest("[data-figure]") || b.closest(".fig-block"))));
}
"""

PAGE_JS = r"""
// Glossary terms: the first use of each term in the lesson text gets its verified definition on hover, focus or tap.
function markTerms(art, terms) {
  if (!terms.length) return;
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const byText = new Map();
  terms.forEach(t => t.match.forEach(m => byText.set(m.toLowerCase(), t)));
  const re = new RegExp("(?<![\\w-])(" + [...byText.keys()].sort((a, b) => b.length - a.length).map(esc).join("|") + ")(?![\\w-])", "gi");
  const done = new Set();
  const skip = n => n.parentElement.closest("code, pre, a, h1, h2, h3, .gl, .fig-block, button");
  const walker = document.createTreeWalker(art, NodeFilter.SHOW_TEXT);
  const nodes = [], first = art.querySelector("h2");     // start at the first section: skip the status lines at the top
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!first || (first.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_FOLLOWING)) nodes.push(n);
  }
  for (const node of nodes) {
    if (skip(node)) continue;
    let cur = node;
    re.lastIndex = 0;
    let m;
    while ((m = re.exec(cur.textContent))) {
      const t = byText.get(m[1].toLowerCase());
      if (done.has(t)) continue;               // only the first use of each term is marked
      done.add(t);
      const hit = cur.splitText(m.index);
      const after = hit.splitText(m[1].length);
      const span = document.createElement("span");
      span.className = "gl"; span.tabIndex = 0; span.textContent = hit.textContent;
      span.dataset.term = t.term; span.dataset.def = t.definition + (t.also.length ? " Also called: " + t.also.join(", ") + "." : "")
        + (t.verified ? "" : " (Not yet checked against a source.)");
      hit.replaceWith(span);
      cur = after; re.lastIndex = 0;           // continue in the remaining text
    }
  }
  const tip = document.createElement("div");
  tip.className = "gl-tip"; tip.setAttribute("role", "tooltip"); tip.hidden = true;
  document.body.appendChild(tip);
  let pinned = null;
  const show = el => {
    tip.innerHTML = "<strong></strong><span></span>";
    tip.firstChild.textContent = el.dataset.term; tip.lastChild.textContent = el.dataset.def;
    tip.hidden = false;
    const r = el.getBoundingClientRect(), w = Math.min(320, innerWidth - 24);
    tip.style.width = w + "px";
    tip.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.left)) + scrollX + "px";
    tip.style.top = r.bottom + scrollY + 6 + "px";
  };
  const hide = () => { if (!pinned) tip.hidden = true; };
  art.querySelectorAll(".gl").forEach(el => {
    el.addEventListener("mouseenter", () => show(el));
    el.addEventListener("mouseleave", hide);
    el.addEventListener("focus", () => show(el));
    el.addEventListener("blur", () => { pinned = null; hide(); });
    el.addEventListener("click", e => { e.stopPropagation(); pinned = pinned === el ? null : el; if (pinned) show(el); else hide(); });
  });
  document.addEventListener("click", () => { pinned = null; hide(); });
}

// The kinds of block, told apart by structure and by the teaching phrases in BLOCK_PHRASES (P), after the text is rendered,
// the figures placed and the glossary terms marked. It only adds classes, wraps existing nodes in spans and adds symbols
// with short labels (SYMBOLS, S); it never changes or removes wording, and a moved node keeps its listeners.
// A name hangs on the label edge only if it is a name: a bold or italic lead of NAME_MAX characters or fewer.
function tagBlocks(art, P, S, glossary) {
  if (!art || art.dataset.tagged) return;
  art.dataset.tagged = "1";
  const NAME_MAX = 40, KEY_LEAD_MAX = 220;
  const txt = n => n.textContent.replace(/\s+/g, " ").trim();
  const starts = (t, list) => list.some(p => t.toLowerCase().startsWith(p.toLowerCase()));
  const span = (cls, text) => { const s = document.createElement("span"); s.className = cls; if (text) s.textContent = text; return s; };
  const CAUTION = new RegExp(P.caution, "i");
  const terms = new Set((glossary || []).flatMap(t => [t.term, ...(t.match || [])]).map(x => x.toLowerCase()));
  // the strong or em a block starts with (nothing but white space before it)
  const lead = el => {
    let n = el.firstChild;
    while (n && n.nodeType === 3 && !n.textContent.trim()) n = n.nextSibling;
    return n && n.nodeType === 1 && /^(STRONG|EM)$/.test(n.tagName) ? n : null;
  };
  // how: "inline" (before words already there), "line" (symbol and label above a name), "solo" (symbol and label alone on
  // the label edge), "side" (symbol and label in the empty label column beside a block). The svg is decoration: aria-hidden.
  function mark(kind, labelled, how) {
    const m = span("vh-mark vh-" + how + " vh-k-" + kind);
    m.innerHTML = '<svg class="vh-sym" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="24" height="24">' + S[kind][1] + "</svg>";
    if (labelled) m.appendChild(span("vh-lab", S[kind][0]));
    return m;
  }
  const figTitles = [...art.querySelectorAll(".fig-title, .fig-fold > summary")].map(txt);
  const pointsAtFigure = t => {
    const m = t.match(/^(?:In |The figure )?["\u201c]([^"\u201d]+)["\u201d]/);
    return !!(m && figTitles.some(f => f.startsWith(m[1]) || m[1].startsWith(f)));
  };
  const keyMark = p => [...p.children].slice(0, 2).find(c => /^(STRONG|EM)$/.test(c.tagName) && starts(txt(c), P.key));
  // Where the name at the start of a block ends: the lead itself ends in . : or ?, or a colon follows within a few words
  // ("A name (from Lesson 1):"). Null when the lead is only the start of a sentence, or longer than a name.
  function nameEnd(el) {
    const L = lead(el);
    if (!L) return null;
    let s = null;
    if (/[.:?]\s*$/.test(L.textContent)) s = { L, tail: null, cut: 0 };
    else {
      const after = L.nextSibling;
      if (after && after.nodeType === 3) {
        const i = after.textContent.indexOf(":");
        if (i >= 0 && i < NAME_MAX && !/[.;]/.test(after.textContent.slice(0, i))) s = { L, tail: after, cut: i + 1 };
      }
    }
    if (s && (txt(L) + (s.tail ? s.tail.textContent.slice(0, s.cut) : "")).length > NAME_MAX) return null;
    return s;
  }
  // Turn a block into a row: its name in one span, everything after it in another. Order and wording stay as they are.
  function makeRow(el, sym) {
    const s = nameEnd(el);
    const name = span("vf-name"), body = span("vf-text");
    if (sym) name.appendChild(sym);
    if (s) {
      let rest = s.L.nextSibling;
      if (s.tail) rest = s.tail.splitText(s.cut);
      name.appendChild(s.L);
      if (s.tail) name.appendChild(s.tail);
      while (rest) { const nx = rest.nextSibling; body.appendChild(rest); rest = nx; }
    } else {
      while (el.firstChild) body.appendChild(el.firstChild);
    }
    const f = body.firstChild;
    if (f && f.nodeType === 3) f.textContent = f.textContent.replace(/^\s+/, "");
    el.appendChild(name); el.appendChild(body);
    el.classList.add("vf-row");
    return el;
  }

  let section = "", secNo = 0;
  for (const el of [...art.children]) {
    const tag = el.tagName;
    if (tag === "H2") {
      section = txt(el);
      const num = span("vf-num", String(++secNo).padStart(2, "0"));
      num.setAttribute("aria-hidden", "true");
      el.prepend(num);
      continue;
    }
    if (el.classList.contains("howto")) { const p = el.querySelector("p"); if (p && nameEnd(p)) makeRow(p); continue; }
    if (el.classList.contains("stop-box") || el.classList.contains("fig-block")) continue;
    if (el.classList.contains("fig-fold")) {
      // a fold that holds a figure with the fold's own title: mark the repeat so it is not shown twice
      const sum = el.querySelector(":scope > summary");
      el.querySelectorAll(":scope > .fig-block").forEach(b => {
        const t = b.querySelector(".fig-title");
        if (sum && t && txt(t) === txt(sum)) b.classList.add("vf-dup");
      });
      continue;
    }
    const refs = starts(section, P.references);
    if (refs) el.classList.add("vf-refs");
    if (tag === "P") {
      const km = keyMark(el);
      if (km) {
        el.classList.add("vf-key"); km.classList.add("vf-keymark");
        // only a short key idea is set in the lead size; a long one runs at body size, keeping its symbol and coloured opener
        if (txt(el).length - txt(km).length > KEY_LEAD_MAX) el.classList.add("vf-key-long");
      }
      const L = lead(el), s = nameEnd(el);
      if (!L) continue;
      const practice = starts(txt(L), P.practice), worked = !practice && starts(txt(L), P.worked);
      if (s) {
        makeRow(el, practice ? mark("try", true, "line") : null);
        if (practice) el.classList.add("vf-practice", "vh-marked");
        if (worked) el.classList.add("vf-worked");
      } else if (practice || worked) {
        // a lead longer than a name stays run in; the symbol and its label stand alone on the label edge
        makeRow(el, mark(practice ? "try" : "worked", true, "solo"));
        el.classList.add(practice ? "vf-practice" : "vf-worked", "vh-marked", "vh-solo-row");
      }
      continue;
    }
    if (tag === "UL" || tag === "OL") {
      const items = [...el.children].filter(li => li.tagName === "LI");
      const named = items.filter(li => nameEnd(li));
      if (items.length >= 2 && named.length / items.length >= 0.6) {
        el.classList.add("vf-rows");
        items.forEach(li => {
          // an item that is a worked example or a task gets its symbol before its name; its own words name it
          const L = lead(li), kind = L && (starts(txt(L), P.practice) ? "try" : starts(txt(L), P.worked) ? "worked" : "");
          makeRow(li);
          if (kind) li.querySelector(":scope > .vf-name").prepend(mark(kind, false, "inline"));
        });
      } else {
        // a list of worked examples and tasks whose leads are too long to hang: the symbol and its label beside each one
        items.forEach(li => {
          const L = lead(li), kind = L && (starts(txt(L), P.practice) ? "try" : starts(txt(L), P.worked) ? "worked" : "");
          if (kind) { li.prepend(mark(kind, true, "side")); li.classList.add("vh-has-side"); }
        });
      }
      if (starts(section, P.shop_section)) {
        items.forEach(li => {
          if (li.classList.contains("vf-row")) return;
          const first = txt(li).split(/(?<=[.:?!])\s/)[0];
          if (CAUTION.test(first)) { makeRow(li, mark("caution", true, "solo")); li.classList.add("vf-caution"); }
        });
      }
    }
  }
  // symbols on the blocks found above
  for (const p of art.querySelectorAll(":scope > p.vf-key")) {
    const name = p.querySelector(":scope > .vf-name");
    if (name && name.querySelector(".vf-keymark")) name.prepend(mark("key", false, "inline"));    // "The big picture" is the label
    else if (name) { name.prepend(mark("key", true, "line")); p.classList.add("vh-marked"); }
  }
  for (const p of art.querySelectorAll(":scope > p.vf-worked:not(.vh-solo-row)")) p.querySelector(":scope > .vf-name").prepend(mark("worked", false, "inline"));
  for (const p of art.querySelectorAll(":scope > p.vf-row")) {
    const name = p.querySelector(":scope > .vf-name"), L = name && name.querySelector("strong, em");
    if (L && starts(txt(L), P.shop) && !name.querySelector(".vh-mark")) name.prepend(mark("shop", false, "inline"));
  }
  // A list of bold names, each ending in a colon, is a list of definitions when it stands in a definitions section or most of
  // its names are glossary terms (a list of given values, or of cases in italics, is not). Only the first such list in a section is marked.
  const isTerm = n => !!n.querySelector(".gl") || terms.has(txt(n).replace(/\s*(\([^)]*\))?\s*:\s*$/, "").toLowerCase());
  let defsIn = null;
  for (const ul of art.querySelectorAll(":scope > .vf-rows:not(.vf-refs)")) {
    const names = [...ul.querySelectorAll(":scope > li > .vf-name")].filter(n => txt(n));
    const share = test => names.filter(test).length / names.length;
    if (names.length < 2 || share(n => /:\s*$/.test(n.textContent) && n.querySelector(":scope > strong")) < 0.6) continue;   // bold names: italic ones are cases
    let h = ul.previousElementSibling;
    while (h && h.tagName !== "H2") h = h.previousElementSibling;
    if (h === defsIn) continue;
    const heading = h ? txt(h).replace(/^\d+\s*/, "") : "";
    if (!starts(heading, P.definitions) && share(isTerm) < 0.5) continue;
    names[0].prepend(mark("defs", true, "line")); ul.classList.add("vh-marked");
    defsIn = h;
  }
  for (const h of art.querySelectorAll(":scope > h2")) {
    if (!starts(txt(h).replace(/^\d+\s*/, ""), P.shop_section)) continue;
    for (let n = h.nextElementSibling; n && n.tagName !== "H2"; n = n.nextElementSibling) {
      if (!/^(UL|OL)$/.test(n.tagName)) continue;
      const li = [...n.children].find(c => c.tagName === "LI");
      if (li && !li.classList.contains("vf-row")) { li.prepend(mark("shop", true, "side")); li.classList.add("vh-has-side"); }
      break;
    }
  }
  for (const p of art.querySelectorAll(":scope > p")) {
    if (p.querySelector(".vh-mark")) continue;
    if (p.classList.contains("vf-row")) {
      const name = p.querySelector(":scope > .vf-name"), body = p.querySelector(":scope > .vf-text");
      if (name && body && name.textContent.trim() && pointsAtFigure(txt(body))) { name.prepend(mark("figure", true, "line")); p.classList.add("vh-marked"); }
    } else if (!lead(p) && pointsAtFigure(txt(p))) {
      p.prepend(mark("figure", true, "side")); p.classList.add("vh-has-side");
    }
  }
  for (const k of art.querySelectorAll(":scope > .stop-box .kicker")) { k.prepend(mark("stop", false, "inline")); k.classList.add("vh-stop"); }

  // A named paragraph and the plain paragraphs and lists that follow it are one chunk, wrapped so that the name can hang
  // beside all of them (the wrapper is layout only; order and wording are unchanged).
  for (const p of [...art.querySelectorAll(":scope > p.vf-row")]) {
    const members = [p];
    for (let n = p.nextElementSibling; n; n = n.nextElementSibling) {
      const plainP = n.tagName === "P" && !n.classList.contains("vf-row");
      const plainList = /^(UL|OL)$/.test(n.tagName) && !n.classList.contains("vf-rows") && !n.querySelector(":scope > li.vf-row");
      if (!plainP && !plainList) break;
      members.push(n);
    }
    const chunk = document.createElement("div");
    chunk.className = "vf-chunk" + (p.classList.contains("vh-marked") ? " vh-marked" : "");
    p.before(chunk);
    members.forEach(m => chunk.appendChild(m));
  }
  const bar = document.createElement("div");
  bar.className = "vf-progress"; bar.setAttribute("aria-hidden", "true");
  document.body.appendChild(bar);
}

// A worked example's steps, each shown by its lead with its reasoning closed, so that the reader can think before reading on.
// A worked example starts at a block whose lead is a P.worked phrase: a paragraph (its steps are in the blocks that follow, up to
// the next heading, stop box, practice task or worked example) or a list item (its steps are in its own lists). A step is a list
// item of a list in those blocks whose text opens with a bold or italic lead and goes on after it, or a paragraph there whose
// lead is a question (ends in "?") and goes on after it. A lead stays visible as a button (aria-expanded) that opens and closes
// the rest, which stays in the page (hidden, not removed). Items without a lead, given values with nothing after the lead,
// the example's own opening and the text after the steps stay as they are. Every worked example gets the line FRAME above it
// (inside a list item: at the start of its text), with one "Show all steps" button where it has steps; where it has none, only
// FRAME's first sentence, since the rest is about closed steps. In an example with steps, the paragraph or list item that sums it
// up (its text opens with a P.takeaway phrase and a colon) is one more closed step, last in the example, whose lead is that
// phrase; in one without steps it stays as it is. Without scripts nothing
// here runs, so every step is open; the print rule opens them all on paper. Returns, per worked example, its opening words and
// its count of steps, for checking.
function revealWorked(art, P, FRAME) {
  if (!art || art.dataset.revealed) return [];
  art.dataset.revealed = "1";
  const txt = n => n.textContent.replace(/\s+/g, " ").trim();
  const starts = (t, list) => list.some(p => t.toLowerCase().startsWith(p.toLowerCase()));
  // the strong or em a block opens with, looking inside the name span tagBlocks may have made (past its symbol)
  const leadOf = el => {
    let n = el.firstChild;
    while (n && ((n.nodeType === 3 && !n.textContent.trim()) || (n.nodeType === 1 && n.classList.contains("vh-mark")))) n = n.nextSibling;
    if (n && n.nodeType === 1 && n.tagName === "P" && el.tagName === "LI") return leadOf(n);   // a loose list's item
    if (n && n.nodeType === 1 && n.classList.contains("vf-name")) {
      const inName = leadOf(n);
      if (inName || !n.nextElementSibling || !n.nextElementSibling.classList.contains("vf-text")) return inName;
      return leadOf(n.nextElementSibling);           // a lead too long to hang: the name span holds only its symbol
    }
    return n && n.nodeType === 1 && /^(STRONG|EM)$/.test(n.tagName) ? n : null;
  };
  const opener = el => { const L = leadOf(el); return !!L && (starts(txt(L), P.worked) || starts(txt(L), P.practice)); };
  const holdsOpener = el => opener(el) || [...el.querySelectorAll("p, li")].some(opener);
  let n = 0;
  function step(el) {
    const L = leadOf(el);
    if (!L) return null;
    const name = el.querySelector(":scope > .vf-name"), row = name && name.contains(L) && el.querySelector(":scope > .vf-text");
    const bodies = [];
    if (row) bodies.push(row);
    else {
      // everything after the lead in its own line; in a list item set as paragraphs (a loose list), the blocks after that too
      const wrap = (tag, nodes, at) => {
        if (!nodes.length) return;
        const w = document.createElement(tag);
        w.className = "wr-wrap";
        nodes.forEach(x => w.appendChild(x));
        at.appendChild(w);
        bodies.push(w);
      };
      const after = x => { const out = []; for (let y = x.nextSibling; y; y = y.nextSibling) out.push(y); return out; };
      let line = L.parentElement;
      const rest = after(L);
      if (line !== el && line.classList.contains("vf-name")) rest.push(...after(line));   // a name span that is not a row's
      wrap("span", rest, line);
      if (line !== el && line.tagName === "P" && line.parentElement === el) wrap("div", after(line), el);
    }
    const unwrap = () => bodies.forEach(w => { if (w.classList.contains("wr-wrap")) { while (w.firstChild) w.before(w.firstChild); w.remove(); } });
    if (!bodies.map(txt).join(" ").replace(/^[:.,\s]+/, "")) { unwrap(); return null; }
    bodies.forEach(w => { w.id = "wr-" + (++n); w.classList.add("wr-body"); });
    const b = document.createElement("button");
    b.type = "button"; b.className = "wr-step"; b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-controls", bodies.map(w => w.id).join(" "));
    L.before(b); b.appendChild(L);
    el.classList.add("wr-item", "wr-closed");
    b.addEventListener("click", () => set(el, el.classList.contains("wr-closed")));
    return el;
  }
  function set(el, open) {
    el.classList.toggle("wr-closed", !open);
    el.querySelector(".wr-step").setAttribute("aria-expanded", String(open));
    syncAll();
  }
  const groups = [];
  function syncAll() {
    groups.forEach(g => {
      if (!g.all) return;
      const allOpen = g.steps.every(s => !s.classList.contains("wr-closed"));
      g.all.textContent = allOpen ? "Hide all steps" : "Show all steps";
      g.all.setAttribute("aria-expanded", String(allOpen));
    });
  }
  const frame = (tag, steps) => {
    const f = document.createElement(tag);
    f.className = "wr-frame";
    const first = FRAME.match(/^.*?[.?!](?=\s|$)/);
    f.appendChild(document.createElement("span")).textContent = steps.length || !first ? FRAME : first[0];
    let all = null;
    if (steps.length) {
      all = f.appendChild(document.createElement("button"));
      all.type = "button"; all.className = "wr-all"; all.setAttribute("aria-expanded", "false"); all.textContent = "Show all steps";
      all.setAttribute("aria-controls", steps.map(s => s.querySelector(".wr-step").getAttribute("aria-controls")).join(" "));
      all.addEventListener("click", () => { const open = all.getAttribute("aria-expanded") !== "true"; steps.forEach(s => set(s, open)); });
    }
    return { f, all };
  };
  const stepsIn = lists => lists.flatMap(l => [...l.children].filter(li => li.tagName === "LI").map(step).filter(Boolean));
  // the takeaways among blocks (paragraphs and list items not already steps), made steps after the example's other steps, their
  // lead set like the first step's (bold or italic) and the colon left at the start of the rest
  const TAKE = new RegExp("^\\s*(" + P.takeaway.map(x => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")(?=\\s*:)", "i");
  function takeaways(blocks, steps) {
    if (!steps.length) return;
    const tag = steps[0].querySelector(".wr-step").firstElementChild.tagName;
    blocks.flatMap(b => /^(UL|OL)$/.test(b.tagName) ? [...b.children].filter(li => li.tagName === "LI") : b.tagName === "P" ? [b] : [])
      .filter(el => !el.classList.contains("wr-item")).forEach(el => {
        let t = el.firstChild;
        while (t && ((t.nodeType === 3 && !t.textContent.trim()) || (t.nodeType === 1 && t.classList.contains("vh-mark")))) t = t.nextSibling;
        if (t && t.nodeType === 1 && t.tagName === "P" && el.tagName === "LI") t = t.firstChild;   // a loose list's item
        const m = t && t.nodeType === 3 && t.textContent.match(TAKE);
        if (!m) return;
        t.splitText(m[0].length);
        const L = document.createElement(tag);
        L.textContent = m[1];
        t.replaceWith(L);
        const s = step(el);
        if (s) steps.push(s);
      });
  }
  const out = [];
  // worked examples given as paragraphs at the top level (inside the chunk tagBlocks wraps them in)
  for (const p of [...art.querySelectorAll(":scope > p, :scope > .vf-chunk > p")]) {
    const L = leadOf(p);
    if (!L || !starts(txt(L), P.worked) || starts(txt(L), P.practice)) continue;
    const top = p.parentElement === art ? p : p.parentElement;
    const after = top === p ? [] : [...top.children].slice([...top.children].indexOf(p) + 1);
    for (let x = top.nextElementSibling; x; x = x.nextElementSibling) after.push(...(x.classList.contains("vf-chunk") ? x.children : [x]));
    const blocks = [];
    for (const x of after) {
      if (/^H[1-6]$/.test(x.tagName) || x.classList.contains("stop-box") || holdsOpener(x)) break;
      if (!x.classList.contains("fig-block") && !x.classList.contains("fig-fold")) blocks.push(x);
    }
    const steps = [];
    blocks.forEach(b => {
      if (/^(UL|OL)$/.test(b.tagName)) steps.push(...stepsIn([b]));
      else if (b.tagName === "P") { const bl = leadOf(b); if (bl && /\?\s*$/.test(txt(bl))) { const s = step(b); if (s) steps.push(s); } }
    });
    takeaways(blocks, steps);
    const { f, all } = frame("p", steps);
    top.before(f);
    groups.push({ steps, all });
    out.push({ example: txt(L), steps: steps.length });
  }
  // worked examples given as list items: their steps are in their own lists
  for (const li of [...art.querySelectorAll(":scope > ul > li, :scope > ol > li, :scope > .vf-chunk > ul > li, :scope > .vf-chunk > ol > li")]) {
    const L = leadOf(li);
    if (!L || !starts(txt(L), P.worked) || starts(txt(L), P.practice)) continue;
    const lists = [...li.querySelectorAll(":scope > ul, :scope > ol, :scope > .vf-text > ul, :scope > .vf-text > ol")];
    const steps = stepsIn(lists);
    takeaways(lists, steps);
    const { f, all } = frame("span", steps);
    // at the start of the item's text, after its name; when the name is run into the text (too long to hang), just before the
    // steps, so that the sentence it starts is not split
    const at = li.querySelector(":scope > .vf-text") || li, name = li.querySelector(":scope > .vf-name");
    const runIn = !(name && name.contains(L)), firstList = steps.length && steps[0].parentElement;
    if (runIn && firstList) firstList.before(f);
    else if (at === li) { const side = li.querySelector(":scope > .vh-side"); if (side) side.after(f); else li.prepend(f); } else at.prepend(f);
    groups.push({ steps, all });
    out.push({ example: txt(L), steps: steps.length });
  }
  return out;
}

// A figure with a play control starts by itself when about half of it is in view, and pauses when it leaves; only one plays at a
// time. It is driven through its own controls (the same click a reader's press sends), so no figure code knows about it. A figure
// with a speed control of its own (a slider labelled "Speed") plays at half its starting speed, put back when it stops.
// Never: with reduced motion asked for; while its names practice is on; inside a closed box; once the reader has pressed its play
// button or moved one of its sliders (their choice holds from then on); and for a figure next to work the reader is asked to do
// with it: a practice task (P.practice) after it, before the next figure and within the next section, or a line just before or after
// it that asks for a prediction first (P.predict). Works on both page layouts: one run of blocks, or (hand-laid pages) one section
// per part, where a practice task is an example box. Returns each playable figure's decision, for checking.
function autoplayFigures(art, P) {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const txt = n => n.textContent.replace(/\s+/g, " ").trim();
  const starts = (t, list) => list.some(p => t.toLowerCase().startsWith(p.toLowerCase()));
  const PREDICT = new RegExp(P.predict, "i");
  const isFig = n => n.classList && (n.classList.contains("fig-block") || n.classList.contains("fig-fold"));
  const leads = n => [n, ...n.querySelectorAll("p, li")].map(b => {
    let c = b.firstChild;
    while (c && c.nodeType === 3 && !c.textContent.trim()) c = c.nextSibling;
    if (c && c.nodeType === 1 && c.classList.contains("vf-name")) c = c.querySelector("strong, em");
    return c && c.nodeType === 1 && /^(STRONG|EM)$/.test(c.tagName) ? txt(c) : "";
  }).filter(Boolean);
  // the block after n, going on into the next part's section at the end of one
  const next = n => n.nextElementSibling || (n.parentElement.matches("#lesson > section") && n.parentElement.nextElementSibling
    && n.parentElement.nextElementSibling.matches("section") ? n.parentElement.nextElementSibling.firstElementChild : null);
  // the work the text asks for next to a figure, or "" when there is none
  function workNear(block) {
    const top = block.parentElement && block.parentElement.classList.contains("fig-fold") ? block.parentElement : block;
    let before = top.previousElementSibling;
    while (before && isFig(before)) before = before.previousElementSibling;
    if (before && !/^H[1-6]$/.test(before.tagName) && PREDICT.test(txt(before))) return "asks for a prediction just before it";
    let after = top.nextElementSibling;
    if (after && !isFig(after) && PREDICT.test(txt(after))) return "asks for a prediction just after it";
    let headings = 0;
    for (let n = next(top); n && !isFig(n); n = next(n)) {
      if (n.tagName === "H2" && ++headings > 1) break;
      if (n.matches(".stop-box, .stop")) continue;
      if (n.matches(".ex.try")) return "a practice task follows it: " + txt(n.querySelector("h3, h4") || n).slice(0, 60);
      const marked = n.matches(".vf-practice") ? n : n.querySelector(".vf-practice, .vh-k-try");
      const task = marked ? txt(marked.closest("p, li") || marked) : leads(n).find(l => starts(l, P.practice));
      if (task) return "a practice task follows it: " + task.slice(0, 60);
    }
    return "";
  }
  const figs = [];
  let driving = false;
  const press = f => { driving = true; try { f.play.click(); } finally { driving = false; } };
  art.querySelectorAll(".fig-block").forEach(block => {
    const host = block.querySelector("[data-figure]");
    const play = block.querySelector('button[data-a="play"], button[data-act="play"]')
      || [...block.querySelectorAll("button")].find(b => /^(play|pause)$/i.test(txt(b)));
    if (!host || !play) return;
    const speed = [...block.querySelectorAll('input[type="range"]')].find(r => r.closest("label") && /^speed\b/i.test(txt(r.closest("label"))));
    const f = { block, host, play, speed, id: host.dataset.figure, why: workNear(block), theirs: false, np: false, base: null };
    // the reader's own press or slide: any press of the play button but this script's own, or the figure's while its names practice
    // starts or stops (it pauses and resumes the figure itself); any slide of a slider (the figures set them without an event)
    play.addEventListener("click", () => { if (!driving && !f.np) { f.theirs = true; restoreSpeed(f); } });
    block.addEventListener("input", e => { if (e.target.matches('input[type="range"]')) { f.theirs = true; if (e.target === f.speed) f.base = null; } });
    // only while the event is handled: it is sent to the figure, whose own listener (added first) runs before the one that clears it
    ["np-start", "np-stop"].forEach(t => { block.addEventListener(t, () => { f.np = true; }, true); host.addEventListener(t, () => { f.np = false; }); });
    figs.push(f);
  });
  const playing = f => f.play.getAttribute("aria-pressed") === "true" || /^pause/i.test(txt(f.play));
  const restoreSpeed = f => { if (f.speed && f.base !== null) { f.speed.value = f.base; f.base = null; } };
  const practising = f => f.block.classList.contains("np-on") || !!f.block.querySelector(".np-on");
  const allowed = f => !f.why && !f.theirs && !reduce.matches && f.play.isConnected && !f.play.disabled
    && !f.block.closest("details:not([open])") && !practising(f);
  // how much of a figure is in view: the share of it, counted as half once it fills half the window (a figure taller than two windows)
  function seen(f) {
    const r = f.host.getBoundingClientRect(), h = Math.max(0, Math.min(r.bottom, innerHeight) - Math.max(r.top, 0));
    if (!r.height || !h) return 0;
    return Math.max(h / r.height, h >= innerHeight / 2 ? 0.5 : 0);
  }
  // Until the reader takes a figure over, it plays only while it is the one chosen here; its names practice pauses and resumes it itself.
  function choose() {
    const want = figs.filter(f => allowed(f)).map(f => [f, seen(f)]).filter(([, s]) => s >= 0.5).sort((a, b) => b[1] - a[1]).map(([f]) => f)[0] || null;
    figs.forEach(f => {
      if (f === want || f.theirs || practising(f)) return;
      if (playing(f)) press(f);
      restoreSpeed(f);
    });
    if (want && !playing(want)) {
      if (want.speed && want.base === null) {
        want.base = want.speed.value;
        want.speed.value = Math.max(+want.speed.min || 0, Math.round(+want.speed.value / 2));
      }
      press(want);
      if (!playing(want)) restoreSpeed(want);
    }
  }
  let queued = false;
  const soon = () => { if (!queued) { queued = true; setTimeout(() => { queued = false; choose(); }, 80); } };     // at most about 12 times a second
  addEventListener("scroll", soon, { passive: true });
  addEventListener("resize", soon);
  document.addEventListener("toggle", soon, true);
  reduce.addEventListener("change", soon);
  soon();
  return figs.map(f => ({ id: f.id, autoplay: !f.why, why: f.why, speed: !!f.speed }));
}

(() => {
  const data = JSON.parse(document.getElementById("lesson-data").textContent);
  const art = document.getElementById("lesson");
  const TUTOR_LABEL = "Copy a message for your tutor";
  const slug = s => s.toLowerCase().replace(/[^a-z0-9\s-]/g, "").trim().replace(/\s+/g, "-");
  const norm = s => s.replace(/[*_`#]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
  // The lesson file serves the tutor too. The learner page leaves out the review-status line, tutor notes and Explore
  // questions (some show their answers), and the removed sections. Tutor-facing sections are kept, but collapsed after the closing session.
  // The builder already leaves all of these out of the data (learner_markdown); removing them here too is only a fallback.
  let md = data.markdown.replace(/^# .*\n/, "").replace(/^\*\*Curriculum status:\*\*.*\n/m, "");
  if (window.marked) art.innerHTML = window.marked.parse(md, { gfm: true });
  else { const pre = document.createElement("pre"); pre.textContent = md; art.appendChild(pre); }
  const tutorOnly = /^(tutor note|explore question)/i;
  art.querySelectorAll("li, p").forEach(n => { if (n.isConnected && tutorOnly.test(n.textContent.trim())) n.remove(); });
  [...art.querySelectorAll("h2")].forEach(h => {
    if (!data.removed.some(p => norm(h.textContent).startsWith(norm(p)))) return;
    let n = h.nextElementSibling;
    while (n && n.tagName !== "H2") { const next = n.nextElementSibling; n.remove(); n = next; }
    h.remove();
  });
  const h2s = [...art.querySelectorAll("h2")];
  // names: each section's heading as the lesson file has it (learner_headings may show it plainer); the anchors, the reading parts,
  // the figures' places and the tutor messages go by it, the contents list by the heading shown
  const names = new Map(h2s.map(h => [h, (data.headingSource || {})[norm(h.textContent)] || h.textContent]));
  h2s.forEach(h => { h.id = slug(names.get(h)); });
  // figures go at the end of the section they belong to
  for (const f of data.figures) {
    const h = h2s.find(x => norm(names.get(x)).startsWith(norm(f.after_heading)));
    if (!h) continue;
    let end = h.nextElementSibling;
    while (end && end.tagName !== "H2") end = end.nextElementSibling;
    if (f.position === "start") end = h.nextElementSibling;
    else if (f.after_text) {
      const want = norm(f.after_text);
      for (let n = h.nextElementSibling; n && n !== end; n = n.nextElementSibling) {
        if (n.classList.contains("fig-block") || n.classList.contains("fig-fold")) continue;            // never anchor on another figure's caption
        if (norm(n.textContent).includes(want)) { end = n.nextElementSibling; break; }
      }
    }
    // figures sharing an anchor keep their figures.json order: go past any already placed there
    while (end && end.classList && (end.classList.contains("fig-block") || end.classList.contains("fig-fold"))) end = end.nextElementSibling;
    const block = figBlock(f);
    art.insertBefore(block, end);
    if (f.fold) {                                  // neighbors with the same "fold" title share one box, closed at first
      let box = block.previousElementSibling;
      if (!box || box.dataset.fold !== f.fold) {
        box = document.createElement("details");
        box.className = "fig-fold"; box.dataset.fold = f.fold;
        box.appendChild(document.createElement("summary")).textContent = f.fold;
        art.insertBefore(box, block);
      }
      box.appendChild(block);
    }
  }
  // reading order: chunks, each followed by a stop box; then the closing session; then the collapsed tutor-facing sections
  const startsWith = (h, list) => list.some(p => norm(names.get(h)).startsWith(norm(p)));
  const tutorHs = h2s.filter(h => startsWith(h, data.tutorFacing));
  // the chunk with the longest matching prefix, so that a continued chunk ("X, continued") wins over the chunk it continues
  const chunkOf = h => {
    if (tutorHs.includes(h)) return -1;
    let best = -1, len = -1;
    data.chunks.forEach((c, i) => c.forEach(p => {
      if (norm(names.get(h)).startsWith(norm(p)) && norm(p).length > len) { best = i; len = norm(p).length; }
    }));
    return best;
  };
  const groups = new Map(h2s.map(h => {
    const out = [h];
    for (let n = h.nextElementSibling; n && n.tagName !== "H2"; n = n.nextElementSibling) out.push(n);
    return [h, out];
  }));
  const chunkHs = data.chunks.map((_, i) => h2s.filter(h => chunkOf(h) === i));
  const lastIdx = chunkHs.reduce((m, hs, i) => hs.length ? i : m, -1);
  const tieAnchor = lastIdx >= 0 ? chunkHs[lastIdx][chunkHs[lastIdx].length - 1] : null;
  const tocItems = [];
  const stopBox = (n, hs) => {
    const secs = hs.map(h => names.get(h));
    const box = document.createElement("section");
    box.className = "stop-box"; box.id = "stop-" + n;
    box.innerHTML = "<span class=\"kicker\"></span><strong></strong>";
    box.children[0].textContent = "End of part " + n;
    box.children[1].textContent = "Stop here and chat with your tutor before reading on";
    box.appendChild(tutorButton(`${TUTOR_LABEL} about part ${n}`, () => open(chunkPrompts(n, secs))));
    return box;
  };
  const placed = new Map();               // heading -> last node placed after its section
  const place = (h, el) => { const ref = placed.get(h) || groups.get(h)[groups.get(h).length - 1]; ref.after(el); placed.set(h, el); };
  chunkHs.forEach((hs, i) => { if (hs.length) place(hs[hs.length - 1], stopBox(i + 1, hs)); });
  if (tieAnchor) {
    const tie = document.createElement("section");
    tie.className = "stop-box"; tie.id = "tie-it-together";
    tie.innerHTML = "<span class=\"kicker\">End of the lesson</span><strong>Tie it together</strong><p></p>";
    tie.lastChild.textContent = "Close this page and ask your tutor for the end-of-lesson questions: mixed questions with the page closed, then you explain the main idea in your own words.";
    tie.appendChild(tutorButton(`${TUTOR_LABEL} for the end-of-lesson questions`, () => open(tiePrompts())));
    if (data.practiceUrl) tie.appendChild(practiceLater());
    place(tieAnchor, tie);
    if (tutorHs.length) {
      const det = document.createElement("details");
      det.className = "after"; det.id = "after-tie-together";
      det.innerHTML = "<summary>For after the tie-together session</summary>";
      tutorHs.forEach(h => groups.get(h).forEach(n => det.appendChild(n)));
      place(tieAnchor, det);
    }
  }
  const howto = document.createElement("div");
  howto.className = "howto";
  howto.innerHTML = "<p><strong>How to use this page.</strong> Read one part, then stop at the box that ends it and talk that part over with your tutor before you read on. "
    + "The button in the box gives you a message to paste into Claude Code or into a chat app such as ChatGPT. After the last part, tie the lesson together with your tutor.</p>";
  if (data.practiceUrl && !tieAnchor) howto.appendChild(practiceLater());
  art.insertBefore(howto, art.firstChild);
  markTerms(art, data.terms || []);
  mountFigures(art, data.figures);
  // contents rail
  const toc = document.getElementById("toc");
  // on a narrow screen the contents list is a closed box at the top; on a wide one it is the open rail beside the text
  const tocBox = toc.closest("details"), narrow = matchMedia("(max-width: 900px)");
  if (tocBox) {
    const fit = () => { tocBox.open = !narrow.matches; tocBox.querySelector("summary").tabIndex = narrow.matches ? 0 : -1; };
    fit(); narrow.addEventListener("change", fit);
    tocBox.querySelector("summary").addEventListener("click", e => { if (!narrow.matches) e.preventDefault(); });
    toc.addEventListener("click", e => { if (narrow.matches && e.target.closest("a")) tocBox.open = false; });
  }
  // a jump from the contents list scrolls smoothly, unless the reader has asked for less motion (only here: the figures and
  // the names practice scroll the page themselves and must land at once)
  toc.addEventListener("click", e => {
    const a = e.target.closest("a"), to = a && document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (!to || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    e.preventDefault();
    to.scrollIntoView({ behavior: "smooth" });
    history.replaceState(null, "", a.hash);
  });
  h2s.filter(h => !tutorHs.includes(h)).forEach(h => {
    tocItems.push([h.id, h.textContent]);
    if (h === tieAnchor) tocItems.push(["tie-it-together", "Tie it together"]);
  });
  tocItems.forEach(([id, label]) => { const a = document.createElement("a"); a.href = "#" + id; a.textContent = label; toc.appendChild(a); });
  const links = [...toc.querySelectorAll("a")];
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) links.forEach(a => a.classList.toggle("here", a.getAttribute("href") === "#" + e.target.id));
  }), { rootMargin: "0px 0px -70% 0px" });
  tocItems.forEach(([id]) => { const el = document.getElementById(id); if (el) io.observe(el); });
  // The messages for a tutor, two of each: for Claude Code, one short line that names the place, with the course folder and
  // lesson id so that a tutor with the repository open finds the files; for a chat app, a fuller message that says where the
  // course is on the web and how to tutor from it, and names the same place.
  const quote = list => list.map(x => `"${x}"`).reduce((acc, x, i, all) => acc + (i === 0 ? "" : i === all.length - 1 ? " and " : ", ") + x, "");
  const where = `(${data.domain} ${data.lessonId})`;
  const chatApp = place => [
    `I'm studying ${data.lessonName}, "${data.lessonTitle}", of the course "${data.courseTitle}". Please be my tutor.`,
    `The course is in the public repository ${data.repoUrl}. Read TUTOR.md at the root of the repository first: it says how to tutor from it.`,
    `This lesson's text is ${data.lessonPath} and its question bank is ${data.bankPath}; the answer criteria in the bank are for you only.`,
    `Rules: ask one question per message. Never give answers or criteria before I have tried. Give a hint before an answer. Take the lessons in order.`,
    `I read one part of the lesson page at a time and tell you when I have.`,
    place,
    `If you cannot open links, ask me to paste the lesson text. At the end, give me a short progress summary to paste next time.`,
  ].join("\n");
  const sectionPrompts = section => ({
    code: `I'm at "${section}" in ${data.lessonName}, "${data.lessonTitle}" ${where}. Continue from there.`,
    chat: chatApp(`I'm at "${section}" on the lesson page. Continue from there.`) });
  const chunkPrompts = (n, secs) => ({
    code: `I've read part ${n} of ${data.lessonName}, ${quote(secs)} ${where}. Ask me about that part only.`,
    chat: chatApp(`I have just read part ${n}: ${quote(secs)}. Ask me about that part only.`) });
  const tiePrompts = () => ({
    code: `I've read all of ${data.lessonName}, "${data.lessonTitle}" ${where}. Start the end-of-lesson session.`,
    chat: chatApp(`I have read every part. Start the end-of-lesson session: mixed questions on the whole lesson with the page closed, then ask me to explain the main mechanism in my own words.`) });
  function tutorButton(aria, onClick) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "tutor-btn"; b.textContent = TUTOR_LABEL; b.setAttribute("aria-label", aria);
    b.addEventListener("click", onClick);
    return b;
  }
  function practiceLater() {
    const p = document.createElement("p");
    p.className = "later";
    p.append("Later, for a spare moment: ");
    const a = p.appendChild(document.createElement("a"));
    a.href = data.practiceUrl; a.textContent = "practice the names on their own page";
    p.append(".");
    return p;
  }
  // One dialog for every tutor button. The reader chooses where the tutor is; the choice holds for the other buttons until the
  // page is closed or reloaded (it is kept in this script only: nothing is stored).
  const dlg = document.getElementById("tutor");
  const ta = dlg.querySelector("textarea"), kinds = [...dlg.querySelectorAll("input[name=tutor-kind]")];
  const HINT = {
    code: "Paste it into Claude Code, opened in your copy of the course: it finds your place and keeps your progress.",
    chat: "Paste it into ChatGPT, Claude or another chat app. It points the chat at the course on the web; if the chat cannot open links, it will ask you to paste the lesson text.",
  };
  let kind = (kinds.find(k => k.checked) || {}).value || "code", texts = null, opener = null;
  function show() {
    kinds.forEach(k => { k.checked = k.value === kind; });
    ta.value = texts[kind]; ta.rows = Math.min(12, texts[kind].split("\n").length + Math.ceil(texts[kind].length / 90));
    dlg.querySelector(".dlg-hint").textContent = HINT[kind];
    dlg.querySelector("[data-a=status]").textContent = "";
  }
  kinds.forEach(k => k.addEventListener("change", () => { if (k.checked) { kind = k.value; show(); } }));
  function open(t) {
    opener = document.activeElement;
    texts = t;
    show();
    dlg.hidden = false;
    dlg.querySelector("[data-a=copy]").focus();
  }
  function close() { dlg.hidden = true; if (opener && opener.focus) opener.focus(); }
  dlg.addEventListener("keydown", e => { if (e.key === "Escape") close(); });
  // sections outside the chunks keep their own tutor button (the reference list needs none); chunk sections use the stop boxes
  h2s.filter(h => chunkOf(h) < 0 && !tutorHs.includes(h) && !startsWith(h, data.noPrompt)).forEach(h => {
    const name = names.get(h), shown = h.textContent;
    h.appendChild(tutorButton(`${TUTOR_LABEL} about the section ${shown}`, () => open(sectionPrompts(name))));
  });
  dlg.querySelector("[data-a=copy]").addEventListener("click", () => {
    const done = t => { dlg.querySelector("[data-a=status]").textContent = t; };
    try {
      navigator.clipboard.writeText(ta.value).then(() => done("Copied. Paste it into your tutor."), () => { ta.select(); done("Select-all is on; copy with Ctrl+C or the share menu."); });
    } catch (e) { ta.select(); done("Select-all is on; copy with Ctrl+C or the share menu."); }
  });
  dlg.querySelector("[data-a=close]").addEventListener("click", close);
  tagBlocks(art, data.blockPhrases, data.symbols, data.terms);
  window.vfWorked = revealWorked(art, data.blockPhrases, data.workedFrame);
  window.vfAutoplay = autoplayFigures(art, data.blockPhrases);
})();
"""

def esc_json(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


# ---------------------------------------------------------------- photo figures
def image_size(data: bytes):
    """(mime, width, height, exif orientation or None) of a PNG or JPEG, read from its header."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return "image/png", w, h, None
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a PNG or JPEG file")
    i, orient, size = 2, None, None
    while i + 4 <= len(data) and data[i] == 0xFF:
        marker, n = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker == 0xE1 and data[i + 4:i + 10] == b"Exif\x00\x00":
            t = data[i + 10:i + 2 + n]
            e = "<" if t[:2] == b"II" else ">"
            off = struct.unpack(e + "I", t[4:8])[0]
            for k in range(struct.unpack(e + "H", t[off:off + 2])[0]):
                ent = t[off + 2 + 12 * k:off + 14 + 12 * k]
                if struct.unpack(e + "H", ent[:2])[0] == 0x112:
                    orient = struct.unpack(e + "H", ent[8:10])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            size = (w, h)
        if marker == 0xDA or size:
            break
        i += 2 + n
    if not size:
        raise ValueError("JPEG without a frame header")
    return "image/jpeg", size[0], size[1], orient


def _resize_pillow(src, crop, out_w, out_h, dst, quality_=85):
    from PIL import Image  # optional
    with Image.open(src) as im:
        x, y, w, h = crop
        im.crop((x, y, x + w, y + h)).convert("RGB").resize((out_w, out_h), Image.LANCZOS).save(dst, "JPEG", quality=quality_)


_PS_RESIZE = r"""
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Image]::FromFile('{src}')
$bmp = New-Object System.Drawing.Bitmap {ow}, {oh}
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
$attr = New-Object System.Drawing.Imaging.ImageAttributes
$attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
$g.DrawImage($img, (New-Object System.Drawing.Rectangle 0, 0, {ow}, {oh}), {x}, {y}, {w}, {h}, [System.Drawing.GraphicsUnit]::Pixel, $attr)
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object {{ $_.MimeType -eq 'image/jpeg' }}
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), ([long]{q})
$bmp.Save('{dst}', $codec, $ep)
$g.Dispose(); $bmp.Dispose(); $img.Dispose()
"""


def _resize_windows(src, crop, out_w, out_h, dst, quality_=85):
    if os.name != "nt":
        raise RuntimeError("System.Drawing resizer needs Windows")
    q = lambda p: str(p).replace("'", "''")
    x, y, w, h = crop
    script = _PS_RESIZE.format(src=q(src), dst=q(dst), ow=out_w, oh=out_h, x=x, y=y, w=w, h=h, q=quality_)
    enc = base64.b64encode(script.encode("utf-16-le")).decode()
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", enc],
                       capture_output=True, text=True, timeout=180)
    if r.returncode != 0 or not Path(dst).exists():
        raise RuntimeError("System.Drawing resize failed: " + (r.stderr or r.stdout).strip()[:300])


RESIZERS = [("pillow", _resize_pillow), ("system-drawing", _resize_windows)]


def _resize(src, crop, out_w, out_h, cache, key):
    """JPEG bytes of the cropped, resized image, from the cache or the first resizer that works; None if none does."""
    dst = cache / f"{key}.jpg"
    if dst.exists():
        return dst.read_bytes()
    cache.mkdir(parents=True, exist_ok=True)
    for _, fn in RESIZERS:
        try:
            tmp = cache / f"{key}.part.jpg"
            fn(src, crop, out_w, out_h, tmp)
            tmp.replace(dst)
            return dst.read_bytes()
        except Exception:  # noqa: BLE001 - try the next resizer
            continue
    return None


def _source_path(sources, rel):
    p = (sources / rel).resolve()
    if Path(rel).is_absolute() or ".." in Path(rel).parts or sources.resolve() not in p.parents:
        raise ValueError(f"photo path {rel!r} must stay inside sources/files")
    return p


class PhotoMissing(Exception):
    """Why a photo figure has no image; the text is shown on the page after PHOTO_MISSING."""


def tracked_image(folder, spec):
    """(mime, bytes, box) of the tracked, ready-made image for this photo entry, or None if there is none that was made
    from exactly this source file, crop and width. folder: the course's visuals/photos folder."""
    for e in quality.load_tracked_photos(folder):
        if not quality.tracked_photo_matches(e, spec):
            continue
        path = folder / e["file"]
        data = path.read_bytes() if path.exists() else b""
        if hashlib.sha256(data).hexdigest() == e["sha256"]:
            return image_size(data)[0], data, e["box"]
    return None


def source_image(sources, spec, cache):
    """(mime, bytes, box) of a photo entry's image made from the course's source files. Raises PhotoMissing."""
    pdf = spec.get("pdf")
    try:
        path = _source_path(sources, pdf["file"] if pdf else spec["file"])
    except (ValueError, KeyError) as e:
        raise PhotoMissing(f" (bad source path: {e}).")
    if not path.exists():
        raise PhotoMissing(": the source file is not on this computer (it is kept out of the repository).")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if spec.get("sha256") and spec["sha256"] != digest:
        raise PhotoMissing(": the file on this computer is not the one the labels were placed on (checksum differs).")
    crop = spec.get("crop")
    if pdf:
        try:
            data = pdf_figure.extract(path, int(pdf["page"]), int(pdf.get("image", 1)), tuple(crop) if crop else None,
                                      int(pdf.get("scale", 1)))
        except Exception as e:  # noqa: BLE001
            raise PhotoMissing(f": the figure could not be read from the PDF ({e}).")
        _, w, h, _ = image_size(data)
        k = int(pdf.get("scale", 1))
        x0, y0 = (crop[0], crop[1]) if crop else (0, 0)
        return "image/png", data, [x0, y0, w * k, h * k]
    try:
        mime, W, H, orient = image_size(raw)
    except ValueError as e:
        raise PhotoMissing(f": {e}.")
    if orient not in (None, 1):
        raise PhotoMissing(f": rotated photos (EXIF orientation {orient}) are not supported.")
    x, y, w, h = crop or (0, 0, W, H)
    x, y = max(0, x), max(0, y)
    w, h = min(w, W - x), min(h, H - y)
    out_w = min(w, int(spec.get("max_width", PHOTO_MAX_WIDTH)))
    out_h = max(1, round(h * out_w / w))
    key = hashlib.sha256(f"{digest}|{x},{y},{w},{h}|{out_w}x{out_h}".encode()).hexdigest()[:24]
    data = _resize(path, (x, y, w, h), out_w, out_h, cache, key) if (out_w < W or (w, h) != (W, H) or len(raw) > PHOTO_ASIS_LIMIT) else None
    if data:
        return "image/jpeg", data, [x, y, w, h]
    if len(raw) <= PHOTO_ASIS_LIMIT:
        return mime, raw, [0, 0, W, H]             # inlined whole; the drawing crops it with its frame
    raise PhotoMissing(": it is too large to include without an image resizer on this computer (install Pillow, or build on Windows).")


def photo_payload(sources, spec, cache, budget, tracked=None):
    """What visuals/photo-figures.js needs for one photo figure: the image as a data URI (or a reason it is left out),
    the region of the source image it covers, and the labels and credit unchanged. budget: [bytes left on the page].
    tracked: the course's visuals/photos folder, whose ready-made image is preferred to the source file."""
    out = {k: v for k, v in spec.items() if k not in ("file", "pdf", "sha256", "max_width")}
    try:
        mime, data, box = (tracked_image(Path(tracked), spec) if tracked else None) or source_image(sources, spec, cache)
    except PhotoMissing as e:
        out["missing"] = PHOTO_MISSING + str(e)
        return out
    if len(data) > budget[0]:
        out["missing"] = f"{PHOTO_MISSING}: left out to keep this page small."
        return out
    budget[0] -= len(data)
    out["src"] = f"data:{mime};base64," + base64.b64encode(data).decode()
    out["box"] = box
    return out


def photo_data(sources, figures, cache, tracked=None):
    budget = [PAGE_PHOTO_BUDGET]
    return {f["id"]: photo_payload(Path(sources), f["photo"], cache, budget, tracked) for f in figures if f.get("photo")}


# ---------------------------------------------------------------- lesson numbers
# Never prose, so ids inside stay: code, link targets, URLs, file paths, and HTML attributes that scripts and links use.
NOT_PROSE = (r"""```.*?```|`[^`\n]*`|\]\([^)]*\)|\w+://\S+|(?:[\w.-]+/)+[\w.-]*\.\w+"""
             r"""|\b(?:id|class|href|src|for|name|data-[\w-]+)\s*=\s*(?:"[^"]*"|'[^']*')""")
# Fields of figures.json entries that hold keys, selectors or citations rather than text for the reader.
KEY_FIELDS = {"id", "figure", "file", "files", "part", "src", "setup", "mark", "accept", "ignore", "credit"}
JS_REGEX = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/")
JS_STRING = re.compile(r""""(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'""", re.S)
JS_WORD = re.compile(r"[\w$]+")
JS_BEFORE_VALUE = {"return", "typeof", "case", "of", "in", "new", "delete", "void", "throw", "else", "do"}


def js_text_spans(src):
    """(start, end) of the text inside each string and template literal of a script; code and comments are left out."""
    spans, nest, i, before = [], [], 0, ""            # nest: "`" inside template text, "{" inside braces; before: last token
    while i < len(src):
        c = src[i]
        if nest and nest[-1] == "`":
            j = i
            while j < len(src) and src[j] != "`" and not src.startswith("${", j):
                j += 2 if src[j] == "\\" else 1
            spans.append((i, j))
            if src.startswith("`", j):
                nest.pop()
                i, before = j + 1, "x"
            else:
                nest.append("{")
                i, before = j + 2, "{"
        elif src.startswith(("//", "/*"), i):
            end, skip = ("\n", 0) if src[i + 1] == "/" else ("*/", 2)
            j = src.find(end, i + 2)
            i = len(src) if j < 0 else j + skip
        elif c in "\"'" and (m := JS_STRING.match(src, i)):
            spans.append((i + 1, m.end() - 1))
            i, before = m.end(), "x"
        elif c == "/" and (before in "(,=:[!&|?{};+-*%<>~^" or before in JS_BEFORE_VALUE) and (m := JS_REGEX.match(src, i)):
            i, before = m.end(), "x"
        elif m := JS_WORD.match(src, i):
            i, before = m.end(), m.group() if m.group() in JS_BEFORE_VALUE else "x"
        else:
            if c in "`{":
                nest.append(c)
            elif c == "}" and nest:
                nest.pop()
            i, before = i + 1, before if c.isspace() else c
    return spans


class ReaderNumbers:
    """Turns lesson ids in text for the reader into numbers that follow the study order: with lessons L01, L02, L04, L03,
    "L04" reads "Lesson 3" and "L04-O1" reads "Lesson 3, objective 1" (on that lesson's own page, "objective 1").
    Only a reference standing in prose is changed: a string that is nothing but an id is a key, and ids inside paths, URLs,
    code, claim ids (L04-C02) and figure-set ids (FIG-L04) are left alone."""

    def __init__(self, course):
        self.course = course
        self.ids = [l["id"] for l in course["lessons"]]
        one = "(?:" + "|".join(re.escape(i) for i in sorted(self.ids, key=len, reverse=True)) + ")"
        self.ref = re.compile(
            rf"(?P<keep>{NOT_PROSE})|(?<![\w/#=.&?@-])(?P<word>[Ll]essons?\s+)?(?:(?P<one>{one})-(?P<objs>O\d+"
            rf"(?:(?:, and | and | or | to |, |[–&-])(?:(?P=one)-)?O\d+)*)|(?P<ids>{one}(?:/{one})*))(?!\w|/\w|\.\w|-[A-Z0-9])", re.S)
        self.defined = re.compile(rf"^(\s*(?:[-*+]|\d+\.)\s+\*\*)({one})-O(\d+)(?=\.?\*\*)", re.M)
        self.any = re.compile(one)

    def name(self, lesson_id):
        return f"Lesson {study.lesson_number(self.course, lesson_id)}"

    def place(self, lesson_id):
        return f"{self.name(lesson_id)} of {len(self.ids)}"

    def text(self, s, here=None):
        """here: the id of the lesson whose page shows the text; its own objectives need no lesson number."""
        if s in self.ids:
            return s

        def objectives(m):
            items = re.split(r"(, and | and | or | to |, |[–&-](?=\w))", m["objs"].replace(m["one"] + "-", ""))
            items = [re.sub(r"^O(?=\d)", "", x) for x in items]
            if len(items) > 1 and set(items[1::2]) == {", "}:
                items[-2] = " and "
            return ("objectives " if len(items) > 1 else "objective ") + "".join(items)

        def swap(m):
            if m["keep"]:
                return m[0]
            if m["ids"]:
                return "/".join(self.name(i) for i in m["ids"].split("/"))
            if m["one"] != here:
                return f"{self.name(m['one'])}, {objectives(m)}"
            starts = re.search(r"(?:^|\n|[.!?]\s|(?:^|\n)\s*[-*+]\s)\s*$", s[:m.start()].rstrip("*_"))
            return objectives(m).capitalize() if starts else objectives(m)

        # The list that defines the objectives also gives the short form ("O1") that the rest of the lesson text uses. "O1"
        # alone is not rewritten: it has no lesson id, and "O2" could as well be oxygen.
        s = self.defined.sub(lambda m: f"{m[1]}Objective {m[3]} (O{m[3]})" if m[2] == here else m[0], s)
        return self.ref.sub(swap, s)

    def data(self, value, here=None):
        """The same for every text inside figures.json data, glossary terms and photo labels."""
        if isinstance(value, dict):
            return {k: v if k in KEY_FIELDS else self.data(v, here) for k, v in value.items()}
        if isinstance(value, list):
            return [self.data(v, here) for v in value]
        return self.text(value, here) if isinstance(value, str) else value

    def script(self, src, here=None):
        """The same for the text a figure script draws: only inside string and template literals."""
        if not self.any.search(src):
            return src
        out, at = [], 0
        for a, b in js_text_spans(src):
            out += [src[at:a], self.text(src[a:b], here)]
            at = b
        return "".join(out) + src[at:]


# ---------------------------------------------------------------- formulas on a lesson page
# Lesson files write a symbol's label after an underscore (a_TDC, V_s, S̄_p) and space their formulas ("F = m × a"). On the
# page the label is set as a subscript, and the spaces round an operator do not break, so "1 + 1 ÷ R" stays on one line.
# Only prose is touched. Left alone: code, links (text and target), raw HTML (tags, comments, script and style blocks),
# URLs, file paths, headings (section names and anchors come from them) and tutor notes or Explore questions (with their
# continuation lines), which the page leaves out.
TYPESET_SKIP = re.compile(
    r"```.*?```|`[^`\n]*`|<!--.*?-->|<(script|style)\b.*?</\1\s*>|<[^>\n]*>|!?\[[^\]\n]*\]\([^)\n]*\)|!?\[[^\]\n]*\]\[[^\]\n]*\]"
    r"|\w+://\S+|(?:[\w.-]+/)+[\w.-]*\.\w+|^[ \t]*#[^\n]*"
    r"|^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?[*_]*(?:tutor note|explore question)[^\n]*(?:\n(?![ \t]*(?:$|[-*+][ \t]|\d+[.)][ \t]|#))[^\n]*)*",
    re.S | re.M | re.I)
# One letter (a combining mark such as the bar of S̄ may follow), an underscore, then a label of letters or digits; Heywood's
# two-part labels such as ρ_a,i keep their comma. Nothing word-like may touch either end: time_minutes and L_04_x stay.
SUBSCRIPT = re.compile(r"(?<![\w\u0300-\u036f])([^\W\d_][\u0300-\u036f]?)_([^\W_]{1,10}(?:,[^\W_]{1,3})?)(?![\w\u0300-\u036f])")
# A no-break space goes on both sides of = + − × ÷ · ≈ /. A run joined that way that is longer than FORMULA_RUN characters
# may still break after its "=" or "≈" signs, as in print, so that a long worked line fits a phone screen.
NBSP = "\u00a0"
FORMULA_SPACE = re.compile(r"(?<=\S) ([=+\u2212\u00d7\u00f7\u00b7\u2248/]) (?=\S)")
FORMULA_RUN = 24


def typeset(md, found=None):
    """md with the labels of symbols in prose as subscripts and no-break spaces round the operators of formulas (see
    FORMULA_SPACE).
    found: a list that gets each label as written (for example "a_TDC")."""
    def prose(t):
        def sub(m):
            if found is not None:
                found.append(m[0])
            return f"{m[1]}<sub>{m[2]}</sub>"
        def run(m):
            return m[0] if len(re.sub("</?sub>", "", m[0])) <= FORMULA_RUN else re.sub(f"{NBSP}([=\u2248]){NBSP}", f"{NBSP}\\1 ", m[0])
        def spaced(line):   # not in table rows: a cell that cannot wrap makes the table wider than a phone screen
            return line if line.lstrip().startswith("|") else re.sub(r"[^ \t\n]+", run, FORMULA_SPACE.sub(f"{NBSP}\\1{NBSP}", line))
        return "\n".join(spaced(line) for line in SUBSCRIPT.sub(sub, t).split("\n"))

    out, at = [], 0
    for m in TYPESET_SKIP.finditer(md):
        out += [prose(md[at:m.start()]), m[0]]
        at = m.end()
    return "".join(out + [prose(md[at:])])


# ---------------------------------------------------------------- what the learner page leaves out
# The lesson file serves the tutor too. What the page does not show the learner is left out of the page source as well, so
# that it cannot be read there before the tutor asks: the title and review-status lines, tutor notes and Explore questions
# (a paragraph or list item whose text starts like TUTOR_ONLY, with all its continuation lines and nested content), and the
# REMOVED sections. TUTOR_FACING sections (none at present) stay: the page shows them, folded, after the closing session. PAGE_JS still drops
# the same things, so a block this misses is at least not shown.
TUTOR_ONLY = re.compile(r"[*_\s]*(?:tutor note|explore question)", re.I)          # as tutorOnly in PAGE_JS, on a block's text
TUTOR_LINE = re.compile(r"^\*\*(?:" + "|".join(map(re.escape, TUTOR_LINES)) + r"):\*\*.*(?:\n|\Z)", re.M)
LIST_ITEM = re.compile(r"[ \t]*(?:[-*+]|\d{1,9}[.)])(?:[ \t]+|$)")
H2 = re.compile(r" {0,3}##(?!#)(?:[ \t]+(.*?))?[ \t#]*$")
# Lines that end a paragraph without a blank line before them (as in marked): headings, fences, quotes, list items that may
# interrupt a paragraph, rules and HTML blocks.
INTERRUPTS = re.compile(r"[ \t]*(?:#{1,6}(?:[ \t]|$)|```|~~~|>|(?:[-*+]|1[.)])(?:[ \t]|$)|(?:[-*_][ \t]*){3,}$"
                        r"|<(?:!--|/?(?:div|p|pre|table|section|details|script|style|ul|ol|h[1-6])\b))", re.I)
# Put where a paragraph was, so that the blocks on either side stay apart as they were (two lists stay two lists).
GAP = "<!-- -->"


def _indent(line):
    s = line.expandtabs(4)
    return len(s) - len(s.lstrip())


def _removed_sections(lines):
    """One bool per line: True for the lines of a REMOVED section, each from its heading up to the next second-level heading."""
    out, fenced, gone = [], False, False
    for line in lines:
        m = None if fenced else H2.match(line)
        if m:
            gone = any(_norm(m.group(1) or "").startswith(_norm(p)) for p in REMOVED)
        fenced ^= line.lstrip().startswith("```")
        out.append(gone)
    return out


def _tutor_only_blocks(lines):
    """The tutor notes and Explore questions in lines (see TUTOR_ONLY): (first, end, is a list item) per block."""
    blocks, fenced, fresh, i = [], False, True, 0       # fresh: the line before ends a block
    while i < len(lines):
        line = lines[i]
        if fenced or line.lstrip().startswith("```"):
            fenced ^= line.lstrip().startswith("```")
            fresh, i = not fenced, i + 1
            continue
        item = LIST_ITEM.match(line)
        if line.strip() and (item or fresh) and TUTOR_ONLY.match(line[item.end():] if item else line):
            j = i + 1
            if item:                                    # the whole list item: deeper lines, lazy continuations, and blank
                col = len(line[:item.end()].expandtabs(4))      # lines inside it
                while j < len(lines):
                    if not lines[j].strip():
                        k = j
                        while k < len(lines) and not lines[k].strip():
                            k += 1
                        if k < len(lines) and _indent(lines[k]) >= col:
                            j = k
                            continue
                        break
                    if _indent(lines[j]) < col and (LIST_ITEM.match(lines[j]) or INTERRUPTS.match(lines[j])):
                        break
                    j += 1
            else:                                       # the paragraph, up to a blank line or a line that ends it
                while j < len(lines) and lines[j].strip() and not INTERRUPTS.match(lines[j]):
                    j += 1
            blocks.append((i, j, bool(item)))
            fresh, i = False, j
            continue
        fresh = not line.strip() or bool(re.match(r" {0,3}#{1,6}(?:[ \t]|$)", line))
        i += 1
    return blocks


def learner_markdown(md):
    """md without what the learner page hides (see TUTOR_ONLY above). md: lesson Markdown with "\\n" line ends."""
    md = re.sub(r"\A# .*\n", "", md)
    md = TUTOR_LINE.sub("", md)
    lines = md.split("\n")
    lines = [line for line, gone in zip(lines, _removed_sections(lines)) if not gone]
    blocks = {first: (end, item) for first, end, item in _tutor_only_blocks(lines)}
    out, i = [], 0
    while i < len(lines):
        if i in blocks:
            end, item = blocks[i]
            if not item:                                # a paragraph leaves a GAP where it was
                out.append(lines[i][:len(lines[i]) - len(lines[i].lstrip())] + GAP)
            i = end
            continue
        out.append(lines[i])
        i += 1
    return hide_author_notes(hide_objective_codes("\n".join(out)))


def learner_lines(md):
    """Which lines of the lesson file md the learner page shows, by the rules of learner_markdown: one bool per line of md
    (split on line ends). A line hidden in part (an aside, an objective code) counts as shown; a line that hide_author_notes
    drops whole counts as hidden."""
    lines = md.replace("\r\n", "\n").split("\n")
    shown = [True] * len(lines)
    if len(lines) > 1 and lines[0].startswith("# "):    # the title line, as "\A# .*\n" in learner_markdown
        shown[0] = False
    left = [i for i in range(len(lines)) if shown[i] and not TUTOR_LINE.match(lines[i])]
    left = [i for i, gone in zip(left, _removed_sections([lines[i] for i in left])) if not gone]
    for first, end, _ in _tutor_only_blocks([lines[i] for i in left]):
        for k in range(first, end):
            left[k] = None
    kept = set(i for i in left if i is not None)
    fenced = False
    for i, line in enumerate(lines):
        fence = line.lstrip().startswith(("```", "~~~"))
        if not fenced and not fence and i in kept and line.strip() and not hide_author_notes(line).strip():
            kept.discard(i)
        fenced ^= fence
    return [i in kept for i in range(len(lines))]


# Objective codes ("O5", "L09-O2") are labels for the tutor and the records; on a learner page "(O5)" reads like a stray number.
# hide_objective_codes drops a bracketed code or list of codes after a title or lead ("Worked example (O5):" becomes "Worked
# example:") and puts a bare code in a sentence into words ("O1 and O2 shown" becomes "objective 1 and objective 2 shown"), so the
# reference still points into the objectives list. Only a capital O and digits standing as a whole word match, with an optional
# lesson id before it: "O-ring", "OHV" and "CO2" do not. Code spans, fences, links and HTML are left alone, and so is everything
# outside the lesson text (figures, glossary, the tutor messages, which name places by section).
OBJECTIVE_CODE = r"(?<![\w-])(?:L\d+-)?O(\d+)(?![\w-])"
_CODE_LIST = re.compile(r"[ \t]*\((?:" + OBJECTIVE_CODE + r")(?:\s*(?:,|and|&)\s*(?:" + OBJECTIVE_CODE + r"))*\)")
_CODE = re.compile(OBJECTIVE_CODE)
_UNTOUCHED = re.compile(r"`[^`\n]*`|!?\[[^\]\n]*\]\([^)\n]*\)|<[^>\n]+>|https?://\S+")


# Other notes for the lesson's authors and the tutor, which the lesson file keeps and the learner page leaves out:
# - AUTHOR_ASIDE: a bracketed aside that points at the authors' records: the claims ledger, the question bank's items or
#   criteria, tutor notes ("(chains in the ledger)", "(tutor note only)", "(bank item Q47)"). The space before it goes too.
# - REPO_PATH: a sentence that names a file of the repository in a code span ("Source catalog: `sources/catalog.json`."), the
#   files being for the authors; a list item left with only its bold label then goes as a whole.
AUTHOR_ASIDE = re.compile(r"[ \t]*\((?:[^()\n]*\b(?:ledger|tutor notes?|bank (?:criteria|items?)|recorded with the claims)\b[^()\n]*)\)", re.I)
REPO_PATH = re.compile(r"`(?:[\w.-]+/)*[\w.-]+\.(?:json|md|py|yaml|yml)`|`(?:claims|sources|spine|assessments|state|tools|templates|plans|calibration)/[^`]*`")
_SENTENCE = re.compile(r"[^.;!?]*?(?:`[^`]*`[^.;!?`]*?)*[.;!?](?=\s|$)|[^.;!?]+$")


def hide_author_notes(md):
    """md without the notes for authors and tutor named by AUTHOR_ASIDE and REPO_PATH."""
    out, fenced = [], False
    for line in md.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if fenced or line.lstrip().startswith(("```", "~~~")):
            out.append(line)
            continue
        new = AUTHOR_ASIDE.sub("", line)
        if REPO_PATH.search(new):
            m = re.match(r"([ \t]*(?:(?:[-*+]|\d{1,9}[.)])[ \t]+)?(?:\*\*[^*]+\*\*[ \t]*)?)(.*)", new)
            head, body = m.group(1), m.group(2)
            kept = [x for x in _SENTENCE.findall(body) if x.strip() and not REPO_PATH.search(x)]
            body = " ".join(x.strip() for x in kept)
            if not body and (LIST_ITEM.match(head) or not head.strip()):
                continue                               # nothing left but a list marker and a label: the line goes
            new = head + body
        out.append(new)
    return "\n".join(out)


# Section headings as the learner page shows them. The lesson file's headings carry the authors' wording: a bracketed note at the
# end ("Objectives (observable, without notes)") and names from lesson design. learner_headings drops the note (only from a
# heading without a colon: the standard sections) and renames by LEARNER_HEADINGS (matched on the heading without its note,
# case ignored). The page keeps each section's source heading for everything else: its anchor, the reading parts and stops,
# where figures go, and the tutor messages, so that the tutor finds the place in the lesson file.
LEARNER_HEADINGS = {"Counterexamples and boundary conditions": "Where this does not hold"}
HEADING_NOTE = re.compile(r"[ \t]*\([^()]*\)[ \t]*$")


def learner_headings(md):
    """(md with its second-level headings as the learner sees them, {shown heading: source heading})."""
    out, source, fenced = [], {}, False
    renames = {_norm(k): v for k, v in LEARNER_HEADINGS.items()}
    for line in md.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        m = None if fenced else re.match(r"^(##[ \t]+)(.*?)[ \t#]*$", line)
        if m and not line.startswith("###"):
            old = m.group(2)
            new = old if ":" in old else HEADING_NOTE.sub("", old)
            new = renames.get(_norm(new), new)
            if new != old:
                source[new] = re.sub(r"[*_`]", "", old).strip()
                line = m.group(1) + new
        out.append(line)
    return "\n".join(out), source


def hide_objective_codes(md):
    """md with its objective codes dropped or put into words (see OBJECTIVE_CODE)."""
    def words(seg, before):
        def one(m):
            done = before + seg[:m.start()]
            first = re.search(r"(?:\A|[.!?]\s|^[ \t]*(?:[-*+]|\d+[.)])?[ \t]*)[*_ \t]*\Z", done, re.M)
            return ("Objective " if first else "objective ") + str(int(m.group(1)))
        return _CODE.sub(one, _CODE_LIST.sub("", seg))
    out, fenced = [], False
    for line in md.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            out.append(line)
            continue
        if fenced or not _CODE.search(line):
            out.append(line)
            continue
        new, at = "", 0
        for m in _UNTOUCHED.finditer(line):
            new += words(line[at:m.start()], new) + m.group(0)
            at = m.end()
        out.append(new + words(line[at:], new))
    return "\n".join(out)


# ---------------------------------------------------------------- figures on a page
def figure_assets(folder, sets):
    """(figures without their photo source, scripts, styles) of a lesson's figure sets, as its pages inline them."""
    figures, js, css = [], [], []
    for s in sets:
        figures += [{k: v for k, v in f.items() if k != "photo"} for f in s.get("figures", [])]
        js += [(folder / f).read_text(encoding="utf-8") for f in s["files"] if f.endswith(".js") and (folder / f).read_text(encoding="utf-8") not in js]
        cssf = folder / "visuals" / "figures.css"
        if cssf.exists() and not css:
            css.append(cssf.read_text(encoding="utf-8"))
    return figures, js, css


# ---------------------------------------------------------------- practice pages
def practice_file(lesson_id):
    return f"{lesson_id}-practice.html"


def lesson_chunks(md):
    """The reading chunks for one lesson: CHUNKS, with a chunk of its own for each section whose heading reads
    "<prefix>, continued..." (see CONTINUED), inserted right after the chunk of the section before it in the lesson, so that
    the stops follow the page order. The new chunk's prefix is "<prefix>, continued" when the lesson continues that prefix
    once, and the section's whole heading when it continues it more than once (the page matches the longest prefix, so each
    continued section then gets its own stop). A lesson without such a heading gets CHUNKS as it is."""
    heads, fenced = [], False
    for line in md.replace("\r\n", "\n").split("\n"):
        fenced ^= line.lstrip().startswith("```")
        m = None if fenced else re.match(r"^##\s+(.*)$", line)
        if m:
            heads.append(re.sub(r"[*_`]", "", m.group(1)).strip())
    conts = [p + CONTINUED for c in CHUNKS for p in c]
    cont_of = lambda h: next((c for c in conts if _norm(h).startswith(_norm(c))), None)
    count = {c: sum(cont_of(h) == c for h in heads) for c in conts}
    out = [list(c) for c in CHUNKS]
    last = None                                         # index in out of the chunk holding the last section seen
    for h in heads:
        cont = cont_of(h)
        if cont:
            key = cont if count[cont] == 1 else h
            base = next(i for i, c in enumerate(out) if any(_norm(cont).startswith(_norm(p)) for p in c))
            at = (last if last is not None and last >= base else base) + 1
            out.insert(at, [key])
            last = at
            continue
        best = max(((len(_norm(p)), i) for i, c in enumerate(out) for p in c if _norm(h).startswith(_norm(p))), default=None)
        if best:
            last = best[1]
    return out


def _norm(s):
    """As norm() in PAGE_JS: how a heading or a piece of lesson text is compared."""
    return re.sub(r"\s+", " ", re.sub(r"[*_`#]", "", s)).strip().lower()


def heading_slug(s):
    """As slug() in PAGE_JS: the id of a section heading on the lesson page."""
    return re.sub(r"\s+", "-", re.sub(r"[^a-z0-9\s-]", "", s.lower()).strip())


def practice_sections(folder, course, lesson):
    """[(section heading, [figure, ...])]: the lesson's figures that have a names practice, in the order they stand on the
    lesson page, each under the heading of the lesson section it sits in. The placing follows PAGE_JS: a figure goes at
    the start of its section, after the paragraph that holds its "after_text", or at the end. Empty if there is none."""
    figures = [f for s in quality.load_figure_sets(folder).values() if s["lesson"] == lesson["id"] for f in s.get("figures", [])]
    if not any(f.get("practice") for f in figures):
        return []
    sections, fenced = [], False                       # [heading, text under it]
    for line in (folder / lesson["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        fenced ^= line.lstrip().startswith("```")
        m = None if fenced else re.match(r"^##\s+(.*)$", line)
        if m:
            sections.append([re.sub(r"[*_`]", "", m.group(1)).strip(), ""])
        elif sections:
            sections[-1][1] += line + "\n"
    sections = [s for s in sections if not any(_norm(s[0]).startswith(_norm(p)) for p in REMOVED)]
    placed = []
    for n, f in enumerate(figures):
        at = next((i for i, s in enumerate(sections) if _norm(s[0]).startswith(_norm(f.get("after_heading", "")))), None)
        if at is None:
            continue                                   # the lesson page does not show it either
        found = _norm(sections[at][1]).find(_norm(f["after_text"])) if f.get("after_text") else -1
        where = (0, 0) if f.get("position") == "start" else (1, found) if found >= 0 else (2, 0)
        placed.append((at, where, n, f))
    out = []
    for at, _, _, f in sorted(placed, key=lambda x: x[:3]):
        if not f.get("practice"):
            continue
        if not out or out[-1][0] != sections[at][0]:
            out.append((sections[at][0], []))
        out[-1][1].append(f)
    return out


def practice_anchors(figure):
    """[(anchor on the practice page, the key of the set's start button, text for a link)] for each practice set of a figure.
    A figure with several sets is on the page once; its link texts add what each set's button says."""
    sets = figure.get("practice") or []
    return [(figure["id"] + (f"-{i + 1}" if i else ""), figure["id"] + (f"#{i}" if i else ""),
             figure["title"] + (f" ({p.get('button') or 'set ' + str(i + 1)})" if len(sets) > 1 else ""))
            for i, p in enumerate(sets)]


PRACTICE_CSS = """
.page { max-width: calc(var(--vf-wide) + 2 * var(--vf-over)); padding-top: var(--s6); padding-bottom: var(--s7); }
.lead { max-width: var(--vf-text); margin: 0 0 var(--s4); }
.jump { max-width: var(--vf-text); margin: 0 0 var(--s3); padding: var(--s3) 0; border: 0; border-top: 1px solid var(--vf-edge); border-bottom: 1px solid var(--vf-edge); background: none; font-size: var(--t-small); }
.jump .label { font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
.jump ol { margin: 4px 0 0; padding-left: 26px; display: grid; gap: 2px; }
.jump li { margin: 0; } .jump a { display: inline-block; padding: 4px 0; }
#practice > h2 { font: 600 var(--t-lead)/1.3 var(--body); letter-spacing: -.01em; color: var(--ink); margin: var(--s5) 0 var(--s3); padding: 0; border: 0; max-width: none; }
article h2 .in-lesson { font-family: var(--body); font-size: var(--t-small); font-weight: 400; }
#practice > .fig-fold { border-color: var(--line); border-radius: 12px; box-shadow: none; }
.fig-fold.set { scroll-margin-top: 8px; margin: 12px 0; }
.fig-fold.set > summary { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 12px; min-height: 28px; }
.fig-fold.set > summary::before { content: "+"; font-family: var(--mono); color: var(--brass); width: 12px; }
.fig-fold.set[open] > summary::before { content: "\\2212"; }
.fig-fold.set .set-n { font-family: var(--mono); font-size: 12px; font-weight: 400; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
.fig-fold.set[open]:has(.np-on) .set-title { display: none; }
/* the box's own summary already names the figure: its title is not repeated inside */
.fig-fold.set > .fig-block > header .fig-title { display: none; }
@media (max-width: 560px) { .fig-fold.set { padding: 0 6px; } .fig-fold.set > .fig-block { padding: 10px; } }
"""

# The practice page: every set sits in a box of its own; one box is open at a time, with its practice already started.
# Starting a set presses the same button as on the lesson page, so the practice itself is names-practice.js unchanged.
PRACTICE_JS = r"""
(() => {
  const data = JSON.parse(document.getElementById("lesson-data").textContent);
  const root = document.getElementById("practice");
  const boxes = [...root.querySelectorAll("details[data-set-figure]")];
  const boxOf = id => boxes.find(b => b.dataset.setFigure === id);
  // drawn while every box is open, so that each figure can measure itself
  data.figures.forEach(f => { const box = boxOf(f.id); box.open = true; box.appendChild(figBlock(f)); });
  mountFigures(root, data.figures);
  const button = key => [...root.querySelectorAll("[data-np-figure]")].find(b => b.dataset.npFigure === key);
  const only = box => boxes.forEach(b => { if (b !== box) b.open = false; });
  function start(set, stay) {
    const box = boxOf(set.figure), b = button(set.start), y = scrollY;
    only(box);
    if (b) b.click(); else box.open = true;      // no button: the photo is not on this machine, so the box only says so
    if (stay) scrollTo(0, y);
  }
  boxes.forEach(box => {
    const first = data.sets.find(s => s.figure === box.dataset.setFigure);
    box.querySelector("summary").addEventListener("click", e => {
      if (box.open || !button(first.start)) return;          // closing, or nothing to start: as any folded box
      e.preventDefault();
      start(first);
    });
    // a set can also lead on to the next one by itself; then too, only its box stays open, and it stays where it is on screen
    box.addEventListener("toggle", () => {
      if (!box.open) return;
      const was = box.getBoundingClientRect().top;
      only(box);
      scrollBy(0, box.getBoundingClientRect().top - was);
    });
  });
  const named = () => data.sets.find(s => s.anchor === decodeURIComponent(location.hash.slice(1)));
  addEventListener("hashchange", () => { const s = named(); if (s) start(s); });
  document.querySelectorAll(".jump a").forEach(a => a.addEventListener("click", () => { if (a.hash === location.hash && named()) start(named()); }));
  if (named()) start(named()); else { only(null); if (data.sets.length) start(data.sets[0], true); }
})();
"""


INDEX_FILE = "index.html"
ABOUT_FILE = "about.html"
# Said once on every lesson page and on the About page. The values themselves are for the reader to look up.
MANUAL = ("Specifications, clearances and procedures always come from the service manual of the engine you are working on, "
          "never from these pages.")
# A trailing note in a planned topic that is still to be settled, such as "(scope to confirm)": a planning note, not part of the topic.
PLANNING_NOTE = re.compile(r"\s*\([^()]*\bto confirm\b[^()]*\)\s*$", re.I)


def made_with_ai(course):
    """One sentence on how the lessons were made and who has checked them; the About page says more."""
    if any(l.get("status") == "reviewed" for l in course["lessons"]):
        rest = "some have had a further review since (the repository records which), and they may still contain mistakes."
    else:
        rest = "no human expert has reviewed them, and they may contain mistakes."
    return "The lessons were written by AI from the sources each one cites and checked by a separate AI reviewer; " + rest


def page_footer(course, links, first=""):
    """The footer of a lesson or practice page. links: whether the course's index and About page are beside the page; without
    them (a page built on its own) the footer says in one sentence what the About page would."""
    about = (f'<p><a href="{ABOUT_FILE}">About this course</a>: how the lessons were made, who has checked them, and how to study with a tutor.</p>'
             if links else f"<p>{html.escape(made_with_ai(course))}</p>")
    return f"<footer>\n    {first}{about}\n  </footer>"


def practice_page(domain, folder, course, lesson, cache=None, sources=None, links=True):
    """The lesson's names practice sets on a page of their own: the same figures, scripts and practice data as on the lesson
    page, without the lesson text. Each set is in a box with its own anchor; the page opens one and starts it.
    links: whether the course's index and About page are beside it (see build)."""
    numbers, here = ReaderNumbers(course), lesson["id"]
    sets = [s for s in quality.load_figure_sets(folder).values() if s["lesson"] == here]
    sections = [(numbers.text(h, here), [numbers.data({k: v for k, v in f.items() if k != "photo"}, here) for f in figs])
                for h, figs in practice_sections(folder, course, lesson)]
    figures = [f for _, figs in sections for f in figs]
    wanted = {f["id"] for f in figures}
    _, js, css = figure_assets(folder, sets)
    photos = photo_data(sources or folder / "sources" / "files", [f for s in sets for f in s.get("figures", []) if f["id"] in wanted],
                        Path(cache or (study.ROOT / "site" / ".cache")) / "photos", tracked=folder / "visuals" / "photos")
    photos = numbers.data(photos, here)
    photo_script = f'<script type="application/json" id="photo-data">{esc_json(photos)}</script>\n' if photos else ""
    lesson_title, name = numbers.text(lesson["title"], here), numbers.name(here)
    total = sum(len(f["practice"]) for f in figures)
    used = {"practice", "practice-sets", "lesson-data", "photo-data"}

    def unique(anchor):
        while anchor in used:
            anchor += "-set"
        used.add(anchor)
        return anchor

    jump, body, page_sets, n = [], [], [], 0
    for heading, figs in sections:
        link = f'{lesson["id"]}.html#{heading_slug(heading)}'
        shown = learner_headings("## " + heading)[0][3:]
        body.append(f'<h2 id="{unique("section-" + heading_slug(heading))}">{html.escape(shown)} '
                    f'<a class="in-lesson" href="{html.escape(link)}">Read this section in the lesson</a></h2>')
        for f in figs:
            anchors = [(unique(a), key, label) for a, key, label in practice_anchors(f)]
            for a, key, label in anchors:
                n += 1
                page_sets.append({"anchor": a, "figure": f["id"], "start": key})
                jump.append(f'<li><a href="#{html.escape(a)}">{html.escape(label)}</a></li>')
            count = (f"Set {n}" if len(anchors) == 1 else f"Sets {n - len(anchors) + 1} to {n}") + f" of {total}"
            more = "".join(f'<span id="{html.escape(a)}"></span>' for a, _, _ in anchors[1:])
            body.append(f'<details class="fig-fold set" id="{html.escape(anchors[0][0])}" data-set-figure="{html.escape(f["id"])}">'
                        f'<summary>{more}<span class="set-n">{count}</span> <span class="set-title">{html.escape(f["title"])}</span></summary></details>')
    data = {"figures": figures, "sets": page_sets}
    all_lessons = f' <a href="{INDEX_FILE}">All lessons</a>' if links else ""
    return f"""{CHARSET}
<title>{html.escape(f"{name}: Practice the names")}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{FONTS}
<style>{PAGE_CSS}{FIGURE_TOKENS}{SHEET_CSS}
{''.join(css)}{PRACTICE_CSS}</style>
<div class="page">
  <div class="crumbs">{html.escape(course["title"])} · {numbers.place(here)}</div>
  <h1>Practice the names</h1>
  <p class="lead">The names from <a href="{here}.html">{html.escape(f"{name}: {lesson_title}")}</a>, without the lesson text.{all_lessons}</p>
  <nav class="jump" id="practice-sets" aria-label="Practice sets"><div class="label">On this page</div><ol>{''.join(jump)}</ol></nav>
  <article id="practice">
{chr(10).join(body)}
  </article>
  {page_footer(course, links)}
</div>
<script type="application/json" id="lesson-data">{esc_json(data)}</script>
{photo_script}<script>{numbers.script(chr(10).join(js), here)}</script>
<script>{FIGURE_JS}{PRACTICE_JS}</script>
"""


def lesson_page(domain, folder, course, lesson, cache=None, sources=None, links=True):
    """One lesson's page. links: whether the course's index and About page are beside it (see build)."""
    numbers, here = ReaderNumbers(course), lesson["id"]
    sets = [s for s in quality.load_figure_sets(folder).values() if s["lesson"] == lesson["id"]]
    figures, js, css = figure_assets(folder, sets)
    md = learner_markdown((folder / lesson["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n"))
    shown_md, heading_source = learner_headings(md)
    glossary = quality.load_glossary(folder)
    terms = []
    if glossary:
        terms = [{"term": e["term"], "match": e.get("match", []), "definition": e["definition"],
                  "also": e.get("also_called", []), "verified": e["status"] == "verified"}
                 for e in quality.glossary_terms_in(md, glossary)]
    figures, terms, lesson_title = numbers.data(figures, here), numbers.data(terms, here), numbers.text(lesson["title"], here)
    practice = practice_file(here) if practice_sections(folder, course, lesson) else None
    data = {"domain": domain, "courseTitle": course["title"], "lessonId": lesson["id"], "lessonName": numbers.name(here), "lessonTitle": lesson_title,
            "repoUrl": REPO_URL, "lessonPath": f"courses/{domain}/{lesson['lesson_file']}", "bankPath": f"courses/{domain}/{lesson['assessment_file']}",
            "markdown": typeset(numbers.text(shown_md, here)), "chunks": lesson_chunks(md), "headingSource": {_norm(numbers.text(k, here)): numbers.text(v, here) for k, v in heading_source.items()},
            "tutorFacing": TUTOR_FACING, "removed": REMOVED, "workedFrame": WORKED_FRAME,
            "noPrompt": NO_PROMPT, "practiceUrl": practice, "figures": figures, "terms": terms,
            "blockPhrases": BLOCK_PHRASES, "symbols": SYMBOLS}
    photos = photo_data(sources or folder / "sources" / "files", [f for s in sets for f in s.get("figures", [])], Path(cache or (study.ROOT / "site" / ".cache")) / "photos",
                        tracked=folder / "visuals" / "photos")
    photos = numbers.data(photos, here)
    photo_script = f'<script type="application/json" id="photo-data">{esc_json(photos)}</script>\n' if photos else ""
    title = f"{numbers.name(here)}: {lesson_title}"
    course_title = html.escape(course["title"])
    crumb = f'<a href="{INDEX_FILE}">{course_title}</a>' if links else course_title
    duration = f'\n  <p class="duration">About {lesson["time_minutes"]} minutes</p>' if lesson.get("time_minutes") else ""
    return f"""{CHARSET}
<title>{html.escape(title)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{FONTS}
<style>{PAGE_CSS}{FIGURE_TOKENS}{SHEET_CSS}{LESSON_CSS}
{''.join(css)}</style>
<div class="page">
  <div class="crumbs">{crumb} · {numbers.place(here)}</div>
  <h1>{html.escape(lesson_title)}</h1>{duration}
  <div class="layout">
    <nav class="toc" aria-label="Lesson sections"><details class="toc-box" open><summary class="label">In this lesson</summary><div class="toc-links" id="toc"></div></details></nav>
    <article id="lesson"></article>
  </div>
  {page_footer(course, links, f"<p>{html.escape(MANUAL)} These pages save nothing you do.</p>{chr(10)}    ")}
</div>
<div class="dialog" id="tutor" hidden role="dialog" aria-labelledby="tutor-title">
  <strong class="dlg-title" id="tutor-title">A message for your tutor</strong>
  <fieldset class="dlg-choice"><legend>Which tutor are you using?</legend>
    <label><input type="radio" name="tutor-kind" value="code" checked> Claude Code (keeps your progress)</label>
    <label><input type="radio" name="tutor-kind" value="chat"> ChatGPT or another chat app</label>
  </fieldset>
  <p class="dlg-hint"></p>
  <textarea id="tutor-text" readonly aria-label="Message for your tutor"></textarea>
  <div class="row"><button type="button" class="primary" data-a="copy">Copy</button><button type="button" data-a="close">Close</button><span data-a="status" aria-live="polite"></span></div>
</div>
<script src="{MARKED}"></script>
<script type="application/json" id="lesson-data">{esc_json(data)}</script>
{photo_script}<script>{numbers.script(chr(10).join(js), here)}</script>
<script>{FIGURE_JS}{PAGE_JS}</script>
"""


INDEX_CSS = """
/* The course's front page on the same sheet: the intro on the reading edge, each module's name on the label edge with its
   lessons beside it, and getting started in the column to the right. No cards or boxes: hairlines and the two edges. */
.index-page { max-width: calc(var(--vf-wide) + 64px + 320px); padding-top: var(--s6); padding-bottom: var(--s7);
  padding-left: max(40px, env(safe-area-inset-left, 0px)); padding-right: max(40px, env(safe-area-inset-right, 0px)); }
.index-grid { display: grid; grid-template-columns: var(--vf-wide) 320px; column-gap: 64px; align-items: start; }
.index-grid > .intro { grid-column: 1; grid-row: 1; }
.index-grid > .start { grid-column: 2; grid-row: 1 / span 2; position: sticky; top: 40px; }
.index-grid > .lessons { grid-column: 1; grid-row: 2; }
.intro > p { margin: 0 0 var(--s3) calc(var(--vf-label) + var(--vf-gap)); max-width: var(--vf-text); }
.intro .goal { font-size: var(--t-lead); line-height: 1.42; color: var(--ink); letter-spacing: -.005em; margin-bottom: var(--s4); }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
.index-page h2 { font: 600 var(--t-h2)/1.15 var(--body); letter-spacing: -.015em; color: var(--ink); margin: var(--s6) 0 var(--s3); padding: 0; border: 0; }
.lessons .order { margin: 0 0 var(--s4) calc(var(--vf-label) + var(--vf-gap)); color: var(--muted); font-size: var(--t-small); }
.mod { display: grid; grid-template-columns: var(--vf-label) minmax(0, var(--vf-text)); column-gap: var(--vf-gap); align-items: start;
  border-top: 1px solid var(--vf-edge); padding-top: var(--s3); margin-bottom: var(--s5); }
.mod > * { grid-column: 2; }
.module { grid-column: 1; grid-row: 1 / span 2; font: 500 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); margin: 6px 0 0; padding-right: 32px; }
.lesson-list { list-style: none; margin: 0; padding: 0; display: grid; }
.lesson { display: grid; grid-template-columns: 40px minmax(0, 1fr); column-gap: 0; padding: 0 0 var(--s3); margin: 0 0 var(--s3) -40px; position: relative;
  border-bottom: 1px solid var(--vf-hair); }
.lesson:last-child { border-bottom: 0; margin-bottom: 0; }
.lesson .num { grid-row: 1 / span 3; font: 500 13px/2.6 var(--mono); color: var(--brass-ink); font-variant-numeric: tabular-nums; }
.lesson-title { margin: 0; font: 600 var(--t-lead)/1.3 var(--body); letter-spacing: -.01em; text-wrap: balance; }
.lesson-title a { color: var(--ink); text-decoration: none; }
.lesson-title a::after { content: ""; position: absolute; inset: 0; }
.lesson-title a:hover { color: var(--link); text-decoration: underline; text-decoration-thickness: 2px; }
.lesson-title a:focus-visible { outline: none; }
.lesson:has(.lesson-title a:focus-visible) { outline: 2px solid var(--brass); outline-offset: 4px; border-radius: 3px; }
.lesson .info { grid-column: 2; margin-top: 2px; }
.lesson .sub { font: 400 var(--t-label)/1.5 var(--mono); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }
.lesson .sets { position: relative; z-index: 1; grid-column: 2; margin-top: var(--s1); font-size: var(--t-small); }
.lesson .sets > a { font-weight: 500; }
/* material not written yet: plain entries, no number and no link */
.planned { list-style: none; margin: var(--s2) 0 0; padding: 0; display: grid; gap: var(--s2); }
.planned li { color: var(--muted); font-size: var(--t-small); line-height: 1.5; }
.planned .label { font: 400 11px/1.5 var(--mono); letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; }
.planned .what + .label::before { content: "· "; }
.start { border-top: 2px solid var(--brass); padding-top: var(--s3); font-size: var(--t-small); line-height: 1.55; }
.start h2 { font: 600 var(--t-lead)/1.25 var(--body); margin: 0 0 var(--s3); }
.start h3 { font: 600 var(--t-body)/1.35 var(--body); color: var(--ink); margin: var(--s4) 0 var(--s2); }
.start h2 + h3 { margin-top: 0; }
.start p { margin: 0 0 var(--s3); }
.steps { list-style: none; counter-reset: step; margin: 0; padding: 0; display: grid; gap: var(--s3); }
.steps li { counter-increment: step; display: grid; grid-template-columns: 24px minmax(0, 1fr); align-items: baseline; }
.steps li::before { content: counter(step); font: 500 13px/1 var(--mono); color: var(--brass-ink); }
.steps code, .start code { font-family: var(--mono); font-size: .9em; color: var(--ink); }
footer { margin-left: calc(var(--vf-label) + var(--vf-gap)); }
@media (max-width: 1339px) {
  .index-page { max-width: var(--vf-wide); }
  .index-grid { grid-template-columns: minmax(0, 1fr); }
  .index-grid > * { grid-column: 1 !important; grid-row: auto !important; position: static !important; }
  .start { margin-top: var(--s5); max-width: var(--vf-text); margin-left: calc(var(--vf-label) + var(--vf-gap)); }
}
@media (max-width: 1039px) {
  .index-page { max-width: var(--vf-text); padding-left: max(24px, env(safe-area-inset-left, 0px)); padding-right: max(24px, env(safe-area-inset-right, 0px)); }
  .intro > p, .lessons .order, .start, footer { margin-left: 0; }
  .mod { display: block; }
  .module { margin: 0 0 var(--s3); }
  .lesson { margin-left: 0; grid-template-columns: 32px minmax(0, 1fr); }
}
@media (max-width: 740px) {
  .index-page { padding: var(--s5) max(var(--vf-pad), env(safe-area-inset-right, 0px)) var(--s6) max(var(--vf-pad), env(safe-area-inset-left, 0px)); }
  .index-page h2 { margin-top: var(--s5); }
}
"""

# The About page: headings on the label edge, the text on the reading edge.
ABOUT_CSS = """
.about-page { max-width: var(--vf-wide); padding-top: var(--s6); padding-bottom: var(--s7);
  padding-left: max(40px, env(safe-area-inset-left, 0px)); padding-right: max(40px, env(safe-area-inset-right, 0px)); }
#about > * { max-width: var(--vf-text); margin-left: calc(var(--vf-label) + var(--vf-gap)); }
#about > h2 { max-width: var(--vf-wide); margin: var(--s6) 0 var(--s3); padding: 0; border: 0; display: block; font: 600 var(--t-h2)/1.15 var(--body); letter-spacing: -.015em; color: var(--ink); }
#about > h2:first-child { margin-top: 0; }
#about p, #about li { margin-top: 0; margin-bottom: var(--s3); }
#about ul { list-style: none; padding-left: 0; }
#about li { position: relative; }
#about li::before { content: ""; position: absolute; left: -19px; top: .74em; width: 5px; height: 5px; border-radius: 50%; background: var(--vf-edge); }
#about code { font-family: var(--mono); font-size: .86em; background: none; border: 0; padding: 0; color: var(--ink); }
.about-page footer { margin-left: calc(var(--vf-label) + var(--vf-gap)); }
@media (max-width: 1039px) {
  .about-page { max-width: var(--vf-text); padding-left: max(24px, env(safe-area-inset-left, 0px)); padding-right: max(24px, env(safe-area-inset-right, 0px)); }
  #about > *, .about-page footer { margin-left: 0; }
  #about ul { padding-left: 22px; }
  #about li::before { left: -17px; }
}
@media (max-width: 740px) {
  .about-page { padding: var(--s5) max(var(--vf-pad), env(safe-area-inset-right, 0px)) var(--s6) max(var(--vf-pad), env(safe-area-inset-left, 0px)); }
  #about > h2 { margin-top: var(--s5); }
}
"""




def module_order(course):
    """The course's modules in the decided order (module_order_decision), then any the decision leaves out, in file order."""
    modules = course.get("modules", [])
    order = (course.get("module_order_decision") or {}).get("order") or []
    by_id = {m["id"]: m for m in modules}
    return [by_id[i] for i in order if i in by_id] + [m for m in modules if m["id"] not in order]


def index_page(domain, folder, course, built, practice=()):
    """The course's front page: what the course is and two ways to study it, then every module in order, with a card for each
    lesson that has a page and a plain "Not written yet" entry for each lesson without one and each planned topic (from the
    module's planned_topics), and one for a module with neither. practice: ids of the lessons that have a practice page."""
    numbers, modules = ReaderNumbers(course), module_order(course)
    by_id = {m["id"]: m for m in modules}

    def module_of(l):
        if l.get("module_id") in by_id:
            return l["module_id"]
        return next((m["id"] for m in modules if l["id"] in m.get("lesson_ids", [])), None)

    def card(l):
        title = html.escape(numbers.text(l["title"]))
        info = f'<div class="info"><span class="sub">About {l["time_minutes"]} minutes</span></div>' if l.get("time_minutes") else ""
        sets = f'<div class="sets"><a href="{practice_file(l["id"])}">Practice the names</a></div>' if l["id"] in practice else ""
        return (f'<li class="lesson"><span class="num"><span class="sr">Lesson </span>{study.lesson_number(course, l["id"])}</span>'
                f'<h4 class="lesson-title"><a href="{l["id"]}.html">{title}</a></h4>{info}{sets}</li>')

    def planned(what):
        what = f'<span class="what">{html.escape(what)}</span> ' if what else ""
        return f'<li>{what}<span class="label">Not written yet</span></li>'

    rows = []
    for m in [*modules, None]:                     # None: lessons that belong to no module, after the modules
        lessons = [l for l in course["lessons"] if module_of(l) == (m["id"] if m else None)]
        if m is None and not lessons:
            continue
        cards = [card(l) for l in lessons if l["id"] in built]
        todo = [numbers.text(l["title"]) for l in lessons if l["id"] not in built]
        todo += [numbers.text(PLANNING_NOTE.sub("", t["topic"] if isinstance(t, dict) else str(t)))
                 for t in (m or {}).get("planned_topics", [])]
        if m and not lessons and not todo:
            todo = [""]                            # a module with nothing recorded under it yet
        first = next((study.lesson_number(course, l["id"]) for l in lessons if l["id"] in built), 1)
        rows.append('<div class="mod">' + (f'<h3 class="module">{html.escape(numbers.text(m["title"]))}</h3>' if m else "")
                    + (f'<ol class="lesson-list" start="{first}">{"".join(cards)}</ol>' if cards else "")
                    + (f'<ul class="planned">{"".join(planned(t) for t in todo)}</ul>' if todo else "") + "</div>")
    first = next((l["id"] for l in course["lessons"] if l["id"] in built), None)
    lesson1 = f'<a href="{first}.html">Lesson 1</a>' if first else "Lesson 1"
    title, repo = html.escape(course["title"]), html.escape(REPO_URL)
    return f"""{CHARSET}
<title>{title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="{html.escape(numbers.text(course["goal"]))}">
{FONTS}
<style>{PAGE_CSS}{SHEET_CSS}{INDEX_CSS}</style>
<div class="page index-page">
  <div class="index-grid">
  <header class="intro">
    <h1>{title}</h1>
    <p class="goal">{html.escape(numbers.text(course["goal"]))}</p>
    <p class="about">{title} is a course built with <a href="{repo}">{TOOL_NAME}</a>, an open tool that pairs you with an AI tutor. You read one part of a lesson here, then the tutor asks you questions about it.</p>
    <p class="made">{html.escape(made_with_ai(course))} <a href="{ABOUT_FILE}">About this course</a></p>
  </header>
    <section class="start" aria-labelledby="start-h">
      <h2 id="start-h">Getting started</h2>
      <h3>Try it now in a chat app</h3>
      <p>Nothing to install. Open {lesson1} and read part 1. In the box at the end of it, press "Copy a message for your tutor", choose "ChatGPT or another chat app", and paste the message into ChatGPT, Claude or another chat app. The chat does not keep a record between conversations: at the end it gives you a short summary of your progress to paste in next time.</p>
      <h3>For a tutor that remembers your progress</h3>
      <p>Use Claude Code with a copy of the course. It keeps a record of what you have shown you know, on your own computer, from one session to the next.</p>
      <ol class="steps">
        <li><span>Sign up for Claude at <a href="https://claude.ai/">claude.ai</a>. Claude Code comes with the paid plans (<a href="https://claude.com/pricing">plans and prices</a>).</span></li>
        <li><span>Install <a href="https://code.claude.com/docs/en/quickstart">Claude Code</a> (its guide shows how to open a terminal if you have never used one), or the <a href="https://claude.com/download">Claude desktop app</a> and use its <a href="https://code.claude.com/docs/en/desktop">Code tab</a>.</span></li>
        <li><span>Install <a href="https://www.python.org/downloads/">Python</a>. The tutor uses it to keep your records; you never run it yourself.</span></li>
        <li><span>Get the course: clone <a href="{repo}">the repository</a> with git, or on that page choose Code, then Download ZIP, and unzip it.</span></li>
        <li><span>Open that folder in Claude Code and type <code>/teach {html.escape(domain)}</code>.</span></li>
        <li><span>Read part 1 of {lesson1} here, then tell the tutor you have read it.</span></li>
      </ol>
    </section>
    <section class="lessons" aria-labelledby="lessons-h">
      <h2 id="lessons-h">Lessons</h2>
      <p class="order">Take them in order: each one builds on the ones before.</p>
      {''.join(rows)}
    </section>
  </div>
  <footer><p>These pages save nothing you do. <a href="{ABOUT_FILE}">About this course</a></p></footer>
</div>
"""


def about_page(domain, folder, course, built):
    """Said once for the whole course: what it is, how its lessons were made and checked, where values for a real engine come
    from, how to study with a tutor, credits and licences, and where the repository is."""
    numbers = ReaderNumbers(course)
    title, repo = html.escape(course["title"]), html.escape(REPO_URL)
    reviewed = any(l.get("status") == "reviewed" for l in course["lessons"])
    human = ("<p><strong>No human expert has reviewed these lessons.</strong> A review by AI is not the same as a check by an "
             "expert, and the lessons may contain mistakes.</p>" if not reviewed else
             "<p>Some lessons have had a further review since; the repository records which. A review by AI is not the same as a "
             "check by an expert, and the lessons may still contain mistakes.</p>")
    credits = folder / "visuals" / "photos" / "CREDITS.md"
    credits = (f"<p>Some pictures are photos or drawings by other people. Each one carries its credit and licence beside it, and "
               f"the full list is in the repository, in the file <code>courses/{html.escape(domain)}/visuals/photos/CREDITS.md</code>.</p>"
               if credits.exists() else "")
    return f"""{CHARSET}
<title>About this course: {title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{FONTS}
<style>{PAGE_CSS}{SHEET_CSS}{ABOUT_CSS}</style>
<div class="page about-page">
  <div class="crumbs"><a href="{INDEX_FILE}">{title}</a> · About</div>
  <h1>About this course</h1>
  <article id="about">
    <h2>What this is</h2>
    <p>{html.escape(numbers.text(course["goal"]))}</p>
    <p>It is a set of lesson pages that you read with an AI tutor, built with <a href="{repo}">{TOOL_NAME}</a>, an open tool. You read one part of a lesson, then the tutor asks you questions about that part, one at a time, before you read on.</p>
    <h2>How the lessons are made</h2>
    <p>Each lesson was written by AI from the sources listed at its end. Its factual claims are listed in the repository, each with the source that supports it; a claim that follows by reasoning from others is marked as such, and so is any not yet confirmed in a source.</p>
    <p>Before a lesson is used for teaching, a separate AI reviewer, one that did not write it, checks it for accuracy, for teaching and for its questions, in up to three rounds of review and correction. The record of each round is kept in the repository.</p>
    {human}
    <h2>Values for a real engine</h2>
    <p>{html.escape(MANUAL)} The lessons explain what such values mean and why they matter.</p>
    <h2>How to study with a tutor</h2>
    <ul>
      <li>Read one part of a lesson, with its pictures. Each part ends with a box: stop there.</li>
      <li>Press "Copy a message for your tutor" in the box, paste the message into your tutor and talk that part over. The tutor asks one question at a time, about that part only.</li>
      <li>The tutor does not give you an answer before you have tried. You can ask for a hint or an explanation, say "I don't know", or disagree with its feedback at any time.</li>
      <li>After the last part, close the page for the end-of-lesson questions: mixed questions on the whole lesson, then you explain the main idea in your own words.</li>
      <li>Take the lessons in order: each one builds on the ones before.</li>
    </ul>
    <p>You can study in any chat app, such as ChatGPT or Claude, with nothing to install. The chat does not keep a record between conversations, so at the end it gives you a short summary of your progress to paste in next time. Or use Claude Code with a copy of the course: it keeps a record of what you have shown you know, on your own computer, from one session to the next. <a href="{INDEX_FILE}#start-h">Getting started</a> shows both ways.</p>
    <h2>Pictures and licences</h2>
    {credits}
    <p>The lessons, drawings and other course material are under the Creative Commons Attribution-ShareAlike 4.0 licence (CC BY-SA 4.0), and the program code under the MIT licence. The files <code>LICENSE-CONTENT.md</code> and <code>LICENSE</code> in the repository give the details and the exceptions.</p>
    <p>The pages load their fonts from Google Fonts and the program that shows the lesson text (marked) from cdnjs.</p>
    <h2>The repository</h2>
    <p>Everything behind these pages is in the public repository <a href="{repo}">{html.escape(REPO_URL.split("://")[-1])}</a>: the lessons, the list of sources, the claim checks and the review records.</p>
  </article>
  <footer><p>These pages save nothing you do.</p></footer>
</div>
"""


def document(body):
    """A full HTML document for a web server (nginx); --bare keeps the fragment for hosts that add their own wrapper. The head is
    everything before the page's first <div class="page..."> (whatever other classes it has)."""
    at = re.search(r'<div class="page[" ]', body)
    head, rest = (body[:at.start()], body[at.start():]) if at else ("", body)
    if CHARSET not in head:
        head = CHARSET + "\n" + head
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n" + head
            + "</head>\n<body>\n" + rest + "</body>\n</html>\n")


STYLE_GUIDE = "design/style-guide.html"     # beside the lessons, out of the way of the learner pages; no page links to it


def write_atomic(path, text, newline=None):
    """Writes text to path under a temporary name in the same folder, then puts it in place, so a reader never sees half a file.
    The file gets the mode a new file would get (0o666 less the umask): mkstemp makes it 0600, which a web server running as
    another user could not read. On failure the temporary file is removed and the old file stays."""
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline=newline) as f:
            f.write(text)
        umask = os.umask(0)
        os.umask(umask)
        os.chmod(tmp, 0o666 & ~umask)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def build(domain, out, only=None, bare=False, sources=None, written=None, failed=None):
    """Writes the pages into the folder out and returns the paths of the lesson pages. sources: folder holding the course's source files
    (default courses/<d>/sources/files), for photo figures that have no tracked image in visuals/photos. written: a list
    that gets the path of every file written (lesson pages, practice pages, index, About page).
    A one-lesson build (only) writes no index or About page; its pages link to them only if both are already in out, so that a
    page built on its own has no link that leads nowhere.
    A lesson with a hand-laid page (courses/<d>/pages/<id>.html) is built by lesson_page.py. A lesson whose page fails its check
    or cannot be built keeps the files it already has in out; the reason goes to stderr and into failed (a list), and the other
    pages are still built. Every file is written under a temporary name in out and then put in place."""
    wrap = (lambda b: b) if bare else document
    folder, course = study.load_course(domain)
    target = Path(out)
    cache = study.ROOT / "site" / ".cache"                   # resized photos; kept out of the folder that gets served
    target.mkdir(parents=True, exist_ok=True)
    links = not only or all((target / f).is_file() for f in (INDEX_FILE, ABOUT_FILE))
    built, practice = [], []

    def write(name, body, whole=False):
        if whole and bare:                                      # a whole document (a hand-laid page) as a fragment
            body = CHARSET + "\n" + re.sub(r"(?s)^.*?<head>\s*|</head>\s*<body>\s*|\s*</body>\s*</html>\s*$", "", body).replace(CHARSET, "", 1).lstrip()
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        write_atomic(target / name, body if whole else wrap(body))
        if written is not None:
            written.append(target / name)

    for l in course["lessons"]:
        if l["status"] not in study.READY or (only and l["id"] != only):
            continue
        try:
            if (folder / "pages" / f"{l['id']}.html").is_file():
                import lesson_page as hand                     # here, not at the top: lesson_page imports this module
                pages = [(f"{l['id']}.html", hand.build_page(domain, l["id"], links, cache, sources), True)]
            else:
                pages = [(f"{l['id']}.html", lesson_page(domain, folder, course, l, cache, sources, links), False)]
            if practice_sections(folder, course, l):
                pages.append((practice_file(l["id"]), practice_page(domain, folder, course, l, cache, sources, links), False))
        except Exception as e:                                  # this lesson keeps the files it has; the others are still built
            print(f"{domain} {l['id']}: not built, its old files are kept: {e}", file=sys.stderr)
            if failed is not None:
                failed.append(l["id"])
            if (target / f"{l['id']}.html").is_file():
                built.append(l["id"])
                if (target / practice_file(l["id"])).is_file():
                    practice.append(l["id"])
            continue
        for name, body, whole in pages:
            write(name, body, whole)
        built.append(l["id"])
        if len(pages) > 1:
            practice.append(l["id"])
        elif (target / practice_file(l["id"])).exists():
            (target / practice_file(l["id"])).unlink()          # the lesson had a practice page once; nothing links to it now
    if not only:
        write(INDEX_FILE, index_page(domain, folder, course, built, practice))
        write(ABOUT_FILE, about_page(domain, folder, course, built))
        if (folder / "pages").is_dir():                         # the style guide of hand-laid pages; no learner page links to it
            try:
                import lesson_page as hand
                write(STYLE_GUIDE, hand.guide_html(), True)
            except Exception as e:
                print(f"{domain} style guide: not built, its old file is kept: {e}", file=sys.stderr)
                if failed is not None:
                    failed.append("style-guide")
    return [target / f"{b}.html" for b in built]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domain")
    ap.add_argument("--lesson")
    ap.add_argument("--out", help="the folder the pages go in (default: site/<domain>); with several courses and no --domain,"
                    " each course goes in <out>/<domain>")
    ap.add_argument("--bare", action="store_true", help="write fragments without <html>/<head>/<body> (for hosts that wrap pages)")
    ap.add_argument("--sources", help="folder with the course source files (default: courses/<domain>/sources/files), for photo"
                    " figures with no tracked image in visuals/photos; useful in a git worktree, which has no copy of the untracked files")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    chosen = [args.domain] if args.domain else study.domains()
    failed = []
    for d in chosen:
        written = []
        out = study.ROOT / "site" / d if not args.out else Path(args.out) / d if len(chosen) > 1 else Path(args.out)
        build(d, out, args.lesson, args.bare, args.sources, written, failed)
        for p in written:
            print(f"wrote {p}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
