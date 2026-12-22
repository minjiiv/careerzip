// 목록 주소만 허용해 상세·로그인 경유 후에도 검색 조건을 복원한다.
export function listReturn(value, pathname, fallback = pathname) {
  if (typeof value !== 'string' || !value.startsWith(`${pathname}?`)) return fallback
  const url = new URL(value, 'https://careerzip.local')
  return url.origin === 'https://careerzip.local' && url.pathname === pathname
    ? `${url.pathname}${url.search}`
    : fallback
}
