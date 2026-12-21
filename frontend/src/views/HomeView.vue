<script setup>
import { onMounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { fetchApplications } from '@/api/applications'
import { dDay } from '@/utils/date'
import StatusBadge from '@/components/common/StatusBadge.vue'
import RecommendationList from '@/components/jobs/RecommendationList.vue'
import { useJobRecommendations } from '@/composables/useJobRecommendations'

const auth = useAuthStore()
const upcoming = ref([])
const {
  results,
  needsProfile,
  loading: recommending,
  error: recommendationError,
  load: recommend,
} = useJobRecommendations()

// 마감일이 지나지 않은 지원 건을 마감 순으로 최대 5건 보여준다.
async function loadUpcoming() {
  if (!auth.isLoggedIn) {
    upcoming.value = []
    return
  }
  try {
    const { data } = await fetchApplications()
    const today = new Date().toISOString().slice(0, 10)
    upcoming.value = data.results
      .filter((app) => app.deadline && app.deadline >= today)
      .sort((a, b) => a.deadline.localeCompare(b.deadline))
      .slice(0, 5)
  } catch {
    upcoming.value = []
  }
}

onMounted(loadUpcoming)
watch(() => auth.isLoggedIn, loadUpcoming)
</script>

<template>
  <section class="hero panel mb-4">
    <h1 class="fw-bold mb-2">경험을 자산으로, 지원을 한곳에.</h1>
    <p class="text-muted-cz mb-4">
      경험을 기록하고, 지원 전형을 관리하고, 맞춤 채용공고를 받아 보세요.
    </p>
    <div class="d-flex gap-2">
      <template v-if="auth.isLoggedIn">
        <RouterLink to="/experiences" class="btn btn-dark">경험 보관함</RouterLink>
        <RouterLink to="/applications" class="btn btn-outline-dark">지원 관리</RouterLink>
      </template>
      <template v-else>
        <RouterLink to="/signup" class="btn btn-dark">시작하기</RouterLink>
        <RouterLink to="/jobs" class="btn btn-outline-dark">채용공고 둘러보기</RouterLink>
      </template>
    </div>
  </section>

  <RecommendationList
    v-if="auth.isLoggedIn"
    :results="results"
    :logged-in="auth.isLoggedIn"
    :needs-profile="needsProfile"
    :loading="recommending"
    :error="recommendationError"
    return-to="/"
    @retry="recommend"
  />

  <section v-if="auth.isLoggedIn" class="panel">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h2 class="h5 fw-bold mb-0">마감 임박 지원</h2>
      <RouterLink to="/applications" class="small">전체 보기</RouterLink>
    </div>
    <ul v-if="upcoming.length" class="list-unstyled mb-0">
      <li
        v-for="app in upcoming"
        :key="app.id"
        class="d-flex align-items-center gap-2 py-2 border-bottom"
      >
        <RouterLink :to="`/applications/${app.id}`" class="flex-grow-1 text-reset">
          {{ app.company }} · {{ app.role }}
        </RouterLink>
        <StatusBadge :value="app.status" />
        <span class="text-danger small fw-bold">{{ dDay(app.deadline) }}</span>
      </li>
    </ul>
    <p v-else class="text-muted-cz mb-0">다가오는 마감이 없어요.</p>
  </section>
</template>

<style scoped>
.hero {
  padding: 2.5rem;
  background: var(--cz-soft);
}
</style>
