"""Read figure images out of a scanned PDF and return them as PNG (stdlib only).

    python3 -I tools/scan/pdf_figure.py <pdf> <page> --list
    python3 -I tools/scan/pdf_figure.py <pdf> <page> <out.png> [--image N] [--crop x,y,w,h] [--scale K]

<page> is the PDF page index (1-based, not the printed page number). --list prints the page's images (index, size,
filter). Handles 1-bit CCITT G4 images (/CCITTFaxDecode, K < 0), which is how TM 9-8000 stores its figures, and
plain /FlateDecode 8-bit gray or RGB images; other filters are refused. Object streams are followed. Used by
tools/build_site.py to inline a figure from a course source at build time, so the extracted image never has to be
written next to the source. (tools/export_photos.py keeps a tracked copy of the figures whose license allows it.)
"""
from __future__ import annotations

import re
import struct
import sys
import zlib
from pathlib import Path

# ---------------------------------------------------------------- PDF objects
class Pdf:
    def __init__(self, data: bytes):
        self.data = data
        self.objs = {}
        for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b', data):
            e = data.find(b'endobj', m.end())
            self.objs[int(m.group(1))] = data[m.end():e if e >= 0 else len(data)]
        for n, body in list(self.objs.items()):           # objects packed in object streams
            if not re.search(rb'/Type\s*/ObjStm', body[:600]):
                continue
            head, raw = self.stream(body)
            try:
                inner = zlib.decompress(raw)
            except zlib.error:
                continue
            count = int(re.search(rb'/N\s+(\d+)', head).group(1))
            first = int(re.search(rb'/First\s+(\d+)', head).group(1))
            nums = list(map(int, inner[:first].split()))
            pairs = [(nums[2 * k], nums[2 * k + 1]) for k in range(count)]
            for k, (on, off) in enumerate(pairs):
                end = pairs[k + 1][1] if k + 1 < count else len(inner) - first
                self.objs.setdefault(on, inner[first + off:first + end])

    def deref(self, b: bytes) -> bytes:
        m = re.match(rb'\s*(\d+)\s+\d+\s+R', b)
        return self.objs[int(m.group(1))] if m else b

    def stream(self, body: bytes):
        i = body.find(b'stream')
        head = body[:i]
        lm = re.search(rb'/Length\s+(\d+)(\s+\d+\s+R)?', head)
        n = int(self.objs[int(lm.group(1))].strip()) if lm.group(2) else int(lm.group(1))
        s = i + 6
        if body[s:s + 2] == b'\r\n':
            s += 2
        elif body[s:s + 1] in (b'\n', b'\r'):
            s += 1
        return head, body[s:s + n]

    def pages(self):
        roots = re.findall(rb'/Root\s+(\d+)\s+\d+\s+R', self.data)
        root = self.objs[int(roots[-1])]
        out = []

        def walk(n, seen):
            if n in seen:
                return
            seen.add(n)
            b = self.objs[n]
            if re.search(rb'/Type\s*/Pages\b', b):
                km = re.search(rb'/Kids\s*\[([^\]]*)\]', b)
                for k in re.findall(rb'(\d+)\s+\d+\s+R', km.group(1)):
                    walk(int(k), seen)
            else:
                out.append(n)
        walk(int(re.search(rb'/Pages\s+(\d+)\s+\d+\s+R', root).group(1)), set())
        return out

    def page_images(self, page: int):
        """[(object number, head, data)] for the image XObjects on a 1-based page index, in resource order."""
        pages = self.pages()
        if not 1 <= page <= len(pages):
            raise ValueError(f"page {page} out of range 1..{len(pages)}")
        pb = self.objs[pages[page - 1]]
        rm = re.search(rb'/Resources\s*(\d+\s+\d+\s+R|<<)', pb)
        if not rm:
            return []
        res = self.deref(rm.group(1)) if rm.group(1) != b'<<' else pb[rm.start():]
        xm = re.search(rb'/XObject\s*(\d+\s+\d+\s+R|<<[^>]*>>)', res, re.S)
        if not xm:
            return []
        out = []
        for ref in re.findall(rb'/[^\s/<>\[\]]+\s+(\d+)\s+\d+\s+R', self.deref(xm.group(1))):
            body = self.objs.get(int(ref), b'')
            if b'stream' not in body or not re.search(rb'/Subtype\s*/Image', body[:body.find(b'stream')]):
                continue
            head, data = self.stream(body)
            out.append((int(ref), head, data))
        return out


def _int(head, key, default=None):
    m = re.search(rb'/' + key + rb'\s+(-?\d+)', head)
    return int(m.group(1)) if m else default


# ---------------------------------------------------------------- CCITT G4 (ITU-T T.6) decoding
_WT = ["00110101", "000111", "0111", "1000", "1011", "1100", "1110", "1111", "10011", "10100", "00111", "01000",
       "001000", "000011", "110100", "110101", "101010", "101011", "0100111", "0001100", "0001000", "0010111",
       "0000011", "0000100", "0101000", "0101011", "0010011", "0100100", "0011000", "00000010", "00000011",
       "00011010", "00011011", "00010010", "00010011", "00010100", "00010101", "00010110", "00010111", "00101000",
       "00101001", "00101010", "00101011", "00101100", "00101101", "00000100", "00000101", "00001010", "00001011",
       "01010010", "01010011", "01010100", "01010101", "00100100", "00100101", "01011000", "01011001", "01011010",
       "01011011", "01001010", "01001011", "00110010", "00110011", "00110100"]
_WM = ["11011", "10010", "010111", "0110111", "00110110", "00110111", "01100100", "01100101", "01101000", "01100111",
       "011001100", "011001101", "011010010", "011010011", "011010100", "011010101", "011010110", "011010111",
       "011011000", "011011001", "011011010", "011011011", "010011000", "010011001", "010011010", "011000",
       "010011011"]
_BT = ["0000110111", "010", "11", "10", "011", "0011", "0010", "00011", "000101", "000100", "0000100", "0000101",
       "0000111", "00000100", "00000111", "000011000", "0000010111", "0000011000", "0000001000", "00001100111",
       "00001101000", "00001101100", "00000110111", "00000101000", "00000010111", "00000011000", "000011001010",
       "000011001011", "000011001100", "000011001101", "000001101000", "000001101001", "000001101010",
       "000001101011", "000011010010", "000011010011", "000011010100", "000011010101", "000011010110",
       "000011010111", "000001101100", "000001101101", "000011011010", "000011011011", "000001010100",
       "000001010101", "000001010110", "000001010111", "000001100100", "000001100101", "000001010010",
       "000001010011", "000000100100", "000000110111", "000000111000", "000000100111", "000000101000",
       "000001011000", "000001011001", "000000101011", "000000101100", "000001011010", "000001100110",
       "000001100111"]
_BM = ["0000001111", "000011001000", "000011001001", "000001011011", "000000110011", "000000110100", "000000110101",
       "0000001101100", "0000001101101", "0000001001010", "0000001001011", "0000001001100", "0000001001101",
       "0000001110010", "0000001110011", "0000001110100", "0000001110101", "0000001110110", "0000001110111",
       "0000001010010", "0000001010011", "0000001010100", "0000001010101", "0000001011010", "0000001011011",
       "0000001100100", "0000001100101"]
_XM = ["00000001000", "00000001100", "00000001101", "000000010010", "000000010011", "000000010100", "000000010101",
       "000000010110", "000000010111", "000000011100", "000000011101", "000000011110", "000000011111"]


def _table(term, makeup):
    t = {c: i for i, c in enumerate(term)}
    t.update({c: 64 * (i + 1) for i, c in enumerate(makeup)})
    t.update({c: 1792 + 64 * i for i, c in enumerate(_XM)})
    return t


WHITE, BLACK = _table(_WT, _WM), _table(_BT, _BM)
MODES = {"0001": "P", "001": "H", "1": 0, "011": 1, "000011": 2, "0000011": 3, "010": -1, "000010": -2,
         "0000010": -3, "000000000001": "EOL"}


class _Bits:
    def __init__(self, data: bytes):
        self.s = "".join(format(b, "08b") for b in data)
        self.i = 0

    def code(self, table, maxlen=13):
        s, i = self.s, self.i
        for n in range(1, maxlen + 1):
            v = table.get(s[i:i + n])
            if v is not None:
                self.i = i + n
                return v
        raise ValueError(f"CCITT: no code at bit {i}")

    def run(self, table):
        total = 0
        while True:
            v = self.code(table)
            total += v
            if v < 64:
                return total

    def align(self):
        self.i = (self.i + 7) // 8 * 8


def g4_decode(data: bytes, width: int, height: int, byte_align: bool = False):
    """Decode a CCITT Group 4 stream. Returns one list per row of [start, end) black runs (0 = white)."""
    bits = _Bits(data)
    ref = []                                    # changing elements of the reference line (first one: white->black)
    rows = []
    for _ in range(height):
        if byte_align:
            bits.align()
        cur, a0, color = [], -1, 0              # color 0 = white
        r = ref + [width, width]
        while a0 < width:
            # b1: first changing element on the reference line right of a0 whose color is opposite to a0's color
            k = 0
            while k < len(r) - 2 and (r[k] <= a0 or (k % 2) != color):
                k += 1
            b1, b2 = r[k], r[k + 1] if k + 1 < len(r) else width
            mode = bits.code(MODES, 12)
            if mode == "EOL":
                return _runs(rows, width) + [[] for _ in range(height - len(rows))]
            if mode == "P":
                a0 = b2
            elif mode == "H":
                start = max(a0, 0)
                r1 = bits.run(WHITE if color == 0 else BLACK)
                r2 = bits.run(BLACK if color == 0 else WHITE)
                a1 = min(start + r1, width)
                a2 = min(a1 + r2, width)
                cur += [a1, a2]
                a0 = a2
            else:
                a1 = b1 + mode
                if a1 < 0 or a1 > width:
                    raise ValueError("CCITT: vertical mode outside the line")
                cur.append(a1)
                a0 = a1
                color ^= 1
        # a change list with even length ends on white; normalise duplicates and clip
        rows.append(cur)
        ref = _normal(cur, width)
    return _runs(rows, width)


def _normal(changes, width):
    out = []
    for c in changes:
        c = min(c, width)
        if out and out[-1] == c:
            out.pop()                           # a zero-length run cancels the change before it
        else:
            out.append(c)
    return [c for c in out if c < width] if out and out[-1] >= width else out


def _runs(rows, width):
    res = []
    for cur in rows:
        ch = _normal(cur, width) + [width]
        res.append([(ch[i], ch[i + 1]) for i in range(0, len(ch) - 1, 2) if ch[i] < ch[i + 1]])
    return res


# ---------------------------------------------------------------- PNG encoding
def png(width: int, height: int, rows, bit_depth: int = 8, color_type: int = 0) -> bytes:
    """rows: bytes per row, already packed for the bit depth (filter type 0 is added here)."""
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def bilevel_png(runs, width, crop=None, scale=1):
    """PNG from black runs. crop = (x, y, w, h) in image pixels; scale = integer reduction factor (box filter to gray)."""
    x0, y0, w, h = crop or (0, 0, width, len(runs))
    x0, y0 = max(0, x0), max(0, y0)
    w, h = min(w, width - x0), min(h, len(runs) - y0)
    if w <= 0 or h <= 0:
        raise ValueError("crop is outside the image")

    def row_bits(r):
        line = bytearray(w)
        for s, e in r:
            s, e = max(s, x0) - x0, min(e, x0 + w) - x0
            if s < e:
                line[s:e] = b"\x01" * (e - s)
        return line
    if scale <= 1:
        packed = []
        for y in range(y0, y0 + h):
            line = row_bits(runs[y])
            # 1-bit gray: 1 = white; pack 8 pixels per byte
            pad = line + bytearray((-w) % 8)
            packed.append(bytes(sum((1 - pad[i + j]) << (7 - j) for j in range(8)) for i in range(0, len(pad), 8)))
        return png(w, h, packed, bit_depth=1)
    k = int(scale)
    ow, oh = w // k, h // k
    out = []
    for oy in range(oh):
        acc = [0] * ow
        for y in range(y0 + oy * k, y0 + oy * k + k):
            line = row_bits(runs[y])
            for ox in range(ow):
                acc[ox] += sum(line[ox * k:ox * k + k])
        out.append(bytes(255 - (255 * a) // (k * k) for a in acc))
    return png(ow, oh, out)


# ---------------------------------------------------------------- images
def image_info(head: bytes):
    filt = re.search(rb'/Filter\s*(\[[^\]]*\]|/\w+)', head)
    filters = re.findall(rb'/(\w+)', filt.group(1)) if filt else []
    return {"width": _int(head, b"Width"), "height": _int(head, b"Height"), "bpc": _int(head, b"BitsPerComponent", 1),
            "filters": [f.decode() for f in filters]}


def extract(pdf_path, page, image=1, crop=None, scale=1):
    """PNG bytes for image number `image` (1-based, resource order) on PDF page index `page`."""
    pdf = Pdf(Path(pdf_path).read_bytes())
    imgs = pdf.page_images(page)
    if not 1 <= image <= len(imgs):
        raise ValueError(f"page {page} has {len(imgs)} image(s); asked for image {image}")
    _, head, data = imgs[image - 1]
    info = image_info(head)
    w, h = info["width"], info["height"]
    if info["filters"] == ["CCITTFaxDecode"]:
        parms = re.search(rb'/DecodeParms\s*(<<.*?>>|\d+\s+\d+\s+R)', head, re.S)
        p = pdf.deref(parms.group(1)) if parms else b""
        if _int(p, b"K", 0) >= 0:
            raise ValueError("only CCITT Group 4 (K < 0) is supported")
        w = _int(p, b"Columns", 1728) if w is None else w
        runs = g4_decode(data, w, h, byte_align=bool(re.search(rb'/EncodedByteAlign\s+true', p)))
        if re.search(rb'/BlackIs1\s+true', p):
            pass                                  # BlackIs1 true: 1 bits are black, which is what the runs already mean
        if re.search(rb'/Decode\s*\[\s*1\s+0\s*\]', head):
            runs = [_invert(r, w) for r in runs]
        return bilevel_png(runs, w, crop, scale)
    raise ValueError(f"unsupported image filter {info['filters']}")


def _invert(r, w):
    edges = [0] + [x for s, e in r for x in (s, e)] + [w]
    return [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2) if edges[i] < edges[i + 1]]


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    pdf_path, page = argv[1], int(argv[2])
    if len(argv) > 3 and argv[3] == "--list":
        pdf = Pdf(Path(pdf_path).read_bytes())
        for i, (n, head, data) in enumerate(pdf.page_images(page), 1):
            info = image_info(head)
            print(i, f"obj {n}", f"{info['width']}x{info['height']}", info["bpc"], ",".join(info["filters"]), len(data))
        return 0
    out = Path(argv[3])
    opts = dict(zip(argv[4::2], argv[5::2]))
    crop = tuple(int(v) for v in opts["--crop"].split(",")) if "--crop" in opts else None
    out.write_bytes(extract(pdf_path, page, int(opts.get("--image", 1)), crop, int(opts.get("--scale", 1))))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
