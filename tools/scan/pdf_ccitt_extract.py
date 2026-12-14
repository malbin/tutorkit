"""Extract CCITT G4 (fax-encoded) page images from a scanned PDF, in page order, as TIFFs.

Stdlib only. Usage: python3 -I pdf_ccitt_extract.py <pdf> <outdir> [1,2,30]
Prints the page count. Only handles scans whose page images are CCITTFaxDecode streams."""
import re, struct, sys, zlib
from pathlib import Path

pdf = Path(sys.argv[1]).read_bytes()
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
pages_wanted = {int(p) for p in sys.argv[3].split(",")} if len(sys.argv) > 3 else None

objs = {}
for m in re.finditer(rb'(\d+)\s+0\s+obj\b', pdf):
    objs[int(m.group(1))] = m.end()

def obj_body(n):
    start = objs[n]
    end = pdf.find(b'endobj', start)
    return pdf[start:end]

def stream_of(n):
    body = obj_body(n)
    i = body.find(b'stream')
    head = body[:i]
    lm = re.search(rb'/Length\s+(\d+)(\s+0\s+R)?', head)
    length = int(obj_body(int(lm.group(1))).strip()) if lm.group(2) else int(lm.group(1))
    s = objs[n] + i + len(b'stream')
    if pdf[s:s+2] == b'\r\n': s += 2
    elif pdf[s:s+1] in (b'\n', b'\r'): s += 1
    return head, pdf[s:s+length]

# page tree order
def kids(n):
    b = obj_body(n)
    if re.search(rb'/Type\s*/Pages', b):
        km = re.search(rb'/Kids\s*\[([^\]]*)\]', b)
        for k in re.findall(rb'(\d+)\s+0\s+R', km.group(1)):
            yield from kids(int(k))
    else:
        yield n

root = int(re.search(rb'/Root\s+(\d+)\s+0\s+R', pdf).group(1))
pages_root = int(re.search(rb'/Pages\s+(\d+)\s+0\s+R', obj_body(root)).group(1))
pages = list(kids(pages_root))
print("pages", len(pages))

def resolve_dict(b):
    m = re.match(rb'\s*(\d+)\s+0\s+R', b)
    return obj_body(int(m.group(1))) if m else b

def tiff(width, height, data, black_is_1):
    entries = [(256,4,1,width),(257,4,1,height),(258,3,1,1),(259,3,1,4),(262,3,1,0 if black_is_1 else 1),
               (273,4,1,0),(277,3,1,1),(278,4,1,height),(279,4,1,len(data))]
    hdr = b'II*\x00' + struct.pack('<I', 8)
    ifd_len = 2 + 12*len(entries) + 4
    data_off = 8 + ifd_len
    ifd = struct.pack('<H', len(entries))
    for tag, typ, cnt, val in entries:
        if tag == 273: val = data_off
        ifd += struct.pack('<HHI', tag, typ, cnt) + (struct.pack('<HH', val, 0) if typ == 3 else struct.pack('<I', val))
    ifd += struct.pack('<I', 0)
    return hdr + ifd + data

for idx, pn in enumerate(pages, 1):
    if pages_wanted and idx not in pages_wanted:
        continue
    pb = obj_body(pn)
    rm = re.search(rb'/Resources\s*(\d+\s+0\s+R|<<)', pb)
    res = obj_body(int(re.match(rb'(\d+)', rm.group(1)).group(1))) if rm.group(1) != b'<<' else pb[rm.start():]
    xm = re.search(rb'/XObject\s*(<<.*?>>|\d+\s+0\s+R)', res, re.S)
    xdict = resolve_dict(xm.group(1))
    best = None
    for ref in re.findall(rb'/\w+\s+(\d+)\s+0\s+R', xdict):
        head, data = stream_of(int(ref))
        if b'CCITTFaxDecode' in head:
            w = int(re.search(rb'/Width\s+(\d+)', head).group(1)); h = int(re.search(rb'/Height\s+(\d+)', head).group(1))
            if not best or w*h > best[0]*best[1]:
                best = (w, h, data, b'/BlackIs1 true' in head)
    if best:
        (out / f"p{idx:04d}.tif").write_bytes(tiff(*best))
print("done")
