<script setup>
defineProps({
  // null이면 아직 첨삭받지 않은 상태. { summary, strengths, improvements, rewrites }
  result: { type: Object, default: null },
  // 첨삭받을 수 없는 이유. 비어 있으면 가능하다.
  blockedReason: { type: String, default: '' },
  // 첨삭받은 뒤 초안이 바뀌었는지
  stale: { type: Boolean, default: false },
  // 고친 문장 중 지금 초안에 그대로 남아 있는 것(바꾸기 가능)
  applicable: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['request', 'apply'])
</script>

<template>
  <section class="panel mt-3" aria-labelledby="essay-feedback-title">
    <div class="d-flex justify-content-between align-items-center gap-2 mb-3">
      <h2 id="essay-feedback-title" class="h5 fw-bold mb-0">AI 첨삭</h2>
      <button
        type="button"
        class="btn btn-dark btn-sm"
        :disabled="loading || busy || !!blockedReason"
        @click="emit('request')"
      >
        {{ loading ? '첨삭 중…' : result ? '다시 첨삭' : '첨삭 받기' }}
      </button>
    </div>

    <p v-if="blockedReason" class="text-muted-cz small">{{ blockedReason }}</p>
    <p v-if="loading" class="text-muted-cz small" role="status">
      첨삭 중… (최대 30초) 기다리는 동안 초안을 계속 써도 돼요.
    </p>
    <div v-if="error" class="alert alert-danger small" role="alert">
      <p class="mb-2">{{ error }} 작성 중인 초안은 그대로 있어요.</p>
      <button
        type="button"
        class="btn btn-outline-danger btn-sm"
        :disabled="busy || !!blockedReason"
        @click="emit('request')"
      >
        다시 시도
      </button>
    </div>

    <template v-if="result">
      <p v-if="stale" class="tone-badge tone-yellow stale">
        첨삭받은 뒤 초안이 바뀌었어요. 다시 첨삭받으면 지금 초안으로 봐 드려요.
      </p>
      <p class="summary">{{ result.summary }}</p>

      <h3 class="feedback-label">잘한 점</h3>
      <ul class="feedback-list good">
        <li v-for="(item, index) in result.strengths" :key="index">{{ item }}</li>
      </ul>

      <h3 class="feedback-label">고치면 좋은 점</h3>
      <ul class="feedback-list fix">
        <li v-for="(item, index) in result.improvements" :key="index">
          <strong class="d-block">{{ item.issue }}</strong>
          <span class="text-muted-cz">{{ item.suggestion }}</span>
        </li>
      </ul>

      <template v-if="result.rewrites.length">
        <h3 class="feedback-label">이렇게 바꿔 보세요</h3>
        <article v-for="(item, index) in result.rewrites" :key="index" class="rewrite small">
          <p class="before mb-1">
            <span class="visually-hidden">원래 문장: </span>{{ item.before }}
          </p>
          <p class="after mb-2"><span class="visually-hidden">고친 문장: </span>{{ item.after }}</p>
          <div class="text-end">
            <button
              type="button"
              class="btn btn-outline-dark btn-sm"
              :disabled="busy || !applicable.includes(index)"
              @click="emit('apply', index)"
            >
              {{ applicable.includes(index) ? '이 문장으로 바꾸기' : '초안에 없는 문장' }}
            </button>
          </div>
        </article>
      </template>
      <p class="text-muted-cz small mb-0">
        AI가 쓴 제안이에요. 사실과 다른 내용이 없는지 확인하고 고쳐 주세요.
      </p>
    </template>
    <p v-else-if="!loading && !error && !blockedReason" class="text-muted-cz small mb-0">
      지금 쓰고 있는 초안을 문항·직무에 맞게 봐 드려요. 첨삭 결과는 저장되지 않아요.
    </p>
  </section>
</template>

<style scoped>
.summary {
  padding: 0.75rem 0.9rem;
  border-radius: 0.9rem;
  background: var(--cz-soft);
  overflow-wrap: anywhere;
}
.stale {
  display: block;
  white-space: normal;
}
.feedback-label {
  margin-bottom: 0.35rem;
  color: var(--cz-muted);
  font-size: 0.85rem;
  font-weight: 700;
}
.feedback-list {
  padding-left: 1.1rem;
  font-size: 0.9rem;
  overflow-wrap: anywhere;
}
.feedback-list li {
  margin-bottom: 0.4rem;
}
.feedback-list.good li::marker {
  color: var(--cz-primary);
}
.feedback-list.fix li::marker {
  color: var(--cz-danger);
}
.rewrite {
  margin-bottom: 0.75rem;
  padding: 0.85rem;
  border: 1px solid var(--cz-green);
  border-radius: 0.9rem;
  background: #fbfdf7;
  overflow-wrap: anywhere;
}
.before {
  color: var(--cz-muted);
  text-decoration: line-through;
}
.after {
  font-weight: 700;
}
</style>
