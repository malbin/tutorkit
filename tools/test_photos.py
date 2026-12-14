"""Photo figures: the stdlib CCITT G4 / PDF figure reader and the page builder's image inlining."""
import base64
import hashlib
import json
import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

import build_site
import export_photos
import pdf_figure
import quality

# 8 pixels wide, 4 rows, coded by hand (ITU-T T.6):
#   row 0 all white            V0                                  "1"
#   row 1 black at 2..5        horizontal, white 2, black 4; V0    "001" "0111" "011" "1"
#   row 2 same as row 1        V0 V0 V0                            "111"
#   row 3 black at 3..6        VR1 VR1 V0                          "011" "011" "1"
G4_BITS = "1" + "001" + "0111" + "011" + "1" + "111" + "011" + "011" + "1"
G4_RUNS = [[], [(2, 6)], [(2, 6)], [(3, 7)]]


def bits_to_bytes(bits):
    bits += "0" * (-len(bits) % 8)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


def tiny_pdf(stream, width=8, height=4):
    """A one-page PDF whose page draws one CCITT G4 image."""
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 8 4] /Resources << /XObject << /Im1 4 0 R >> >> >>",
        (b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /BitsPerComponent 1 /ColorSpace /DeviceGray "
         b"/Filter /CCITTFaxDecode /DecodeParms << /K -1 /Columns %d /Rows %d >> /Length %d >>\nstream\n"
         % (width, height, width, height, len(stream))) + stream + b"\nendstream",
    ]
    out = b"%PDF-1.4\n"
    for i, o in enumerate(objs, 1):
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    return out + b"trailer\n<< /Root 1 0 R /Size 5 >>\n%%EOF\n"


def png_pixels(data):
    """(width, height, bit depth, raw scanlines) of a PNG written by pdf_figure.png (filter 0 only)."""
    w, h, depth = struct.unpack(">IIB", data[16:25])
    i, idat = 8, b""
    while i < len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        if data[i + 4:i + 8] == b"IDAT":
            idat += data[i + 8:i + 8 + n]
        i += 12 + n
    return w, h, depth, zlib.decompress(idat)


class G4Tests(unittest.TestCase):
    def test_code_tables_are_prefix_free(self):
        for table in (pdf_figure.WHITE, pdf_figure.BLACK, pdf_figure.MODES):
            codes = sorted(table)
            for a, b in zip(codes, codes[1:]):
                self.assertFalse(b.startswith(a), (a, b))
        self.assertEqual(pdf_figure.WHITE["00110101"], 0)
        self.assertEqual(pdf_figure.BLACK["0000110111"], 0)
        self.assertEqual(pdf_figure.WHITE["010011011"], 1728)

    def test_decodes_horizontal_and_vertical_modes(self):
        self.assertEqual(pdf_figure.g4_decode(bits_to_bytes(G4_BITS), 8, 4), G4_RUNS)

    def test_long_runs_use_makeup_codes(self):
        # one row, 100 wide: horizontal mode, white 70 (makeup 64 + 6), black 30, which ends the line
        bits = "001" + "11011" + "1110" + "000001101000"
        self.assertEqual(pdf_figure.g4_decode(bits_to_bytes(bits), 100, 1), [[(70, 100)]])

    def test_bilevel_png_full_and_scaled(self):
        w, h, depth, raw = png_pixels(pdf_figure.bilevel_png(G4_RUNS, 8))
        self.assertEqual((w, h, depth), (8, 4, 1))
        self.assertEqual(raw[1 * 2 + 1], 0b11000011)        # row 1: white = 1, black at 2..5
        w, h, depth, raw = png_pixels(pdf_figure.bilevel_png(G4_RUNS, 8, crop=(2, 0, 4, 4), scale=2))
        self.assertEqual((w, h, depth), (2, 2, 8))
        self.assertEqual(raw, bytes([0, 255 - 127, 255 - 127]) + bytes([0, 255 - 191, 0]))

    def test_extracts_a_figure_from_a_pdf_page(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.pdf"
            p.write_bytes(tiny_pdf(bits_to_bytes(G4_BITS)))
            pdf = pdf_figure.Pdf(p.read_bytes())
            self.assertEqual(len(pdf.pages()), 1)
            self.assertEqual(pdf_figure.image_info(pdf.page_images(1)[0][1])["filters"], ["CCITTFaxDecode"])
            w, h, _, _ = png_pixels(pdf_figure.extract(p, 1))
            self.assertEqual((w, h), (8, 4))
            with self.assertRaisesRegex(ValueError, "out of range"):
                pdf_figure.extract(p, 2)


def tiny_png(w=4, h=3):
    return pdf_figure.png(w, h, [bytes([200] * w)] * h)


class PhotoPayloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.src = Path(self.tmp.name) / "files"
        (self.src / "photos").mkdir(parents=True)
        self.cache = Path(self.tmp.name) / "site" / ".cache" / "photos"
        self.png = tiny_png()
        (self.src / "photos" / "a.png").write_bytes(self.png)

    def payload(self, spec, budget=None):
        return build_site.photo_payload(self.src, dict({"labels": [{"part": "p", "name": "Part", "text": "t", "at": [1, 1]}]}, **spec),
                                        self.cache, [budget or build_site.PAGE_PHOTO_BUDGET])

    def test_small_image_is_inlined_as_a_data_uri(self):
        with mock.patch.object(build_site, "RESIZERS", []):
            out = self.payload({"file": "photos/a.png", "sha256": hashlib.sha256(self.png).hexdigest()})
        self.assertEqual(base64.b64decode(out["src"].split(",", 1)[1]), self.png)
        self.assertTrue(out["src"].startswith("data:image/png;base64,"))
        self.assertEqual(out["box"], [0, 0, 4, 3])
        self.assertEqual(out["labels"][0]["name"], "Part")
        self.assertNotIn("file", out)                       # local paths are not put in the page

    def test_missing_changed_or_outside_files_show_a_placeholder(self):
        out = self.payload({"file": "photos/nope.jpg"})
        self.assertIn(build_site.PHOTO_MISSING, out["missing"])
        self.assertNotIn("src", out)
        self.assertEqual(out["labels"][0]["name"], "Part")  # labels and credit still reach the page
        self.assertIn("checksum", self.payload({"file": "photos/a.png", "sha256": "0" * 64})["missing"])
        self.assertIn("bad source path", self.payload({"file": "../files/photos/a.png"})["missing"])

    def test_large_image_without_a_resizer_is_left_out(self):
        with mock.patch.object(build_site, "RESIZERS", []), mock.patch.object(build_site, "PHOTO_ASIS_LIMIT", 10):
            self.assertIn("too large", self.payload({"file": "photos/a.png"})["missing"])

    def test_crop_is_resized_once_and_cached(self):
        calls = []

        def fake(src, crop, w, h, dst):
            calls.append((crop, w, h))
            Path(dst).write_bytes(b"\xff\xd8fake-jpeg")
        with mock.patch.object(build_site, "RESIZERS", [("fake", fake)]):
            out = self.payload({"file": "photos/a.png", "crop": [1, 1, 2, 2]})
            again = self.payload({"file": "photos/a.png", "crop": [1, 1, 2, 2]})
        self.assertEqual(calls, [((1, 1, 2, 2), 2, 2)])
        self.assertTrue(out["src"].startswith("data:image/jpeg;base64,"))
        self.assertEqual(out["box"], [1, 1, 2, 2])
        self.assertEqual(again["src"], out["src"])
        self.assertEqual(len(list(self.cache.glob("*.jpg"))), 1)

    def test_page_budget_leaves_later_photos_out(self):
        with mock.patch.object(build_site, "RESIZERS", []), mock.patch.object(build_site, "PAGE_PHOTO_BUDGET", len(self.png) + 5):
            figs = [{"id": "one", "photo": {"file": "photos/a.png"}}, {"id": "two", "photo": {"file": "photos/a.png"}},
                    {"id": "drawn"}]
            out = build_site.photo_data(self.src, figs, self.cache)
        self.assertEqual(sorted(out), ["one", "two"])
        self.assertIn("src", out["one"])
        self.assertIn("keep this page small", out["two"]["missing"])

    def test_pdf_figure_source(self):
        (self.src / "m.pdf").write_bytes(tiny_pdf(bits_to_bytes(G4_BITS)))
        out = self.payload({"pdf": {"file": "m.pdf", "page": 1, "image": 1}, "crop": [2, 0, 4, 4], "kind": "drawing"})
        self.assertTrue(out["src"].startswith("data:image/png;base64,"))
        self.assertEqual(out["box"], [2, 0, 4, 4])
        self.assertEqual(out["kind"], "drawing")
        self.assertIn("could not be read", self.payload({"pdf": {"file": "m.pdf", "page": 3}})["missing"])

    def test_image_size_reads_png_and_jpeg_headers(self):
        self.assertEqual(build_site.image_size(self.png), ("image/png", 4, 3, None))
        sof = b"\xff\xc0" + struct.pack(">HBHH", 11, 8, 30, 40) + b"\x01\x01\x11\x00"
        self.assertEqual(build_site.image_size(b"\xff\xd8" + sof + b"\xff\xda"), ("image/jpeg", 40, 30, None))
        with self.assertRaises(ValueError):
            build_site.image_size(b"GIF89a")


    # ---- tracked, ready-made images (visuals/photos)
    def track(self, spec, data, box):
        folder = Path(self.tmp.name) / "tracked"
        folder.mkdir(exist_ok=True)
        (folder / "a.png").write_bytes(data)
        (folder / "photos.json").write_text(json.dumps({"images": [
            {"file": "a.png", "sha256": hashlib.sha256(data).hexdigest(), "figure_set": "S", "figure": "a", "box": box,
             "made_from": quality.photo_made_from(spec)}]}), encoding="utf-8")
        return folder

    def test_tracked_image_is_preferred_and_needs_no_source_file_or_resizer(self):
        spec = {"file": "photos/a.png", "sha256": hashlib.sha256(self.png).hexdigest(), "crop": [1, 1, 2, 2], "max_width": 2}
        ready = tiny_png(2, 2)
        tracked = self.track(spec, ready, [1, 1, 2, 2])
        with mock.patch.object(build_site, "RESIZERS", []):
            for sources in (self.src, Path(self.tmp.name) / "no-such-folder"):
                out = build_site.photo_payload(sources, spec, self.cache, [10_000], tracked)
                self.assertEqual(base64.b64decode(out["src"].split(",", 1)[1]), ready)
                self.assertEqual(out["box"], [1, 1, 2, 2])      # source-image pixels, so label points stay right
                self.assertEqual(out["crop"], [1, 1, 2, 2])

    def test_tracked_image_made_from_something_else_is_not_used(self):
        spec = {"file": "photos/a.png", "sha256": hashlib.sha256(self.png).hexdigest()}
        ready = tiny_png(2, 2)
        tracked = self.track(spec, ready, [0, 0, 4, 3])
        self.assertIsNotNone(build_site.tracked_image(tracked, spec))
        for changed in (dict(spec, crop=[0, 0, 2, 2]), dict(spec, max_width=1), dict(spec, sha256="0" * 64), {"file": "photos/a.png"}):
            self.assertIsNone(build_site.tracked_image(tracked, changed), changed)
        (tracked / "a.png").write_bytes(ready + b"x")           # altered file: fall back to the source
        out = build_site.photo_payload(self.src, spec, self.cache, [10_000], tracked)
        self.assertEqual(base64.b64decode(out["src"].split(",", 1)[1]), self.png)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / "course"
        (self.folder / "visuals").mkdir(parents=True)
        self.src = Path(self.tmp.name) / "files"
        self.src.mkdir()
        self.png = tiny_png()
        (self.src / "a.png").write_bytes(self.png)
        self.book = tiny_png(5, 5)
        (self.src / "book.png").write_bytes(self.book)
        patch = mock.patch.object(export_photos.study, "load_course", lambda d: (self.folder, {}))
        patch.start()
        self.addCleanup(patch.stop)

    def figures(self, **changes):
        credit = {"title": "A", "author": "Ann", "license": "CC BY-SA 4.0", "source": "Commons", "source_url": "https://example.org/a"}
        free = {"file": "a.png", "sha256": hashlib.sha256(self.png).hexdigest(), "credit": credit, **changes}
        book = {"file": "book.png", "sha256": hashlib.sha256(self.book).hexdigest(), "credit": dict(credit, license="All rights reserved")}
        (self.folder / "visuals" / "figures.json").write_text(json.dumps({"sets": [
            {"id": "S", "figures": [{"id": "free", "photo": free}, {"id": "book", "photo": book}]}]}), encoding="utf-8")
        return quality.load_figure_sets(self.folder)

    def test_export_writes_only_redistributable_images_with_credits(self):
        sets = self.figures()
        written, skipped = export_photos.export("d", self.src)
        self.assertEqual(written, ["s-free.png"])
        self.assertEqual([s[0] for s in skipped], ["S/book"])
        photos = self.folder / "visuals" / "photos"
        self.assertEqual(sorted(p.name for p in photos.iterdir()), ["CREDITS.md", "photos.json", "s-free.png"])
        for text in ("Ann", "CC BY-SA 4.0", "https://example.org/a", "original file"):
            self.assertIn(text, (photos / "CREDITS.md").read_text(encoding="utf-8"))
        self.assertEqual(quality.validate_tracked_photos(self.folder, sets), [])

    def test_export_without_the_source_files_changes_nothing(self):
        self.figures()
        export_photos.export("d", self.src)
        photos = self.folder / "visuals" / "photos"
        before = {p.name: p.read_bytes() for p in photos.iterdir()}
        with self.assertRaisesRegex(ValueError, "Nothing was written"):
            export_photos.export("d", Path(self.tmp.name) / "nowhere")
        self.assertEqual({p.name: p.read_bytes() for p in photos.iterdir()}, before)

    def test_validation_guards_the_tracked_folder(self):
        sets = self.figures()
        export_photos.export("d", self.src)
        photos = self.folder / "visuals" / "photos"
        check = lambda s=sets: quality.validate_tracked_photos(self.folder, s)
        self.assertIn("export_photos", check(self.figures(crop=[0, 0, 2, 2]))[0])       # figure changed: warn
        with self.assertRaisesRegex(ValueError, "license"):
            check(self.figures(credit={"license": "All rights reserved"}))
        (photos / "book.png").write_bytes(self.book)
        with self.assertRaisesRegex(ValueError, "does not list: book.png"):
            check()
        (photos / "book.png").unlink()
        credits = (photos / "CREDITS.md").read_text(encoding="utf-8")
        (photos / "CREDITS.md").write_text(credits.replace("Ann", ""), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "lacks its author"):
            check()
        (photos / "CREDITS.md").write_text(credits, encoding="utf-8")
        (photos / "s-free.png").write_bytes(self.book)
        with self.assertRaisesRegex(ValueError, "checksum"):
            check()


if __name__ == "__main__":
    unittest.main()
