<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { createApplication, fetchApplications } from '@/api/applications'
import { useQuerySync } from '@/composables/useQuerySync'
import { useToastStore } from '@/stores/toast'
import { APPLICATION_STATUS } from '@/utils/constants'
import { dDay, deadlineTone, formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import ApplicationForm from '@/components/applications/ApplicationForm.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'

const route = useRoute()
const router = useRouter()
const toast = useToastStore()
const { state: filters, apply } = useQuerySync({ status: '', page: '1' })

const items = ref([])
const count = ref(0)
const loading = ref(true)

const showForm = ref(false)
const formKey = ref(0)
const formBusy = ref(false)
const formErrors = ref({})

const today = () => formatDate(new Date())

async function load() {
  loading.value = true
  try {
    const params = { page: filters.page }
    if (filters.status) params.status = filters.status
    const { data } = await fetchApplications(params)
    items.value = data.results
    count.value = data.count
  } catch (error) {
    if (error.response?.status === 404 && filters.page !== '1') return apply({ page: '1' })
    toast.error(parseError(error).message)
  } finally {
    loading.value = false
  }
}

watch(() => route.query, load, { immediate: true })

function openForm() {
  formErrors.value = {}
  formKey.value += 1
  showForm.value = true
}

async function onCreate(payload) {
  formBusy.value = true
  formErrors.value = {}
  try {
    const { data } = await createApplication(payload)
    toast.success('지원 건을 등록했어요.')
    router.push(`/applications/${data.id}`)
  } catch (error) {
    const parsed = parseError(error)
    formErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    formBusy.value = false
  }
}
</script>

<template>
  <PageBanner
    title="지원 관리"
    :count="count"
    description="마감과 전형 일정을 한눈에 보고, 놓치지 않게 챙겨요."
    tone="pink"
  >
    <button type="button" class="btn btn-dark btn-lg" @click="openForm">+ 지원 등록</button>
    <template #art><FolderArt item="calendar" /></template>
  </PageBanner>

  <ul class="nav nav-pills gap-1 mb-4" aria-label="진행 상태 필터">
    <li class="nav-item">
      <button
        type="button"
        :class="['nav-link', { active: !filters.status }]"
        @click="apply({ status: '', page: '1' })"
      >
        전체
      </button>
    </li>
    <li v-for="s in APPLICATION_STATUS" :key="s.value" class="nav-item">
      <button
        type="button"
        :class="['nav-link', { active: filters.status === s.value }]"
        @click="apply({ status: s.value, page: '1' })"
      >
        {{ s.label }}
      </button>
    </li>
  </ul>

  <LoadingSkeleton v-if="loading" />
  <EmptyState
    v-else-if="!items.length && filters.status"
    message="이 상태의 지원 건이 없어요."
    action-label="전체 보기"
    @action="apply({ status: '', page: '1' })"
  />
  <EmptyState
    v-else-if="!items.length"
    message="아직 등록한 지원 건이 없어요. 관심 있는 기업을 추가해 보세요."
    action-label="지원 등록"
    @action="openForm"
  />
  <template v-else>
    <div class="table-responsive">
      <table class="table align-middle mb-0">
        <thead>
          <tr>
            <th scope="col">기업</th>
            <th scope="col">직무</th>
            <th scope="col">상태</th>
            <th scope="col">마감</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="app in items" :key="app.id" :class="`tone-${deadlineTone(app.deadline)}`">
            <td>
              <span class="company">
                <span class="initial" aria-hidden="true">{{ app.company.slice(0, 1) }}</span>
                <RouterLink :to="`/applications/${app.id}`" class="title-link">
                  {{ app.company }}
                </RouterLink>
              </span>
            </td>
            <td>{{ app.role }}</td>
            <td><StatusBadge :value="app.status" /></td>
            <td>
              <template v-if="app.deadline">
                <span :class="['d-day', app.deadline >= today() ? 'text-danger' : 'text-muted-cz']">
                  {{ dDay(app.deadline) }}
                </span>
                {{ formatDate(app.deadline) }}
              </template>
              <span v-else class="text-muted-cz">-</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <PaginationBar
      :page="Number(filters.page)"
      :count="count"
      @change="(p) => apply({ page: String(p) })"
    />
  </template>

  <div v-if="showForm" class="drawer-backdrop" @click="showForm = false"></div>
  <aside v-if="showForm" class="drawer" aria-label="지원 등록">
    <h2 class="h5 fw-bold mb-3">지원 등록</h2>
    <ApplicationForm
      :key="formKey"
      :errors="formErrors"
      :busy="formBusy"
      @submit="onCreate"
      @cancel="showForm = false"
    />
  </aside>
</template>

<style scoped>
/* 줄마다 떨어진 카드로 보이게 한다. */
.table {
  border-collapse: separate;
  border-spacing: 0 0.6rem;
}
.table th {
  padding-block: 0;
  border: 0;
  color: var(--cz-muted);
  font-weight: 500;
  font-size: 0.9rem;
}
.table td {
  border: 1px solid var(--cz-line);
  border-width: 1px 0;
  background: #fff;
}
.table td:first-child {
  border-left: 6px solid var(--tone-fill);
  border-radius: var(--cz-radius) 0 0 var(--cz-radius);
}
.table td:last-child {
  border-right-width: 1px;
  border-radius: 0 var(--cz-radius) var(--cz-radius) 0;
  white-space: nowrap;
}
.table tbody tr:last-child td {
  border-bottom: 1px solid var(--cz-line);
}
.table tbody tr:hover td {
  background: var(--tone-soft);
}
.company {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  font-size: 1.1rem;
}
.initial {
  display: grid;
  flex-shrink: 0;
  place-items: center;
  width: 2.75rem;
  height: 2.75rem;
  border-radius: 0.8rem;
  background: var(--tone-bg);
  color: var(--tone-ink);
  font-weight: 800;
}
.d-day {
  font-family: var(--cz-title-font);
  display: block;
  font-size: 1.35rem;
  font-weight: 900;
  line-height: 1.2;
}
/* 휴대폰에서도 마감일까지 한 화면에 들어오게 좁힌다. */
@media (max-width: 575.98px) {
  .initial {
    display: none;
  }
  .company {
    font-size: 1rem;
  }
  .table {
    font-size: 0.85rem;
  }
  .table > :not(caption) > * > * {
    padding-inline: 0.4rem;
  }
  .table td:first-child {
    padding-left: 0.6rem;
  }
}
</style>
