"""한 요소에 크기가 다른 그림을 섞을 때의 위치와 잘림, 작은 그림이 반복되는지 보는 시험용 페이스."""
import os
from datetime import datetime
from PIL import Image, ImageDraw
from drawkit import CYAN, H, PINK, W, WHITE, glyph
from q69face import SAMPLE, Face, make, render

HERE = os.path.dirname(os.path.abspath(__file__))
img = {"bg": Image.new("RGBA", (W, H), (3, 10, 56, 255))}
big = Image.new("RGBA", (150, 110), (0, 0, 0, 0))
ImageDraw.Draw(big).rectangle((0, 0, 149, 109), None, CYAN + (255,), 4)
img["big"], img["small"] = big, Image.new("RGBA", (34, 34), PINK + (255,))
wide = Image.new("RGBA", (120, 50), (30, 150, 70, 255))
wide.alpha_composite(glyph("ABCD", 34, WHITE, 110, 44), (5, 3))
img["wide"], img["tiny"] = wide, Image.new("RGBA", (30, 30), (30, 150, 70, 255))
for p, x in (("s", 40), ("g", 80)):
    for n in range(10):
        im = Image.new("RGBA", (172, 80), (0, 0, 0, 0))
        im.alpha_composite(glyph(str(n), 60, WHITE, 44, 56), (x, 16))
        im.putpixel((n, 0), (1, 1, 1 + (p == "g"), 255))
        img[f"{p}{n}"] = im
seq = lambda p: [f"{p}{n}" for n in range(10)]
elements = [("imgDialMainBg", ["bg"], 0, 0), ("imgDialPreview", ["preview"], 24, 36),
            ("imgDialSecNumG", ["big", "small"] * 5, 11, 10), ("imgDialHourNumG", ["tiny"] + ["wide"] * 9, 26, 145),
            ("imgDialMinNumS", seq("s"), 0, 232), ("imgDialMinNumG", seq("g"), 0, 232)]
stamp = datetime.now().strftime("%Y/%m/%d %H:%M:%S")
img["preview"] = Image.new("RGBA", (124, 222), (0, 0, 0, 255))
at = lambda s: {**SAMPLE, "SecNumG": s, "HourNumG": 6}
shot = render(make(89, "Size Test", img, elements, stamp), at(1))
img["preview"] = shot.resize((124, 222), Image.LANCZOS)
raw = make(89, "Size Test", img, elements, stamp).build()
c = Face(raw)
assert c.build() == raw
open(os.path.join(HERE, "size-test.bin"), "wb").write(raw)
two = Image.new("RGB", (W * 4 + 20, H * 2), (60, 60, 60))
for i in (0, 1):
    two.paste(render(c, at(i)).convert("RGB").resize((W * 2, H * 2)), (i * (W * 2 + 20), 0))
two.save(os.path.join(HERE, "size-test.png"))
print(len(raw))
