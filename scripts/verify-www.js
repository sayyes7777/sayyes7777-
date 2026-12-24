#!/usr/bin/env node
/*
 * www/ 정적 자산이 그대로 배포·패키징 가능한 상태인지 확인합니다. (빌드 도구 없음 — 이 프로젝트의 "build" 단계)
 * 1) 필수 파일 존재  2) JSON 3종 파싱  3) Pickle 전용 문자열 잔여 0건  4) sw.js 캐시 목록 파일 존재
 */
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const www = path.join(root, 'www');

const required = ['index.html', 'manifest.json', 'sw.js', 'privacy.html', 'icon-192.png', 'icon-512.png'];
const missing = required.filter((f) => !fs.existsSync(path.join(www, f)));
if (missing.length) {
  console.error('[verify-www] 누락된 파일: ' + missing.join(', '));
  process.exit(1);
}

for (const rel of ['www/manifest.json', 'package.json', 'capacitor.config.json']) {
  try {
    JSON.parse(fs.readFileSync(path.join(root, rel), 'utf8'));
  } catch (err) {
    console.error('[verify-www] JSON 파싱 실패: ' + rel + ' — ' + err.message);
    process.exit(1);
  }
}

const html = fs.readFileSync(path.join(www, 'index.html'), 'utf8');
const forbidden = ['prompt:', '_platform/', 'pickle://'];
const found = forbidden.filter((s) => html.toLowerCase().includes(s.toLowerCase()));
if (found.length) {
  console.error('[verify-www] Pickle 전용 문자열이 남아 있음: ' + found.join(', '));
  process.exit(1);
}

const sw = fs.readFileSync(path.join(www, 'sw.js'), 'utf8');
const refs = [...sw.matchAll(/['"]\.\/([^'"]*)['"]/g)].map((m) => m[1]).filter(Boolean);
const swMissing = [...new Set(refs)].filter((rel) => !fs.existsSync(path.join(www, rel)));
if (swMissing.length) {
  console.error('[verify-www] sw.js가 참조하는 파일 없음: ' + swMissing.join(', '));
  process.exit(1);
}

console.log('[verify-www] OK — 필수 파일 ' + required.length + '개, JSON 3개, Pickle 문자열 0건, sw.js 참조 ' + new Set(refs).size + '개 확인');
