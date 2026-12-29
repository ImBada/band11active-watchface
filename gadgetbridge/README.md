# Gadgetbridge 패치

정식 Gadgetbridge는 11 액티브의 워치페이스 형식을 거부합니다(2026-12-28 기준). 이 패치를 넣어 빌드하면 설치할 수 있습니다. 빌드된 APK는 [릴리스](https://github.com/ImBada/band11active-watchface/releases/latest)에 있습니다.

| 파일 | 내용 |
|---|---|
| `band11active-watchface.patch` | 11 액티브 페이스 인식. 형식 버전, 범위, CRC를 검사하고 실행 코드가 든 파일과 다른 밴드용 파일은 거부 |
| `local.py` | 앱 이름을 "Gadgetbridge 11A"로, 앱 ID를 따로 바꿔 정식 앱과 함께 설치되게 함. 활동 기록 동기화와 사용자 정보 덮어쓰기를 막음 |

기준 커밋은 `d4ec5c970a0f1e335ff4f4ce307577e55742f8c7`입니다. 다른 버전에는 그대로 들어가지 않을 수 있습니다.

## 빌드

JDK 21(17은 안 됨), Android 플랫폼 37.2, build-tools 37.0.0이 필요합니다. 도구까지 새로 받으면 전체 6GB쯤 차지합니다. 이 저장소의 맨 위 폴더에서 실행합니다.

```bash
PATCH="$PWD/gadgetbridge"
git clone https://codeberg.org/Freeyourgadget/Gadgetbridge.git ../gadgetbridge-src
cd ../gadgetbridge-src
git checkout d4ec5c970a0f1e335ff4f4ce307577e55742f8c7
git apply "$PATCH/band11active-watchface.patch"
python3 "$PATCH/local.py" .

export JAVA_HOME=/path/to/jdk-21 ANDROID_HOME=/path/to/android-sdk
./gradlew :app:testMainlineDebugUnitTest --tests '*devices.xiaomi*' :app:assembleMainlineNopebble
adb install app/build/outputs/apk/mainline/nopebble/*.apk
```

- 앱은 내 컴퓨터의 디버그 키(`~/.android/debug.keystore`)로 서명됩니다. 나중에 앱을 업데이트하려면 **같은 키가 필요하니 보관해 두세요.** 키는 저장소에 올리지 마세요.
- 릴리스의 APK와 직접 빌드한 APK는 서명이 달라 서로 덮어쓰기 설치가 되지 않습니다.
- 샤오미 관련 테스트 372개에서 실패가 없었습니다(2개 건너뜀).
- 공식 파일로도 확인했습니다. 11 액티브용 일반 페이스 32개는 모두 인식했고, 9 액티브용 33개와 11 액티브의 사진형 3개는 모두 거부했습니다.

## 라이선스

이 폴더의 파일은 Gadgetbridge를 고친 것이라 원본과 같은 AGPL-3.0을 따릅니다.
