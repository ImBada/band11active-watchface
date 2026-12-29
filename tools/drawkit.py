"""기울어진 숫자와 글자를 그리고 사진의 색을 줄이는 함수.
글꼴은 macOS의 Avenir Next Condensed Heavy. 다른 글꼴을 쓰려면 환경 변수 WATCHFACE_FONT에 글꼴 파일 경로를 넣는다."""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H, S = 172, 320, 4
WHITE, CYAN, PINK = (255, 255, 255), (92, 226, 255), (255, 84, 150)
SLANT = 0.2                                            # 글자가 기우는 정도


def font(size):
    if os.environ.get("WATCHFACE_FONT"):
        return ImageFont.truetype(os.environ["WATCHFACE_FONT"], size)
    path = "/System/Library/Fonts/Avenir Next Condensed.ttc"
    if not os.path.exists(path):
        raise SystemExit("WATCHFACE_FONT 환경 변수에 글꼴 파일 경로를 넣어 주세요")
    for i in range(20):
        f = ImageFont.truetype(path, size, index=i)
        if f.getname()[1] == "Heavy":
            return f
    raise SystemExit("Avenir Next Condensed Heavy 글꼴이 없습니다")


def shear(im):
    """아래쪽을 기준으로 위를 오른쪽으로 기울인다."""
    return im.transform(im.size, Image.AFFINE, (1, SLANT, -SLANT * im.height, 0, 1, 0), Image.BICUBIC)


def glyph(text, size, color, w, h, shadow=None, dx=0, squeeze=1.0):
    f = font(size * S)
    a = Image.new("L", (w * S, h * S), 0)
    ref = f.getbbox("0")
    tw = f.getlength(text)
    t = Image.new("L", (int(tw) + 8, h * S), 0)
    ImageDraw.Draw(t).text((4, (h * S - ref[3] - ref[1]) / 2), text, 255, font=f)
    if squeeze != 1.0:
        t = t.resize((int(t.width * squeeze), t.height), Image.LANCZOS)
    a.paste(t, (int((w * S - t.width - SLANT * h * S) / 2), 0))
    a = shear(a)
    out = Image.new("RGBA", a.size, color + (0,))
    if shadow:
        sh = ImageChops.offset(a, dx * S, dx * S)
        ImageDraw.Draw(sh).rectangle((0, 0, dx * S - 1, h * S), 0)
        ImageDraw.Draw(sh).rectangle((0, 0, w * S, dx * S - 1), 0)
        base = Image.new("RGBA", a.size, shadow + (0,))
        base.putalpha(sh)
        out = base
    top = Image.new("RGBA", a.size, color + (0,))
    top.putalpha(a)
    out = Image.alpha_composite(out, top).resize((w, h), Image.LANCZOS)
    r, g, b, al = out.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: 0 if v < 8 else 255 if v > 247 else v // 16 * 16)))


def flatten(im):
    """배경을 255색으로 줄인다. 색 계단이 보이지 않게 점을 섞는다."""
    im = im.convert("RGB")
    pal = im.quantize(250, method=Image.Quantize.MEDIANCUT, kmeans=3)
    return im.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG).convert("RGBA")
