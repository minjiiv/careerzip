<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { createApplication, fetchApplications } from '@/api/applications'
import { useQuerySync } from '@/composables/useQuerySync'
import { useToastStore } from '@/stores/toast'
import { APPLICATION_STATUS } from '@/utils/constants'
import { dDay, formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import ApplicationForm from '@/components/applications/ApplicationForm.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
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

const today = () => new Date().toISOString().slice(0, 10)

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
  <div class="d-flex justify-content-between align-items-center mb-3">
    <h1 class="page-title">
      지원 관리<small>{{ count }}건</small>
    </h1>
    <button type="button" class="btn btn-dark" @click="openForm">+ 지원 등록</button>
  </div>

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
    <div class="table-responsive panel p-0">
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
          <tr v-for="app in items" :key="app.id">
            <td>
              <RouterLink :to="`/applications/${app.id}`" class="fw-bold text-reset">
                {{ app.company }}
              </RouterLink>
            </td>
            <td>{{ app.role }}</td>
            <td><StatusBadge :value="app.status" /></td>
            <td>
              <template v-if="app.deadline">
                {{ formatDate(app.deadline) }}
                <span
                  :class="[
                    'small',
                    'ms-1',
                    app.deadline >= today() ? 'text-danger' : 'text-muted-cz',
                  ]"
                >
                  {{ dDay(app.deadline) }}
                </span>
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
.nav-pills .nav-link {
  color: var(--cz-muted);
  border: 1px solid var(--cz-line);
  padding: 0.25rem 0.8rem;
}
.nav-pills .nav-link.active {
  background: var(--cz-ink);
  border-color: var(--cz-ink);
  color: #fff;
}
.table th {
  color: var(--cz-muted);
  font-weight: 500;
  font-size: 0.9rem;
}
.drawer-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.25);
  z-index: 1040;
}
.drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  width: min(520px, 100%);
  background: #fff;
  padding: 1.5rem;
  overflow-y: auto;
  z-index: 1050;
  box-shadow: -4px 0 16px rgba(0, 0, 0, 0.1);
}
</style>
