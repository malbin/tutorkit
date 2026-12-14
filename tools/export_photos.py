#!/usr/bin/env python3
"""Write the tracked, ready-made images for photo figures: courses/<d>/visuals/photos/.

    python3 tools/export_photos.py --domain D [--sources DIR]

Run this on the computer that has the course's source files, after adding or changing a photo figure in
visuals/figures.json. For each photo figure it writes the image exactly as the lesson page shows it (cropped and resized
by tools/build_site.py), plus photos.json (checksums, and what each image was made from) and CREDITS.md (author, license,
source link and changes). Lesson pages then build from a fresh clone, without the source files or an image library.

sources/files/ itself stays out of git: it holds copyrighted books. Only images whose credit names a license in
quality.PHOTO_LICENSES are written; the others are reported and skipped, and their figures keep needing the local source
file. Check the license at its source before giving a figure one of those names: this tool only reads what the credit says.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402
import quality     # noqa: E402
import study       # noqa: E402

CREDITS_HEAD = """# Credits for the images in this folder

Written by `tools/export_photos.py` from the credits in `visuals/figures.json`; do not edit it by hand.

These are the only images in the repository made from the course's source files, and they are here because their licenses
allow redistribution. Images under a CC BY-SA license that were changed are offered under that same license. The labels on
the lesson pages are drawn over the images when a page is shown; they are not part of these files.
"""


def describe_changes(spec, data, box):
    """What was done to the source image, in words, from the sizes involved."""
    _, w, h, _ = build_site.image_size(data)
    if hashlib.sha256(data).hexdigest() == spec["sha256"]:
        return "None: this is the original file."
    if spec.get("pdf"):
        return f"Cropped from PDF page {spec['pdf']['page']} and saved as PNG ({w} x {h} pixels)."
    done = [f"cropped to the {box[2]} x {box[3]} pixel region at ({box[0]}, {box[1]})"] if spec.get("crop") else []
    done += [f"resized to {w} x {h} pixels"] if (w, h) != (box[2], box[3]) else []
    done.append("saved again as JPEG")
    text = ", ".join(done)
    return text[0].upper() + text[1:] + "."


def credit_text(name, spec, changes):
    c = spec["credit"]
    lic = f"[{c['license']}]({c['license_url']})" if c.get("license_url") else c["license"]
    return (f"\n## {name}\n\n- Title: {c['title']}\n- Author: {c['author']}\n- License: {lic}\n"
            f"- Source: {c['source']}, <{c['source_url']}>\n- Changes: {changes}\n")


def export(domain, sources=None):
    """Returns (written file names, [(figure, reason skipped)])."""
    folder, _ = study.load_course(domain)
    sources = Path(sources or folder / "sources" / "files")
    out = folder / "visuals" / "photos"
    images, credits, files, skipped = [], CREDITS_HEAD, {}, []
    with tempfile.TemporaryDirectory() as cache:
        for sid, s in quality.load_figure_sets(folder).items():
            for f in s.get("figures", []):
                spec = f.get("photo")
                if not spec:
                    continue
                label, c = f"{sid}/{f['id']}", spec.get("credit") or {}
                if c.get("license") not in quality.PHOTO_LICENSES:
                    skipped.append((label, f"license {c.get('license')!r} is not on the list of redistributable ones"))
                    continue
                if not spec.get("sha256"):
                    skipped.append((label, "its figures.json entry has no sha256 for the source file"))
                    continue
                try:
                    mime, data, box = build_site.source_image(sources, spec, Path(cache))
                except build_site.PhotoMissing as e:
                    # Never replace a good tracked set with a partial one because a source file is absent here.
                    raise ValueError(f"{label}: no image{e} Nothing was written.")
                name = re.sub(r"[^a-z0-9-]+", "-", f"{sid}-{f['id']}".lower()) + (".png" if mime == "image/png" else ".jpg")
                changes = describe_changes(spec, data, box)
                files[name] = data
                images.append({"file": name, "sha256": hashlib.sha256(data).hexdigest(), "figure_set": sid, "figure": f["id"],
                               "box": box, "made_from": quality.photo_made_from(spec)})
                credits += credit_text(name, spec, changes)
    out.mkdir(parents=True, exist_ok=True)
    for e in quality.load_tracked_photos(out):              # images this tool wrote earlier and no longer needs
        if e["file"] not in files and Path(e["file"]).name == e["file"]:
            (out / e["file"]).unlink(missing_ok=True)
    for name, data in files.items():
        (out / name).write_bytes(data)
    doc = ("Ready-made images for photo figures, written by tools/export_photos.py. box: the region of the source image "
           "[x, y, w, h], in its pixels, that the file covers. made_from: the figures.json values the image was made with; "
           "the page builder uses the file only while they still match.")
    (out / quality.PHOTO_INDEX).write_text(json.dumps({"schema": 1, "_doc": doc, "images": images}, indent=2, ensure_ascii=False) + "\n",
                                           encoding="utf-8", newline="\n")
    (out / quality.PHOTO_CREDITS).write_text(credits, encoding="utf-8", newline="\n")
    return sorted(files), skipped


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domain", required=True)
    ap.add_argument("--sources", help="folder with the course source files (default: courses/<domain>/sources/files)")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        written, skipped = export(args.domain, args.sources)
    except ValueError as e:
        sys.exit(f"ERROR {e}")
    for name in written:
        print(f"wrote visuals/photos/{name}")
    for label, why in skipped:
        print(f"SKIPPED {label}: {why}")


if __name__ == "__main__":
    main()
