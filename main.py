"""news-image-20261206 entry: copy the bundled image to /output/entry.png.

The image sums up Sunday 6 December 2026 in one picture: the Fort Hood
firing-squad execution, the Pakistan Reko Diq mine attack, the Fujian
tunnel fire, and the Beijing summit. Standard library only; no network.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(OUT, "entry.png")

os.makedirs(OUT, exist_ok=True)
shutil.copyfile(SRC, DST)

# ---- picture refusals: the gate's limits, checked locally (reference only) ----
# The gate refuses a picture past 1 MiB or 1024x1024; this prints each limit
# entry.png is past to stderr so a local run shows it before submitting.

def _jpeg_size(data):
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h = (data[i + 5] << 8) | data[i + 6]
            w = (data[i + 7] << 8) | data[i + 8]
            return w, h
        seg = (data[i + 2] << 8) | data[i + 3]
        i += 2 + seg
    return None


def picture_refusals(path):
    out = []
    try:
        with open(path, "rb") as f:
            data = f.read(4 * 1024 * 1024)
    except OSError as exc:
        return ["picture: cannot read %s (%s)" % (path, exc)]
    size = os.path.getsize(path)
    if size > 1048576:
        out.append("picture cap: %d bytes > 1048576" % size)
    dims = None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        dims = ((data[16] << 24) | (data[17] << 16) | (data[18] << 8) | data[19],
                (data[20] << 24) | (data[21] << 16) | (data[22] << 8) | data[23])
    elif data[:2] == b"\xff\xd8":
        dims = _jpeg_size(data)
    if dims is None:
        out.append("picture: not a PNG or JPEG")
    elif dims[0] > 1024 or dims[1] > 1024:
        out.append("picture cap: %dx%d > 1024x1024" % dims)
    return out


for _line in picture_refusals(SRC):
    print(_line, file=sys.stderr)
