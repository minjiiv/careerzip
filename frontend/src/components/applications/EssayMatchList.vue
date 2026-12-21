<script setup>
import EmptyState from '@/components/common/EmptyState.vue'

defineProps({
  hasExperiences: { type: Boolean, default: true },
  // null이면 아직 추천받지 않은 상태
  requiredSkills: { type: Array, default: null },
  // [{ experience_id, title, reason, direction, keywords, duplicateLabel, used }]
  matches: { type: Array, default: () => [] },
  // 추천받을 수 없는 이유. 비어 있으면 가능하다.
  blockedReason: { type: String, default: '' },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['request', 'use', 'register'])
</script>

<template>
  <div class="panel">
    <div class="d-flex justify-content-between align-items-center gap-2 mb-3">
      <h2 class="h6 fw-bold mb-0">AI 경험 추천</h2>
      <button
        v-if="hasExperiences"
        type="button"
        class="btn btn-dark btn-sm"
        :disabled="loading || busy || !!blockedReason"
        @click="emit('request')"
      >
        {{ loading ? '추천 중…' : '추천 받기' }}
      </button>
    </div>

    <EmptyState
      v-if="!hasExperiences"
      message="등록한 경험이 없어요. 경험을 등록하면 문항에 맞는 경험을 추천해 드려요."
      action-label="경험 등록하기"
      @action="emit('register')"
    />
    <template v-else>
      <p v-if="blockedReason" class="text-muted-cz small">{{ blockedReason }}</p>
      <p v-if="loading" class="text-muted-cz small" role="status">
        추천 중… (최대 30초) 기다리는 동안 초안을 계속 써도 돼요.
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

      <template v-if="requiredSkills">
        <template v-if="requiredSkills.length">
          <h3 class="h6 small fw-bold">문항 요구 역량</h3>
          <div class="mb-3">
            <span v-for="(skill, index) in requiredSkills" :key="index" class="chip">
              {{ skill }}
            </span>
          </div>
        </template>
        <p v-if="!matches.length" class="small mb-0">
          이 문항에 맞는 경험을 찾지 못했어요. 문항을 더 구체적으로 적거나 경험 보관함의 내용을
          보완해 보세요.
        </p>
        <article
          v-for="(match, index) in matches"
          :key="match.experience_id"
          class="match-card small"
        >
          <h3 class="h6 fw-bold">
            {{ index + 1 }}. {{ match.title }}
            <span v-if="match.duplicateLabel" class="badge duplicate">
              {{ match.duplicateLabel }}
            </span>
          </h3>
          <h4 class="match-label">추천 이유</h4>
          <p class="mb-2">{{ match.reason }}</p>
          <h4 class="match-label">작성 방향</h4>
          <p class="mb-2">{{ match.direction }}</p>
          <div>
            <span v-for="(keyword, i) in match.keywords" :key="i" class="chip">{{ keyword }}</span>
          </div>
          <div class="text-end">
            <button
              type="button"
              class="btn btn-outline-dark btn-sm"
              :disabled="match.used || busy"
              @click="emit('use', match.experience_id)"
            >
              {{ match.used ? '사용 중' : '이 경험 사용' }}
            </button>
          </div>
        </article>
      </template>
      <p v-else-if="!loading && !error && !blockedReason" class="text-muted-cz small mb-0">
        저장된 문항과 내 경험을 비교해 최대 3건을 추천해요.
      </p>
    </template>
  </div>
</template>

<style scoped>
.match-card {
  border: 1px solid var(--cz-line);
  border-radius: 0.5rem;
  padding: 0.9rem;
  margin-bottom: 0.75rem;
  overflow-wrap: anywhere;
}
.match-label {
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--cz-muted);
  margin-bottom: 0.15rem;
}
.duplicate {
  color: var(--bs-danger);
  border: 1px solid var(--bs-danger);
  border-radius: 999px;
  white-space: normal;
}
</style>
