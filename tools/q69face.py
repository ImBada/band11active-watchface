"""Xiaomi Smart Band 11 Active (miwear.watch.q69gl) watch face container: parse / build / render.

Layout (little endian), worked out from the official store files:
  0x00 magic CD AB 34 12 | 0x04 data start | 0x08 0x80 | 0x0C name[48] | 0x3C author[16] | 0x4C "ver-..."
  0x6C/0x88 payload length | 0x70 record count | 0x74 face id | 0x8C width,height (u16)
  0x100 records, 76 bytes each: crc16 (poly 0x1021, init 0) | offset | size | name[32] | info[32]
  info: +4 u16 index|type<<10  +6 flags  +8 x:10 y:10 w:10 align:2  +12 h:10 + flags  +16 index of the resArray
  record types: 0/3 = file or resArray (u16 frame index, 32 languages x n frames), 2 = image element, 1 = text label
  images: u32 N, N palette entries B,G,R,A, then one index byte per pixel; padded to 64 bytes
"""
import struct
from dataclasses import dataclass

MAGIC = b"\xcd\xab\x34\x12"
SCREEN = (172, 320)
HDR, REC, LANGS = 0x100, 76, 32


def _table():
    t = []
    for i in range(256):
        x = i << 8
        for _ in range(8):
            x = ((x << 1) ^ 0x1021 if x & 0x8000 else x << 1) & 0xFFFF
        t.append(x)
    return t


_T = _table()


def crc16(d):
    c = 0
    for b in d:
        c = ((c << 8) & 0xFFFF) ^ _T[(c >> 8) ^ b]
    return c


@dataclass
class Rec:
    name: bytes      # raw 32 bytes
    info: bytes      # raw 32 bytes
    data: bytes

    @property
    def title(self): return self.name.split(b"\0")[0].decode("latin1")
    @property
    def type(self): return struct.unpack_from("<H", self.info, 4)[0] >> 10
    @property
    def index(self): return struct.unpack_from("<H", self.info, 4)[0] & 0x3FF
    @property
    def box(self):
        a, h = struct.unpack_from("<II", self.info, 8)
        return a & 0x3FF, a >> 10 & 0x3FF, a >> 20 & 0x3FF, h & 0x3FF
    @property
    def pivot(self):                                    # hands: centre of rotation inside the box
        v, = struct.unpack_from("<I", self.info, 12)
        return v >> 11 & 0x3FF, v >> 21 & 0x3FF
    def set_pivot(self, px, py):
        b = bytearray(self.info)
        struct.pack_into("<I", b, 12, self.box[3] | 1 << 10 | px << 11 | py << 21)
        self.info = bytes(b)
    @property
    def align(self): return self.info[11] >> 6
    @property
    def res(self): return struct.unpack_from("<I", self.info, 16)[0]


class Face:
    def __init__(self, raw):
        if raw[:4] != MAGIC:
            raise ValueError("not a CDAB3412 watch face")
        self.header = raw[:HDR]
        start, count = struct.unpack_from("<I", raw, 4)[0], struct.unpack_from("<I", raw, 0x70)[0]
        self.trailer = raw[start + struct.unpack_from("<I", raw, 0x6C)[0]:]
        self.recs = []
        for i in range(count):
            o = HDR + REC * i
            crc, off, size = struct.unpack_from("<III", raw, o)
            data = raw[off:off + size]
            if len(data) != size or crc16(data) != crc:
                raise ValueError(f"record {i}: bad checksum")
            self.recs.append(Rec(raw[o + 12:o + 44], raw[o + 44:o + 76], data))

    def build(self):
        h = bytearray(self.header)
        start = -(-(HDR + REC * len(self.recs)) // 0x1000) * 0x1000
        table, body = bytearray(), bytearray()
        for r in self.recs:
            assert len(r.name) == 32 and len(r.info) == 32
            table += struct.pack("<III", crc16(r.data), start + len(body), len(r.data)) + r.name + r.info
            body += r.data
        struct.pack_into("<I", h, 4, start)
        struct.pack_into("<I", h, 0x6C, len(body))
        struct.pack_into("<I", h, 0x70, len(self.recs))
        struct.pack_into("<II", h, 0x84, start, len(body))
        return (bytes(h) + bytes(table)).ljust(start, b"\0") + bytes(body) + self.trailer


# ---------------------------------------------------------------- images / preview
def decode(data, w, h):
    from PIL import Image
    n, = struct.unpack_from("<I", data)
    if not 0 < n <= 256 or 4 + n * 4 + w * h > len(data):
        raise ValueError("not a palette image of this size")
    pal = [(data[i + 2], data[i + 1], data[i], data[i + 3]) for i in range(4, 4 + n * 4, 4)]
    im = Image.new("RGBA", (w, h))
    im.putdata([pal[i] for i in data[4 + n * 4:4 + n * 4 + w * h]])
    return im


def frames(face, rec, lang=0):
    """Record indexes of the images an image element cycles through."""
    arr = face.recs[rec.res]
    n = arr.info[7] >> 2
    return list(struct.unpack_from(f"<{n}H", arr.data, lang * n * 2))


SAMPLE = {"HourNumS": 1, "HourNumG": 0, "MinNumS": 0, "MinNumG": 8, "SecNumS": 3, "SecNumG": 6, "MonNumS": 1,
          "MonNumG": 2, "DayNumS": 2, "DayNumG": 9, "BatteryNumB": None, "BatteryNumS": 8, "BatteryNumG": 5,
          "BatteryPercent": 8, "BatteryIcon": 8, "StepNumW": None, "StepNumQ": 7, "StepNumB": 6, "StepNumS": 4,
          "StepNumG": 2, "HeartrateNumB": None, "HeartrateNumS": 7, "HeartrateNumG": 2, "KcalNumQ": None,
          "KcalNumB": 2, "KcalNumS": 4, "KcalNumG": 8, "Week": 2, "MonString": 11, "StepPercent": 7}


def render(face, sample=SAMPLE, lang=0):
    from PIL import Image
    out = Image.new("RGBA", SCREEN, (0, 0, 0, 255))
    for r in face.recs:
        if r.type != 2 or not r.title.startswith("imgDial") or r.title == "imgDialPreview":
            continue
        k = sample.get(r.title[7:], 0)
        if k is None:
            continue
        fr = frames(face, r, lang)
        x, y, _, _ = r.box
        w, h = face.recs[fr[0]].box[2:]                 # seen on the band: the element is as big as its first image, whatever the box says
        try:
            pic = face.recs[fr[min(k, len(fr) - 1)]]
            im = decode(pic.data, *pic.box[2:])
            if r.title in ("imgDialHour", "imgDialMin", "imgDialSec"):      # hand: k is the angle in degrees
                layer = Image.new("RGBA", SCREEN, (0, 0, 0, 0))
                layer.paste(im, (x, y))
                px, py = r.pivot
                out.alpha_composite(layer.rotate(-sample.get(r.title[7:], 0), Image.BICUBIC, center=(x + px, y + py)))
                continue
            if im.size != (w, h):                       # seen on the band: smaller images tile, bigger ones are cropped
                box = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                for ty in range(0, h, im.height):
                    for tx in range(0, w, im.width):
                        box.paste(im, (tx, ty))
                im = box
            out.alpha_composite(im, (x, y))
        except ValueError:
            pass
    return out


# ---------------------------------------------------------------- building a new face
def encode(im):
    from PIL import Image
    im = im.convert("RGBA")
    px = [(0, 0, 0, 0) if p[3] == 0 else p for p in im.getdata()]
    if len(set(px) | {(0, 0, 0, 0)}) > 256:
        q = im.quantize(colors=255, method=Image.Quantize.FASTOCTREE)
        pal = q.getpalette(rawmode="RGBA")
        px = [tuple(pal[i * 4:i * 4 + 4]) for i in q.getdata()]
        px = [(0, 0, 0, 0) if p[3] == 0 else p for p in px]
    pal = [(0, 0, 0, 0)] + sorted(set(px) - {(0, 0, 0, 0)})
    lut = {c: i for i, c in enumerate(pal)}
    raw = struct.pack("<I", len(pal)) + b"".join(bytes((b, g, r, a)) for r, g, b, a in pal) + bytes(lut[p] for p in px)
    return raw.ljust(-(-len(raw) // 64) * 64, b"\0")


def _name(s):
    return s.encode("ascii")[:31].ljust(32, b"\0")


def image_info(idx, w, h, size, off):
    return struct.pack("<IHHIIIIII", 0, idx | 2 << 10, 0x20, w << 20, h, 0x3FF, 25 | w << 10 | h << 21, size, off)


def array_info(idx, n):
    return struct.pack("<IHHQI12x", 0, idx | 3 << 10, n << 10, 0, 0x3FF)


def element_info(idx, x, y, w, h, res, flags=0x2E, align=2):
    return struct.pack("<IHHIII12x", 0, idx | 2 << 10, flags, x | y << 10 | w << 20 | align << 30, h, res)


def make(face_id, title, images, elements, stamp):
    """images: {name: PIL image}; elements: [(element name, [image names], x, y)] with imgDialMainBg first.
    An element may give {lang: [names], None: [names]} instead of a list for per-language images."""
    recs, order, off = [], sorted(images), 0
    for i, n in enumerate(order):
        d = encode(images[n])
        recs.append(Rec(_name(n + ".png"), image_info(i, *images[n].size, len(d), off), d))
        off += len(d)
    pos = {n: i for i, n in enumerate(order)}
    label = len(recs)
    text = title.encode("ascii")[:63].ljust(64, b"\0") * LANGS
    recs.append(Rec(_name("labelPreview_resArray"), struct.pack("<IHHQI12x", 0, label | 6 << 10, 0x20, 0, 0x3FF), text))
    arrays = {}
    for name, fr, *_ in elements:
        by = fr if isinstance(fr, dict) else {None: fr}
        key = tuple(tuple(by.get(l, by[None])) for l in range(LANGS))
        if key not in arrays:
            arrays[key] = len(recs)
            d = b"".join(struct.pack("<H", pos[n]) for lang in key for n in lang)
            recs.append(Rec(_name(key[0][0] + "_resArray"), array_info(len(recs), len(key[0])),
                            d.ljust(-(-len(d) // 64) * 64, b"\0")))
    recs.append(Rec(_name("labelPreview"), struct.pack("<IHHIIIIII", 0, len(recs) | 1 << 10, 0x22,
                                                        2 << 30 | 172 << 20, 320, label, 0xFFFFFF, 0xFFFFFFFF, 0x100), b""))
    for name, fr, x, y, *box in elements:               # optional 5th item: (w, h) of the box
        by = fr if isinstance(fr, dict) else {None: fr}
        key = tuple(tuple(by.get(l, by[None])) for l in range(LANGS))
        w, h = box[0] if box else images[key[0][0]].size
        # like the official faces, frames may differ in size; the box is the size of the first one
        assert x >= 0 and y >= 0 and x + w <= 172 and y + h <= 320, f"{name}: outside the screen"
        recs.append(Rec(_name(name), element_info(len(recs), x, y, w, h, arrays[key],
                                                  0x22 if name == "imgDialMainBg" else 0x2E), b""))
    h = bytearray(HDR)
    h[0:4] = MAGIC
    struct.pack_into("<I", h, 8, 0x80)
    h[0x0C:0x3C] = f"N69_id_{face_id}_{face_id:04X}_v1.bin".encode().ljust(48, b"\0")
    h[0x3C:0x4C] = b"custom".ljust(16, b"\0")
    ver = f"ver-{stamp}".encode().ljust(24, b"\0")
    h[0x4C:0x64] = ver
    struct.pack_into("<II", h, 0x64, 1, 0xFFFFFFFF)
    struct.pack_into("<IIII", h, 0x74, face_id, 0xFFFFFFFF, 0x2FFFF, 0x20)
    struct.pack_into("<HH", h, 0x8C, *SCREEN)
    f = Face.__new__(Face)
    f.header, f.recs, f.trailer = bytes(h), recs, (b"\xa5" * 4 + ver).ljust(0x80, b"\0")
    return f
