<script setup>
import { RouterLink } from 'vue-router'
import PosterRow from '@/components/common/PosterRow.vue'
import RecommendationCard from '@/components/jobs/RecommendationCard.vue'

defineProps({
  results: { type: Array, required: true },
  loggedIn: { type: Boolean, required: true },
  needsProfile: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  returnTo: { type: String, default: '/jobs' },
  moreTo: { type: String, default: '' }, // 있으면 '전체 공고' 링크를 보여준다.
})
defineEmits(['retry'])
</script>

<template>
  <PosterRow
    title="맞춤 채용공고"
    note="희망 직무·기술·경험 역량에 맞는 접수 중 공고를 최대 5개 추천해요."
    :to="moreTo"
    link-label="전체 공고"
    :loading="loading"
    :error="error"
    retry-label="추천 다시 시도"
    :count="results.length"
    @retry="$emit('retry')"
  >
    <li v-for="job in results" :key="job.id"><RecommendationCard :job="job" /></li>
    <template #empty>
      <p class="mb-0">
        <RouterLink v-if="!loggedIn" :to="{ name: 'login', query: { redirect: returnTo } }"
          >로그인하고 추천받기</RouterLink
        >
        <template v-else-if="needsProfile">
          맞춤 추천을 위해
          <RouterLink to="/profile">프로필에서 희망 직무나 기술을 입력해 주세요.</RouterLink>
        </template>
        <span v-else class="text-muted-cz">현재 조건에 맞는 접수 중 공고가 없어요.</span>
      </p>
    </template>
  </PosterRow>
</template>
