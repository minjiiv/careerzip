<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { fetchApplications } from '@/api/applications'
import { useQuerySync } from '@/composables/useQuerySync'
import { useToastStore } from '@/stores/toast'
import { dDay, deadlineTone, formatMonthDay } from '@/utils/date'
import { parseError } from '@/utils/errors'
import EmptyState from '@/components/common/EmptyState.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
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
  <PageBanner
    title="자소서"
    description="지원 건을 고르면 문항별로 자소서를 쓰고, AI에게 어울리는 경험을 추천받을 수 있어요."
    tone="yellow"
  >
    <template #art><FolderArt item="letter" /></template>
  </PageBanner>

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
    <div class="card-grid">
      <RouterLink
        v-for="app in items"
        :key="app.id"
        :to="`/applications/${app.id}/essays`"
        :class="['essay-app lift', `tone-${deadlineTone(app.deadline)}`]"
      >
        <FolderArt class="art" item="letter" />
        <span v-if="app.deadline" class="d-day">{{ dDay(app.deadline) }}</span>
        <strong class="name">{{ app.company }} · {{ app.role }}</strong>
        <span>
          <StatusBadge :value="app.status" />
          <span v-if="app.deadline" class="small ms-2">
            {{ formatMonthDay(app.deadline) }} 마감
          </span>
        </span>
      </RouterLink>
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
  position: relative;
  display: flex;
  flex-direction: column;
  min-height: 12.5rem;
  padding: 1.2rem;
  overflow: hidden;
  border-radius: var(--cz-radius);
  background: linear-gradient(130deg, var(--tone-bg) 20%, var(--tone-fill));
  color: var(--cz-ink);
  text-decoration: none;
}
.art {
  position: absolute;
  top: 0.6rem;
  right: 0.75rem;
  width: 6.75rem;
}
.d-day {
  font-family: var(--cz-title-font);
  color: var(--tone-ink);
  font-size: 1.8rem;
  font-weight: 900;
  line-height: 1.1;
}
/* 이름이 길어져도 위쪽 그림과 겹치지 않게 자리를 비운다. */
.name {
  font-family: var(--cz-title-font);
  margin-top: auto;
  margin-bottom: 0.5rem;
  padding-top: 7rem;
  font-size: 1.15rem;
  font-weight: 800;
  overflow-wrap: anywhere;
}
.d-day + .name {
  padding-top: 5rem;
}
</style>
