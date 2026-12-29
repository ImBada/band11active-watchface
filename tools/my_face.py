"""새 페이스의 출발점: 단색 배경에 시와 분만 있는 가장 작은 예제.  실행: python3 my_face.py"""
import os
from datetime import datetime
from PIL import Image
from drawkit import CYAN, WHITE, glyph
from q69face import Face, make, render

HERE = os.path.dirname(os.path.abspath(__file__))
FACE_ID, TITLE, NAME = 80, "My Face", "my_face"        # 번호와 이름은 페이스마다 다르게. 이름은 영문만

# 1. 그림: 이름 -> PIL 이미지. 한 장에 색은 255개까지
img = {"bg": Image.new("RGBA", (172, 320), (10, 12, 40, 255))}
for n in range(10):
    img[f"h{n}"] = glyph(str(n), 110, WHITE, 76, 90)     # 글자, 크기, 색, 칸 너비, 칸 높이
    img[f"m{n}"] = glyph(str(n), 110, CYAN, 76, 90)
hour, minute = [f"h{n}" for n in range(10)], [f"m{n}" for n in range(10)]

# 2. 요소: (이름, 그림 목록, x, y). 배경이 맨 앞이고 뒤에 적은 것이 위에 그려진다
elements = [
    ("imgDialMainBg", ["bg"], 0, 0),
    ("imgDialPreview", ["preview"], 24, 36),
    ("imgDialHourNumS", hour, 8, 60), ("imgDialHourNumG", hour, 84, 60),
    ("imgDialMinNumS", minute, 8, 165), ("imgDialMinNumG", minute, 84, 165),
]

# 3. 미리보기를 그려 넣고 파일로 저장
stamp = datetime.now().strftime("%Y/%m/%d %H:%M:%S")
img["preview"] = Image.new("RGBA", (124, 222), (0, 0, 0, 255))
shot = render(make(FACE_ID, TITLE, img, elements, stamp))
img["preview"] = shot.resize((124, 222), Image.LANCZOS)
raw = make(FACE_ID, TITLE, img, elements, stamp).build()
assert Face(raw).build() == raw                         # 다시 읽어 체크섬까지 확인
assert len(raw) <= 552_960, f"너무 큼: {len(raw)} bytes"
open(os.path.join(HERE, NAME + ".bin"), "wb").write(raw)
shot.resize((516, 960)).save(os.path.join(HERE, NAME + ".png"))
print(f"{NAME}.bin {len(raw)} bytes")
