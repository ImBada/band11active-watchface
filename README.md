# 샤오미 스마트밴드 11 액티브 워치페이스 도구

샤오미 스마트밴드 11 액티브(Xiaomi Smart Band 11 Active, `miwear.watch.q69gl`)용 워치페이스를 직접 만들어 넣기 위한 도구와 문서입니다. 파일 형식을 해독하고, 만든 페이스를 실제 밴드에 넣어 확인했습니다(2026년 12월).

> [!WARNING]
> - 비공식 프로젝트이며 샤오미, Gadgetbridge와 관련이 없습니다. 밴드가 고장 날 수 있으니 직접 책임질 수 있을 때만 쓰세요.
> - **11 액티브 전용입니다.** 밴드 9용 페이스를 9 액티브에 넣었다가 밴드가 먹통이 된 사례가 있습니다([Gadgetbridge #6968](https://codeberg.org/Freeyourgadget/Gadgetbridge/issues/6968)). 다른 밴드용 페이스를 넣거나, 여기서 만든 페이스를 다른 밴드에 넣지 마세요.

## 들어 있는 것

| 위치 | 내용 |
|---|---|
| [`tools/`](tools) | 페이스를 읽고, 만들고, 미리보기를 그리는 Python 도구와 예제 |
| [`docs/guide.md`](docs/guide.md) | 제작 가이드: 쓸 수 있는 요소, 밴드가 그리는 방식, 애니메이션 기법, 시행착오 |
| [`docs/install.md`](docs/install.md) | 밴드에 넣는 순서와 안 들어갈 때 볼 것 |
| [`docs/format.md`](docs/format.md) | 파일 형식 |
| [`gadgetbridge/`](gadgetbridge) | 11 액티브 페이스를 넣을 수 있게 하는 Gadgetbridge 패치와 빌드 방법 |

패치한 Gadgetbridge의 APK는 [릴리스](https://github.com/ImBada/band11active-watchface/releases/latest)에서 받을 수 있습니다. 완성된 워치페이스와 샤오미 공식 페이스 파일은 들어 있지 않습니다.

## 빠른 시작

<img src="docs/my_face.png" width="172" align="right" alt="예제 페이스 미리보기">

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd tools
python3 my_face.py
```

`my_face.bin`(밴드용)과 `my_face.png`(미리보기)가 생깁니다. `my_face.py`를 복사해서 그림과 위치를 바꾸면 새 페이스가 됩니다.

기본 글꼴은 macOS에 들어 있는 것을 씁니다. 다른 운영체제에서는 글꼴 파일을 지정하세요.

```bash
WATCHFACE_FONT=/path/to/font.ttf python3 my_face.py
```

밴드에 넣으려면 [패치한 Gadgetbridge](https://github.com/ImBada/band11active-watchface/releases/latest)가 필요합니다. 넣는 순서는 [install.md](docs/install.md)에 있습니다. 정식 Gadgetbridge는 이 형식을 거부합니다(2026-12-28 기준).

<br clear="right">

## 라이선스

[AGPL-3.0](LICENSE). `gadgetbridge/`의 패치는 AGPL-3.0인 [Gadgetbridge](https://codeberg.org/Freeyourgadget/Gadgetbridge)를 고친 것입니다.
