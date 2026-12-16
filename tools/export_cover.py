"""Save one drawing from a built lesson page as the picture on the course's index (courses/<domain>/visuals/cover.svg).

  python3 tools/export_cover.py --domain D --lesson L02 --figure exploded-view --box "104 8 300 664"

The drawing is the lesson's own, unchanged except that its labels are left out (the index shows it as a picture). --box is the
part of the drawing to show: x, y, width and height in the drawing's units. Run it again when the figure changes. Needs Edge,
Chrome or Chromium."""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import build_site
import study
from test_practice import BROWSER

JS = """<script>addEventListener("load", () => setTimeout(() => {
  const svg = document.querySelector('[data-figure="%s"] svg').cloneNode(true);
  for (const g of svg.querySelectorAll("g")) if (g.querySelector(":scope > text")) g.remove();
  for (const n of [svg, ...svg.querySelectorAll("*")]) for (const a of [...n.attributes]) if (/^(data-|aria-|role$|tabindex$|class$)/.test(a.name)) n.removeAttribute(a.name);
  svg.setAttribute("viewBox", "%s"); svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false"); svg.setAttribute("class", "cover-drawing");
  document.body.innerHTML = '<div id="cover">' + svg.outerHTML + "</div><!--end-->";
}, 300));</script>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Save a lesson drawing as the index's picture.")
    for a in ("--domain", "--lesson", "--figure", "--box"):
        ap.add_argument(a, required=True)
    args = ap.parse_args(argv)
    if not BROWSER:
        raise SystemExit("no Edge, Chrome or Chromium found")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        build_site.build(args.domain, Path(tmp) / "site")
        page = Path(tmp) / "site" / f"{args.lesson}.html"
        text = re.sub(r"<link [^>]*https?://[^>]*>", "", page.read_text(encoding="utf-8"))
        page.write_text(text + JS % (args.figure, args.box), encoding="utf-8")
        dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--host-resolver-rules=MAP * ~NOTFOUND",
                              f"--user-data-dir={Path(tmp) / 'profile'}", "--virtual-time-budget=4000", "--dump-dom", page.as_uri()],
                             capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    m = re.search(r'<div id="cover">(<svg.*</svg>)</div><!--end-->', dom, re.S)
    if not m:
        raise SystemExit("the drawing was not found on the page")
    out = study.ROOT / "courses" / args.domain / "visuals" / "cover.svg"
    out.write_text(m.group(1).replace("></polygon>", "/>").replace("></path>", "/>").replace("></line>", "/>") + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
