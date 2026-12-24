/*
 * 로또 6/45 실사 추첨기 — 오프라인 캐시용 Service Worker (PWA/웹 전용)
 * - 앱 셸은 캐시 우선(cache-first)으로 즉시 응답하고, 네트워크 응답이 오면 캐시를 조용히 갱신합니다(stale-while-revalidate).
 * - 새 버전을 배포하면 CACHE_NAME 버전을 올리세요. 설치 시 skipWaiting, 활성화 시 이전 캐시 삭제 + clients.claim으로
 *   업데이트가 사용자에게 안전하게 반영됩니다.
 * - Capacitor 네이티브 앱은 이 파일을 등록하지 않습니다(자산이 앱 안에 번들됨).
 */
const CACHE_PREFIX = 'lotto645-';
const CACHE_NAME = CACHE_PREFIX + 'v1';

// 캐시할 앱 셸 (모두 www/ 기준 상대 경로)
const APP_SHELL = [
  './',
  './index.html',
  './manifest.json',
  './privacy.html',
  './icon-192.png',
  './icon-512.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(APP_SHELL.map((url) => new Request(url, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

// 페이지에서 새 버전으로 바로 전환하도록 요청할 때 사용
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  // 같은 출처의 정적 자산만 캐시 처리 (외부 요청은 그대로 통과)
  if (url.origin !== self.location.origin) return;

  // 네트워크 응답은 받는 대로 캐시를 조용히 갱신 (실패해도 캐시 응답은 그대로)
  const network = fetch(req).then((res) => {
    if (res && res.status === 200 && (res.type === 'basic' || res.type === 'default')) {
      const copy = res.clone();
      caches.open(CACHE_NAME).then((cache) => cache.put(req, copy));
    }
    return res;
  });

  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((cached) => {
      if (cached) return cached;
      return network.catch(() => {
        if (req.mode === 'navigate') return caches.match('./index.html');
        return Response.error();
      });
    })
  );

  // 캐시로 먼저 응답한 경우에도 백그라운드 갱신이 끝날 때까지 수명을 연장
  event.waitUntil(network.catch(() => undefined));
});
