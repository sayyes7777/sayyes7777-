# 📦 로또 6/45 실사 추첨기 — Google Play 업로드용 안드로이드 앱 패키지

`mini-apps/lotto-645/index.html`(Pickle 미니앱)을 **Pickle 없이도 독립 실행되는 웹앱 + 안드로이드 앱**으로 정리한 프로젝트입니다.
웹/PWA 소스(`www/`)와 **Capacitor 8.7.2 + Android 16(API 36)** 빌드 설정, GitHub Actions 자동 빌드·배포 워크플로가 들어 있습니다.

- 앱 ID(패키지명): `com.taehyung.lotto645` (최초 업로드 후에는 변경 불가 — 바꾸려면 **첫 업로드 전에** `capacitor.config.json`의 `appId`를 고치세요)
- 앱 이름: `로또 6/45 실사 추첨기`
- 버전: `1.0.0` (versionCode 1) · 최소 지원: Android 7.0(API 24) 이상 · target/compile SDK **36**
- 문의 이메일: **`sayyes77777@gmail.com`** (개인정보처리방침에 이미 반영 완료)

---

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `www/index.html` | 독립 실행형 앱 본체 — 실사 유리 돔 물리 엔진·3D 공 45개·LIVE 레일·다음 회차/카운트다운·KST 시계·저장 기능 유지. Pickle 전용 요소 제거, localStorage 저장, PWA 메타·Service Worker 등록 포함 |
| `www/manifest.json` | PWA 매니페스트 (앱명·standalone·portrait·아이콘 any/maskable) |
| `www/sw.js` | 오프라인 캐시 Service Worker (캐시 우선 + 백그라운드 갱신, 이전 캐시 자동 삭제) |
| `www/privacy.html` | 개인정보처리방침 (GitHub Pages에 `…/privacy.html`로 공개 → Play Console 제출 URL) |
| `www/icon-192.png`, `www/icon-512.png` | 앱 아이콘 (기존 `downloads/play-store-lotto/`에서 복사) |
| `www/.nojekyll` | GitHub Pages Jekyll 처리 생략용 빈 파일 |
| `capacitor.config.json` | Capacitor 설정 (`appId`, `appName`, `webDir: "www"`) |
| `package.json` | `@capacitor/core`·`@capacitor/cli`·`@capacitor/android` 8.7.2, `@capacitor/assets` 4.0.0, `build`/`sync` 스크립트 |
| `assets/` | Android 앱 아이콘·스플래시 원본 (icon-only·icon-foreground·icon-background·splash·splash-dark) |
| `scripts/verify-www.js` | `npm run build` — 필수 파일·JSON·Pickle 문자열 0건·sw.js 참조 확인 |
| `.github/workflows/build-android.yml` | APK(디버그) + AAB(릴리스) 자동 빌드 → Actions Artifacts 업로드 |
| `.github/workflows/pages.yml` | `www/` 폴더를 GitHub Pages로 자동 배포 |
| `.github/scripts/patch_android.py` | SDK 36 고정·앱 이름/버전 반영·키스토어 시크릿 자동 서명 패치 |

---

## 1. GitHub에 올리면 자동으로 만들어지는 것

이 폴더를 **GitHub 저장소 루트**에 그대로 올리면(`.github/` 숨김 폴더 포함!) 두 워크플로가 자동으로 돕니다.

| 자동 생성 결과물 | 어디에서 확인하나 | 용도 |
|---|---|---|
| **개인정보처리방침 URL**<br>`https://sayyes7777.github.io/sayyes7777-/privacy.html` | `Deploy PWA & Privacy Policy to GitHub Pages` 성공 후 | Play Console → 앱 콘텐츠 → 개인정보처리방침 URL에 입력 |
| **PWA URL**<br>`https://sayyes7777.github.io/sayyes7777-/` | 위와 같은 Pages 배포 주소 | 브라우저에서 바로 실행·홈 화면 설치·**PWABuilder(TWA)** 패키징 입력용 |
| **테스트용 APK**<br>`lotto645-debug-apk` | `Build Android App (APK + AAB)` 실행 화면 맨 아래 **Artifacts** | 안드로이드 폰에 직접 설치해 동작 확인 |
| **스토어 제출용 AAB**<br>`lotto645-release-aab` | 같은 화면 **Artifacts** | Play Console → 프로덕션(또는 비공개 테스트) → 새 버전 만들기 업로드 |

### 업로드·설정 순서 (처음 한 번)

1. GitHub에 새 저장소를 만듭니다. 예: `lotto-645-app` (공개 저장소 권장 — 무료 개인 계정에서 Pages 사용)
2. 이 폴더를 올립니다. **웹 화면의 Add file → Upload files**는 `.github` 같은 숨김 폴더가 빠질 수 있으니, git 명령이 가능하면 아래처럼 올리세요.
   ```bash
   cd lotto-645-playstore-app
   git init -b main
   git add -A
   git commit -m "로또 6/45 실사 추첨기 Play 스토어 앱 패키지"
   git remote add origin https://github.com/sayyes7777/sayyes7777-.git
   git push -u origin main
   ```
   웹 업로드를 했다면 저장소에 `.github/workflows/build-android.yml`과 `.github/workflows/pages.yml`이 **실제로 들어갔는지** 꼭 확인하세요. 빠졌다면 Add file → Create new file로 경로를 직접 입력해 만듭니다.
3. 저장소 → **Settings → Pages → Build and deployment → Source**를 **GitHub Actions**로 한 번만 바꿉니다.
   (이 값이 아니면 Pages 워크플로가 "Pages is not enabled"로 실패합니다. 바꾼 뒤 실패한 실행은 Re-run.)
4. **Actions** 탭에서 `Build Android App (APK + AAB)`와 `Deploy PWA & Privacy Policy to GitHub Pages` 두 실행이 초록불이 되는지 확인합니다.
   - 첫 빌드는 Gradle·SDK를 내려받느라 10~20분 걸릴 수 있습니다.
5. Pages 주소가 만들어지면 브라우저에서 `…/privacy.html`(이메일 표시 확인)과 `…/`(앱 화면·LIVE 카운트다운·공 추첨 동작 확인)를 엽니다.
   - 스마트폰 크롬에서 앱 주소 → 메뉴 → **홈 화면에 추가**로 PWA 설치도 확인할 수 있습니다.

> **저장소 이름과 URL**: 주소는 `https://sayyes7777.github.io/sayyes7777-/` 형식입니다. 저장소 이름을 바꾸면 URL도 바뀌므로 Play Console에 입력한 개인정보처리방침 URL도 함께 바꿔야 합니다.

---

## 2. 문의 이메일 — 교체 **완료** (`sayyes77777@gmail.com`)

태형님이 확정하신 **`sayyes77777@gmail.com`**으로 이미 반영되어 있어, 이메일 작업을 따로 하실 필요는 없습니다.

| 파일 | 반영 내용 |
|---|---|
| `www/privacy.html` | 상단 메타의 문의(257행)·하단 문의처(373행) **2곳**을 `sayyes77777@gmail.com` 텍스트 + `mailto:sayyes77777@gmail.com` 링크로 교체. 11행 안내 주석도 정리. `&lt;CONTACT_EMAIL&gt;` 잔여 **0건** |
| `downloads/play-store-lotto/03_개인정보처리방침.html` | 같은 방식으로 2곳 교체 + `mailto:` 링크 + 링크 스타일 추가 (키트 원본과 동일 내용 유지) |
| `downloads/play-store-lotto/03_개인정보처리방침.md` | 문의 이메일 `sayyes77777@gmail.com` 반영, 사용 안내 문구 갱신 |
| `downloads/play-store-lotto/02_스토어_등록_문안.md` | 스토어 연락처 이메일·앱 설명 하단 "문의" 이메일 반영 |
| `downloads/play-store-lotto/README.md`, `01_가입_및_출시_가이드.md` | "이메일 반영 완료"로 안내 갱신 |

**나중에 이메일을 바꿀 때만** (텍스트와 `mailto:`가 한 번에 바뀝니다):
```bash
sed -i 's/sayyes77777@gmail.com/새주소@example.com/g' www/privacy.html
# macOS: sed -i '' 's/sayyes77777@gmail.com/새주소@example.com/g' www/privacy.html
```
GitHub에 다시 push하면 Pages의 개인정보처리방침이 새 주소로 갱신됩니다.

---

## 3. GitHub Secrets — 릴리스 서명키 등록 (Play 업로드에 **필수**)

키스토어 시크릿이 없으면 워크플로는 **unsigned AAB**를 만들고 그대로 성공 표시를 냅니다.
unsigned AAB는 Play Console이 거부하므로, **Play에 올리기 전에** 아래 4개 시크릿을 등록하세요. (APK 디버그 빌드는 시크릿 없이도 나옵니다.)

### 3-1. 서명키 생성 (`keytool`, JDK 21 필요)

```bash
keytool -genkeypair -v -keystore lotto645-release.keystore -alias lotto645 -keyalg RSA -keysize 2048 -validity 10000
```

- 이름·조직·지역은 아무 값이나 입력해도 되고, 비밀번호는 잘 기억해 두세요.
- `-alias` 값(`lotto645`)이 아래 `KEY_ALIAS`가 됩니다.
- **`lotto645-release.keystore` 파일과 비밀번호는 절대 잃어버리지 말고, GitHub·채팅·PC 공용 폴더에 올리지 마세요.** 앱 업데이트는 같은 키로만 서명할 수 있습니다. (분실 시 새 앱으로 다시 등록해야 합니다.)
- 이미 PWABuilder에서 받은 `signing.keystore`가 있으면 그 키와 `signing-key-info.txt`의 별칭·비밀번호를 그대로 써도 됩니다.

### 3-2. 키스토어를 Base64 문자열로 변환

```bash
# macOS
base64 -i lotto645-release.keystore -o keystore.b64
# Linux
base64 -w0 lotto645-release.keystore > keystore.b64
# Windows PowerShell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("lotto645-release.keystore")) | Set-Content keystore.b64
```

### 3-3. GitHub 저장소 → Settings → Secrets and variables → Actions → New repository secret

| Secret 이름 | 값 |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | `keystore.b64` 파일의 내용 전체 (한 줄, 공백·줄바꿈 없이) |
| `KEYSTORE_PASSWORD` | 키스토어 비밀번호 |
| `KEY_ALIAS` | 키 별칭 (`lotto645`) |
| `KEY_PASSWORD` | 키 비밀번호 (keytool에서 키스토어와 같게 만들었다면 같은 값) |

- 비밀번호는 영문·숫자 위주로 정하세요. `=`, `\`, `:` 같은 특수문자가 있으면 설정 파일 해석이 깨질 수 있습니다.
- 등록 후 **Actions → Build Android App (APK + AAB) → Run workflow**(또는 아무 커밋이나 push)로 다시 빌드합니다. 실행 요약과 Artifacts 이름(`lotto645-release-aab`)에서 **"릴리스 서명: 적용됨"**을 확인하세요.
- 변환용 `keystore.b64`는 시크릿 등록 후 PC에서 삭제해도 됩니다.

---

## 4. Play Console 업로드 순서 요약

그래픽·문안·가이드는 기존 스토어 키트 `downloads/play-store-lotto/`를 그대로 사용합니다.

1. **가입·인증**: `downloads/play-store-lotto/01_가입_및_출시_가이드.md` §3~§4 — Play Console 가입($25 1회) → 신원 인증 → 기기 인증 → (개인 계정) **비공개 테스트 12명 × 14일** 준비.
2. **앱 만들기**: 앱 이름 `로또 6/45 실사 추첨기 - 번호 생성·저장`(02 문안 §1), 기본 언어 한국어, **앱**, **무료**, 패키지 이름 `com.taehyung.lotto645`.
3. **스토어 등록정보**:
   - 앱 아이콘 ← `downloads/play-store-lotto/icon_512.png`
   - 상점 추천 그래픽 ← `downloads/play-store-lotto/feature_graphic_1024x500.png`
   - 간단한 설명·자세한 설명 ← `downloads/play-store-lotto/02_스토어_등록_문안.md` (이미 `sayyes77777@gmail.com` 반영됨)
   - 스크린샷 2~8장 ← 실제 앱 화면 캡처 (방법: 01 가이드 §7-2 — Pages PWA 주소나 디버그 APK 설치 화면도 가능)
4. **앱 콘텐츠**:
   - 개인정보처리방침 URL ← `https://sayyes7777.github.io/sayyes7777-/privacy.html`
   - 데이터 보안 설문 ← 02 문안의 데이터 보안 답변(수집 없음·기기 내 저장만)
   - 콘텐츠 등급(IARC)·광고 없음·타깃층 설문 ← 01 가이드 §6·02 문안
   - 금지 문구("당첨 보장", "공식 동행복권" 등)가 앱·스토어 문안 어디에도 없는지 확인
5. **AAB 업로드**: 프로덕션(또는 비공개 테스트) → **새 버전 만들기** → GitHub Actions Artifacts의 **서명된** `app-release.aab` 업로드 → 출시 검토 제출.
   (Play 앱 서명에 동의하면 업로드 키로 서명된 AAB만 올리면 됩니다.)
6. **비공개 테스트 14일** 충족 → 프로덕션 액세스 신청 → 승인 → 출시.
7. **업데이트할 때마다**: `www/` 수정 → `package.json`의 `version` 올리고 → **Actions → Build Android App → Run workflow**의 `version_code`를 1씩 올려 실행(예: 2, 3…) → 새 AAB 업로드. (이미 올린 versionCode는 다시 쓸 수 없습니다.)

---

## 5. 자주 바꾸는 값

| 바꿀 것 | 위치 | 주의 |
|---|---|---|
| 앱 ID(패키지명) | `capacitor.config.json` → `appId` | **첫 Play 업로드 전에만** 바꿀 수 있습니다 |
| 앱 이름 | `capacitor.config.json` → `appName` | `patch_android.py`가 `strings.xml`에도 반영 |
| 버전 이름 | `package.json` → `version` | 예: `1.0.1` |
| 버전 코드 | Actions **Run workflow**의 `version_code` 입력 | 업로드마다 1씩 증가 |
| 앱 화면·문구 | `www/index.html` | 고친 뒤 커밋 → 앱은 다시 빌드해야 반영(네이티브는 번들), PWA는 Pages로 즉시 반영 |
| PWA 캐시 무효화 | `www/sw.js` → `CACHE_NAME`의 `v1`을 `v2`, `v3`… | PWA(브라우저) 캐시 강제 갱신용. 네이티브 앱은 SW를 등록하지 않음 |
| 문의 이메일 | `www/privacy.html` (2곳, `mailto:` 포함) | 위 2번 참고 |

---

## 6. 원본 미니앱에서 바꾼 점

원본 `mini-apps/lotto-645/index.html`의 물리 엔진·공 45개·LIVE 레일·회차/카운트다운·KST 시계·번호 선택/저장 로직은 그대로 살렸고, 스토어 제출을 위해 다음만 손봤습니다.

1. **Pickle 전용 요소 제거**
   - 하단 `prompt:…` 링크(당첨번호 채점 기능 추가 요청) → 필수 고지 문구 + `개인정보처리방침` 링크로 교체
     `재미용 시뮬레이션 · 실제 복권 구매 및 당첨금 지급과 무관 · 동행복권과 무관한 비공식 앱`
   - 헤더 이미지 `_platform/pictures/lottery-balls.png` → `./icon-192.png`
   - `<html data-wide>`(Pickle 플랫폼 속성) 제거, 타이틀 `로또 6/45 자동 생성기` → `로또 6/45 실사 추첨기`
2. **버튼 아이콘 인라인 SVG 추가** — 원본은 Pickle 플랫폼이 아이콘 심볼(`#glyph-*`)을 주입하는 구조여서 독립 실행하면 재생·새로고침·북마크·필터·휴지통 아이콘이 비어 보입니다. 6종을 HTML 안에 직접 정의해 오프라인에서도 보이게 했습니다.
3. **저장 영속성 강화** — `localStorage` 호출을 `Store` 래퍼로 통일(브라우저·Android WebView 영구 저장). 저장소가 막힌 환경에서는 세션 메모리로 자동 대체하고, 저장 공간 부족 등으로 저장에 실패하면 토스트로 알립니다. 저장한 번호 개별 삭제·전체 비우기·포함/제외 필터·게임 수 모두 동일하게 저장됩니다.
4. **PWA·모바일 대응** — `manifest.json`, `theme-color`, `viewport-fit=cover` + `env(safe-area-inset-*)` 상하좌우 여백, 아이콘 링크, Service Worker 등록(브라우저에서만; Capacitor 네이티브 앱에서는 앱 업데이트 후 옛 캐시가 남지 않도록 등록하지 않음).
5. **Android 자산** — `assets/`의 아이콘·스플래시 원본으로 `@capacitor/assets`가 앱 아이콘(적응형·원형 포함)과 스플래시를 생성합니다.

---

## 7. 로컬에서 직접 빌드하기 (선택 · 개발 도구가 있을 때)

필요: Node.js 22+, JDK 21, Android SDK(Platform 36·Build-Tools 36.0.0). GitHub Actions만 쓸 거라면 이 절은 필요 없습니다.

```bash
npm install
npx cap add android                       # android/ 프로젝트 생성 (CI는 매 실행마다 새로 만듦)
npm run assets:android                    # 아이콘·스플래시 생성
python3 .github/scripts/patch_android.py  # SDK 36·앱 이름·버전·서명 설정 패치
# 릴리스 서명: android/lotto645-release.keystore 와 android/keystore.properties 를 두면 자동 서명
cd android && ./gradlew assembleDebug      # android/app/build/outputs/apk/debug/app-debug.apk
./gradlew bundleRelease                    # android/app/build/outputs/bundle/release/app-release.aab
```

- GitHub Actions와 같은 환경을 그대로 재현한 스크립트입니다. `android/` 폴더는 `.gitignore`에 있으며 커밋하지 않습니다.
- `npm run build`(= `scripts/verify-www.js`)로 `www/` 자산·JSON·Pickle 문자열 잔여를 먼저 점검합니다.

---

## 8. 빌드가 막혔을 때 (FAQ)

| 증상 | 원인·해결 |
|---|---|
| Pages 실행이 "Pages is not enabled"로 실패 | Settings → Pages → Source를 **GitHub Actions**로 바꾼 뒤 Re-run |
| `.github`가 저장소에 없다 | 웹 업로드에서 숨김 폴더가 빠진 경우입니다. Create new file로 경로를 직접 입력해 두 워크플로와 `.github/scripts/patch_android.py`를 다시 올립니다 |
| Artifacts에 AAB는 있는데 "없음(unSigned)" | 시크릿 4개가 비어 있음. 3번 절의 시크릿을 등록하고 Run workflow |
| Play Console이 "서명되지 않은 번들" 오류 | unsigned AAB를 올린 경우. 시크릿 등록 후 다시 빌드한 서명된 AAB를 올립니다 |
| `sdkmanager` 실패·platform 36 없음 | 워크플로의 `Install Android SDK platform 36` 스텝 로그를 확인합니다. 라이선스는 스텝에서 자동 동의합니다 |
| 빌드 도중 Capacitor SDK 버전 경고 | Capacitor 8.7.2 템플릿은 compileSdk 36 기준입니다. `patch_android.py`가 36으로 고정합니다 |
| 앱은 열리는데 스토어 노출이 안 됨 | 개인 계정 비공개 테스트 12명×14일·프로덕션 액세스 신청을 마쳤는지 01 가이드 §4 확인 |
