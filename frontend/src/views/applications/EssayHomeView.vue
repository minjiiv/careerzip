<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { fetchApplications } from '@/api/applications'
import { useQuerySync } from '@/composables/useQuerySync'
import { useToastStore } from '@/stores/toast'
import { formatMonthDay } from '@/utils/date'
import { parseError } from '@/utils/errors'
import AppIcon from '@/components/common/AppIcon.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'

const route = useRoute()
const router = useRouter()
const toast = useToastStore()
const { state: filters, apply } = useQuerySync({ page: '1' })

const items = ref([])
const count = ref(0)
const loading = ref(true)
const failed = ref(false)

// 자소서는 지원 건마다 쓰므로, 먼저 어느 지원 건인지 고르게 한다.
async function load() {
  loading.value = true
  failed.value = false
  try {
    const { data } = await fetchApplications({ page: filters.page })
    items.value = data.results
    count.value = data.count
  } catch (error) {
    if (error.response?.status === 404 && filters.page !== '1') return apply({ page: '1' })
    failed.value = true
    toast.error(parseError(error).message)
  } finally {
    loading.value = false
  }
}

watch(() => route.query, load, { immediate: true })
</script>

<template>
  <h1 class="page-title mb-2">자소서</h1>
  <p class="text-muted-cz mb-4">
    지원 건을 고르면 문항별로 자소서를 쓰고, AI에게 어울리는 경험을 추천받을 수 있어요.
  </p>

  <LoadingSkeleton v-if="loading" />
  <EmptyState
    v-else-if="failed"
    message="지원 건을 불러오지 못했어요."
    action-label="다시 시도"
    @action="load"
  />
  <EmptyState
    v-else-if="!items.length"
    message="자소서는 지원 건에 연결돼요. 먼저 지원 건을 등록해 주세요."
    action-label="지원 관리로 이동"
    @action="router.push('/applications')"
  />
  <template v-else>
    <div class="row g-3">
      <div v-for="app in items" :key="app.id" class="col-md-6">
        <RouterLink :to="`/applications/${app.id}/essays`" class="essay-app panel">
          <span class="icon-box tone-green"><AppIcon name="note" /></span>
          <span class="flex-grow-1">
            <strong class="d-block mb-1">{{ app.company }} · {{ app.role }}</strong>
            <StatusBadge :value="app.status" />
            <span v-if="app.deadline" class="text-muted-cz small ms-2">
              {{ formatMonthDay(app.deadline) }} 마감
            </span>
          </span>
          <AppIcon name="chevron" />
        </RouterLink>
      </div>
    </div>
    <PaginationBar
      :page="Number(filters.page)"
      :count="count"
      @change="(p) => apply({ page: String(p) })"
    />
  </template>
</template>

<style scoped>
.essay-app {
  display: flex;
  align-items: center;
  gap: 1rem;
  height: 100%;
  color: inherit;
  text-decoration: none;
}
.essay-app:hover {
  border-color: var(--cz-primary);
}
</style>
