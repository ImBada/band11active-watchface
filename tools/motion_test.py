"""밴드가 어떤 움직임을 할 수 있는지 보는 시험용 페이스.
위의 고리와 아래 작은 고리: 초침 요소(imgDialSec) 두 개. 부드럽게 도는지, 1초씩 끊기는지, 둘 다 도는지 본다.
A B: 같은 이름의 요소(imgDialHourNumS)를 두 번 넣었을 때 둘 다 보이는지 본다.   C D: imgDialSecNumG 두 번, 1초마다 깜빡인다."""
import math, os
from datetime import datetime
from PIL import Image, ImageDraw
from drawkit import CYAN, H, PINK, S, W, WHITE, glyph
from q69face import SAMPLE, Face, make, render

HERE = os.path.dirname(os.path.abspath(__file__))
GREEN = (120, 250, 90)


def ring(r):
    n = 2 * r + 1
    im = Image.new("RGBA", (n * S, n * S), CYAN + (0,))
    d = ImageDraw.Draw(im)
    c = n * S / 2
    d.ellipse((S, S, n * S - S, n * S - S), None, CYAN + (255,), 3 * S)
    for i in range(12):
        a = i * math.pi / 6
        d.line([(c + math.sin(a) * k * S, c - math.cos(a) * k * S) for k in (r * 0.78, r - 2)], WHITE + (255,), 3 * S)
    d.polygon([(c, 3 * S), (c - r * 0.18 * S, r * 0.5 * S), (c + r * 0.18 * S, r * 0.5 * S)], PINK + (255,))
    return im.resize((n, n), Image.LANCZOS)


img = {"bg": Image.new("RGBA", (W, H), (3, 10, 56, 255)), "ring": ring(60), "small": ring(26), "off": Image.new("RGBA", (36, 40), (0, 0, 0, 0))}
for t, c in (("A", GREEN), ("B", GREEN), ("C", CYAN), ("D", CYAN)):
    img[t] = glyph(t, 40, c, 36, 40)
for n in range(10):
    img[f"n{n}"] = glyph(str(n), 34, WHITE, 24, 36)
num = [f"n{n}" for n in range(10)]
elements = [("imgDialMainBg", ["bg"], 0, 0), ("imgDialPreview", ["preview"], 24, 36),
            ("imgDialSec", ["ring"], 26, 4), ("imgDialSec", ["small"], 59, 256),
            ("imgDialHourNumS", ["A"] * 10, 6, 140), ("imgDialHourNumS", ["B"] * 10, 46, 140),
            ("imgDialSecNumG", ["C", "off"] * 5, 88, 140), ("imgDialSecNumG", ["D", "off"] * 5, 130, 140),
            ("imgDialMinNumS", num, 54, 198), ("imgDialMinNumG", num, 84, 198)]


def build(stamp):
    f = make(91, "Motion Test", img, elements, stamp)
    for r, p in zip([r for r in f.recs if r.title == "imgDialSec"], (60, 26)):
        r.set_pivot(p, p)
    return f


stamp = datetime.now().strftime("%Y/%m/%d %H:%M:%S")
img["preview"] = Image.new("RGBA", (124, 222), (0, 0, 0, 255))
shot = render(build(stamp), {**SAMPLE, "Sec": 40})
img["preview"] = shot.resize((124, 222), Image.LANCZOS)
raw = build(stamp).build()
assert Face(raw).build() == raw
open(os.path.join(HERE, "motion-test.bin"), "wb").write(raw)
shot.resize((W * 2, H * 2), Image.LANCZOS).save(os.path.join(HERE, "motion-test.png"))
print("motion-test.bin", len(raw))
