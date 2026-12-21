// DRF 오류 응답을 화면용으로 정리한다.
// 400 → { fields: { name: '메시지' }, message }, 그 외 → { fields: {}, message }
export function parseError(error) {
  const res = error?.response
  if (!res) return { fields: {}, message: '서버에 연결할 수 없어요.' }

  const { status, data } = res
  if (status === 400 && data && typeof data === 'object') {
    const fields = {}
    let message = ''
    for (const [key, value] of Object.entries(data)) {
      const text = Array.isArray(value) ? value.join(' ') : String(value)
      if (key === 'detail' || key === 'non_field_errors') message = text
      else fields[key] = text
    }
    return { fields, message: message || '입력값을 확인해 주세요.' }
  }
  if (status === 403) return { fields: {}, message: data?.detail || '권한이 없어요.' }
  if (status === 404) return { fields: {}, message: '요청한 정보를 찾을 수 없어요.' }
  if (status === 502 || status === 504) {
    // 시간 초과·응답 오류·키 미설정을 서버 문구로 구분해 보여준다.
    return {
      fields: {},
      message: data?.detail || 'AI 응답이 지연되고 있어요. 잠시 후 다시 시도해 주세요.',
    }
  }
  return { fields: {}, message: '요청을 처리하지 못했어요. 잠시 후 다시 시도해 주세요.' }
}
