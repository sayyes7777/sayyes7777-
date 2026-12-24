#!/usr/bin/env python3
"""
Capacitor가 생성한 android/ 프로젝트를 Play 스토어 제출용으로 패치합니다.

  1) android/variables.gradle  — compileSdkVersion / targetSdkVersion 을 36 (Android 16)으로 고정
  2) res/values/strings.xml    — 앱 이름·패키지 문자열을 capacitor.config.json 값으로 반영
  3) app/build.gradle          — namespace/applicationId·버전 이름 반영,
                                 android/keystore.properties 가 있으면 릴리스 서명 설정 자동 적용
                                 (없으면 unsigned AAB가 만들어짐)

사용: python3 .github/scripts/patch_android.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANDROID_DIR = ROOT / "android"
SDK_VERSION = 36


def fail(msg: str) -> None:
    print(f"[patch_android] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def xml_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def patch_variables_gradle() -> None:
    path = ANDROID_DIR / "variables.gradle"
    if not path.exists():
        fail(f"{path} 가 없습니다. 먼저 npx cap add android 를 실행하세요.")
    s = path.read_text(encoding="utf-8")
    for key in ("compileSdkVersion", "targetSdkVersion"):
        new_s, n = re.subn(rf"({key}\s*=\s*)\d+", rf"\g<1>{SDK_VERSION}", s)
        if n == 0:
            new_s = s.replace("ext {", f"ext {{\n    {key} = {SDK_VERSION}", 1)
        s = new_s
    path.write_text(s, encoding="utf-8")
    for line in s.splitlines():
        if any(k in line for k in ("compileSdkVersion", "targetSdkVersion", "minSdkVersion")):
            print("  variables.gradle:", line.strip())


def patch_strings_xml(app_name: str, app_id: str) -> None:
    path = ANDROID_DIR / "app/src/main/res/values/strings.xml"
    if not path.exists():
        fail(f"{path} 가 없습니다.")
    s = path.read_text(encoding="utf-8")
    values = {
        "app_name": app_name,
        "title_activity_main": app_name,
        "package_name": app_id,
        "custom_url_scheme": app_id,
    }
    for key, val in values.items():
        pattern = rf'(<string\s+name="{key}">).*?(</string>)'
        s, n = re.subn(pattern, lambda m, v=val: m.group(1) + xml_escape(v) + m.group(2), s)
        if n == 0:
            s = s.replace("</resources>", f'    <string name="{key}">{xml_escape(val)}</string>\n</resources>')
    path.write_text(s, encoding="utf-8")
    print(f"  strings.xml: app_name={app_name!r}, package_name={app_id!r}")


def patch_app_build_gradle(app_id: str, version_name: str, version_code: int) -> bool:
    path = ANDROID_DIR / "app/build.gradle"
    if not path.exists():
        fail(f"{path} 가 없습니다.")
    s = path.read_text(encoding="utf-8")

    # namespace / applicationId
    s, n_ns = re.subn(r'(namespace\s*=?\s*")[^"]*(")', rf'\g<1>{app_id}\g<2>', s)
    s, n_id = re.subn(r'(applicationId\s+")[^"]*(")', rf'\g<1>{app_id}\g<2>', s)
    if n_ns == 0 or n_id == 0:
        fail("app/build.gradle 에서 namespace/applicationId 를 찾지 못했습니다.")

    # 버전
    s, n_vn = re.subn(r'(versionName\s+")[^"]*(")', rf'\g<1>{version_name}\g<2>', s)
    s, n_vc = re.subn(r"(versionCode\s+)\d+", rf"\g<1>{version_code}", s)
    if n_vn == 0 or n_vc == 0:
        print("  app/build.gradle: versionName/versionCode 패턴을 찾지 못해 건너뜀 (템플릿 기본값 유지)")

    # 릴리스 서명 설정 (keystore.properties 가 있을 때만 실제 서명)
    if "keystorePropertiesFile" not in s:
        signing_defs = (
            "// 릴리스 서명: android/keystore.properties 가 있을 때만 적용됩니다.\n"
            "def keystorePropertiesFile = rootProject.file(\"keystore.properties\")\n"
            "def keystoreProperties = new Properties()\n"
            "if (keystorePropertiesFile.exists()) {\n"
            "    keystoreProperties.load(new FileInputStream(keystorePropertiesFile))\n"
            "}\n\n"
        )
        m_apply = re.search(r"^apply\s+plugin:[^\n]*\n", s, flags=re.MULTILINE)
        insert_at = m_apply.end() if m_apply else 0
        s = s[:insert_at] + "\n" + signing_defs + s[insert_at:]

        m = re.search(r"^android\s*\{", s, flags=re.MULTILINE)
        if not m:
            fail("app/build.gradle 에서 android { 블록을 찾지 못했습니다.")
        signing_configs = (
            "android {\n"
            "    signingConfigs {\n"
            "        release {\n"
            "            if (keystorePropertiesFile.exists()) {\n"
            "                storeFile rootProject.file(keystoreProperties['storeFile'])\n"
            "                storePassword keystoreProperties['storePassword']\n"
            "                keyAlias keystoreProperties['keyAlias']\n"
            "                keyPassword keystoreProperties['keyPassword']\n"
            "            }\n"
            "        }\n"
            "    }\n"
        )
        s = s[: m.start()] + s[m.start():].replace("android {", signing_configs, 1)

        m = re.search(r"(buildTypes\s*\{\s*\n\s*release\s*\{\n)", s)
        if not m:
            fail("app/build.gradle 에서 buildTypes { release { 블록을 찾지 못했습니다.")
        s = (
            s[: m.end()]
            + "            if (keystorePropertiesFile.exists()) {\n"
            + "                signingConfig signingConfigs.release\n"
            + "            }\n"
            + s[m.end():]
        )

    path.write_text(s, encoding="utf-8")
    print(f"  app/build.gradle: applicationId={app_id}, versionName={version_name}, versionCode={version_code}")
    return (ANDROID_DIR / "keystore.properties").exists()


def main() -> None:
    config = json.loads((ROOT / "capacitor.config.json").read_text(encoding="utf-8"))
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    app_id = config["appId"]
    app_name = config["appName"]
    version_name = pkg.get("version", "1.0.0")
    try:
        version_code = int(os.environ.get("APP_VERSION_CODE", "1"))
    except ValueError:
        fail("APP_VERSION_CODE 는 정수여야 합니다.")

    print("[patch_android] Android 프로젝트 패치 시작")
    patch_variables_gradle()
    patch_strings_xml(app_name, app_id)
    signed = patch_app_build_gradle(app_id, version_name, version_code)

    # 최종 확인
    gradle = (ANDROID_DIR / "variables.gradle").read_text(encoding="utf-8")
    for key in ("compileSdkVersion", "targetSdkVersion"):
        if not re.search(rf"{key}\s*=\s*{SDK_VERSION}\b", gradle):
            fail(f"variables.gradle 의 {key} 가 {SDK_VERSION} 으로 설정되지 않았습니다.")
    print(f"[patch_android] 완료 — SDK {SDK_VERSION}, 릴리스 서명: {'적용(서명된 AAB 생성)' if signed else '없음(unsigned AAB 생성)'}")


if __name__ == "__main__":
    main()
