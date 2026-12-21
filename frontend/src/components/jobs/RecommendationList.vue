<script setup>
import { RouterLink } from 'vue-router'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'

defineProps({
  results: { type: Array, required: true },
  loggedIn: { type: Boolean, required: true },
  needsProfile: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  returnTo: { type: String, default: '/jobs' },
})
defineEmits(['retry'])
</script>

<template>
  <section class="panel mb-4" aria-label="맞춤 채용공고">
    <h2 class="h5 fw-bold">맞춤 채용공고</h2>
    <p class="text-muted-cz small">희망 직무·기술·경험 역량에 맞는 접수 중 공고를 최대 5개 추천해요.</p>
    <p v-if="!loggedIn" class="mb-0">
      <RouterLink :to="{ name: 'login', query: { redirect: returnTo } }"
        >로그인하고 추천받기</RouterLink
      >
    </p>
    <LoadingSkeleton v-else-if="loading" :rows="2" />
    <div v-else-if="error" role="alert">
      <p>{{ error }}</p>
      <button class="btn btn-outline-dark btn-sm" @click="$emit('retry')">추천 다시 시도</button>
    </div>
    <p v-else-if="needsProfile" class="mb-0">
      맞춤 추천을 위해
      <RouterLink to="/profile">프로필에서 희망 직무나 기술을 입력해 주세요.</RouterLink>
    </p>
    <ul v-else-if="results.length" class="list-unstyled mb-0">
      <li v-for="job in results" :key="job.id" class="recommendation">
        <RouterLink :to="`/jobs/${job.id}`" class="title-link">{{ job.title }}</RouterLink>
        <span class="ms-2 tone-badge tone-green">{{ job.score }}점</span>
        <div class="small text-muted-cz mt-1">
          <span v-if="job.matched_role" class="me-2">직무: {{ job.matched_role }}</span>
          <span v-if="job.matched_keywords?.length"
            >일치 기술·역량: {{ job.matched_keywords.join(', ') }}</span
          >
        </div>
      </li>
    </ul>
    <p v-else class="text-muted-cz mb-0">현재 조건에 맞는 접수 중 공고가 없어요.</p>
  </section>
</template>

<style scoped>
.recommendation {
  padding: 0.85rem 0;
  border-top: 1px solid var(--cz-line);
}
.recommendation:last-child {
  padding-bottom: 0;
}
</style>
