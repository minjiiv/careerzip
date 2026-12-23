<script setup>
import { computed, ref, watch } from 'vue'
import { updateProfile } from '@/api/profile'
import { useGoals } from '@/composables/useGoals'
import { useAuthStore } from '@/stores/auth'
import { useGoalPlannerStore } from '@/stores/goalPlanner'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'
import { growthOf } from '@/utils/goals'
import PageBanner from '@/components/common/PageBanner.vue'
import CompanyList from '@/components/goals/CompanyList.vue'
import GrowthCard from '@/components/goals/GrowthCard.vue'
import MonthlyGoals from '@/components/goals/MonthlyGoals.vue'
import RoutineList from '@/components/goals/RoutineList.vue'
import WeeklyReview from '@/components/goals/WeeklyReview.vue'

const auth = useAuthStore()
const toast = useToastStore()
const planner = useGoals()
const sync = useGoalPlannerStore()
const { today, routines, goals, weekGoals, checks, reviews, goalHours, companies, points } = planner

const TABS = [
  { value: 'month', label: '월별 목표' },
  { value: 'week', label: '주간 점검' },
  { value: 'company', label: '목표 기업' },
]
const activeTab = ref('month')

const isEmpty = computed(() => !routines.value.length && !goals.value.length)

watch(
  [() => Boolean(sync.data), () => growthOf(points.value).level],
  ([ready, level], [wasReady, before]) => {
    if (ready && wasReady && level > before) {
      toast.success(`‘${growthOf(points.value).stage.name}’ 단계로 자랐어요!`)
    }
  },
)

// 최종 목표는 마이페이지의 '취업 목표'와 같은 값이다.
const editing = ref(false)
const busy = ref(false)
const finalGoal = ref('')

function startEdit() {
  finalGoal.value = auth.user.goal
  editing.value = true
}

async function saveFinalGoal() {
  busy.value = true
  try {
    const { data } = await updateProfile({ goal: finalGoal.value.trim() })
    auth.setUser(data)
    editing.value = false
    toast.success('최종 목표를 저장했어요.')
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <PageBanner
    class="goal-banner"
    title="목표"
    description="목표를 이룰 때마다 캐릭터가 조금씩 자라요."
  >
    <section class="panel final-goal" aria-label="최종 목표">
      <form v-if="editing" class="d-flex flex-wrap gap-2" @submit.prevent="saveFinalGoal">
        <input
          v-model="finalGoal"
          class="form-control flex-grow-1 w-auto"
          maxlength="255"
          aria-label="최종 목표"
          placeholder="예: 2027년 상반기 공기업 기술직 입사"
        />
        <button type="button" class="btn btn-outline-secondary" @click="editing = false">
          취소
        </button>
        <button type="submit" class="btn btn-dark" :disabled="busy">
          {{ busy ? '저장 중…' : '저장' }}
        </button>
      </form>
      <div v-else class="d-flex justify-content-between align-items-center gap-3">
        <div>
          <span class="small text-muted-cz">나의 최종 목표</span>
          <p class="fs-5 fw-bold mb-0">
            {{ auth.user?.goal || '이루고 싶은 최종 목표를 적어 보세요.' }}
          </p>
        </div>
        <button type="button" class="btn btn-outline-dark btn-sm text-nowrap" @click="startEdit">
          {{ auth.user?.goal ? '목표 수정' : '목표 적기' }}
        </button>
      </div>
    </section>
    <template v-if="sync.data" #art><GrowthCard :points="points" /></template>
  </PageBanner>

  <p v-if="sync.loading" role="status" class="text-muted-cz">목표 기록을 불러오는 중이에요.</p>
  <div v-else-if="sync.error === 'load'" role="alert" class="alert alert-warning">
    목표 기록을 불러오지 못했어요.
    <button type="button" class="btn btn-outline-dark btn-sm ms-2" @click="sync.retry">
      다시 시도
    </button>
  </div>
  <div v-else-if="sync.conflict" role="alert" class="alert alert-warning">
    다른 곳에서 목표 기록이 바뀌었어요. 어느 기록을 계정에 남길지 선택해 주세요.
    <div class="d-flex flex-wrap gap-2 mt-2">
      <button type="button" class="btn btn-outline-dark btn-sm" @click="sync.restoreServerRecord">
        서버 기록 불러오기
      </button>
      <button type="button" class="btn btn-dark btn-sm" @click="sync.saveOverConflict">
        이 화면 기록으로 덮어쓰기
      </button>
    </div>
  </div>
  <div v-else-if="sync.error === 'save'" role="alert" class="alert alert-warning">
    {{
      sync.backedUp
        ? '변경사항이 이 브라우저에 남아 있어요. 계정에 저장하려면 다시 시도해 주세요.'
        : '계정에 저장하지 못했어요. 이 화면에서 다시 시도해 주세요.'
    }}
    <button type="button" class="btn btn-outline-dark btn-sm ms-2" @click="sync.retry">
      다시 시도
    </button>
  </div>
  <p v-else-if="sync.saving" role="status" class="text-muted-cz small">목표 기록 저장 중…</p>

  <section v-if="sync.data && !sync.loading && isEmpty" class="panel sample mb-4" aria-label="예시로 시작하기">
    <div>
      <h2 class="h5 fw-bold mb-1">무엇부터 적을지 막막한가요?</h2>
      <p class="text-muted-cz mb-0">
        이번 달부터 5개월 동안의 취업 준비 예시를 담아 드려요. 필요 없는 건 지우고 새로 더하면 돼요.
      </p>
    </div>
    <button type="button" class="btn btn-dark text-nowrap" @click="planner.addSamples">
      예시로 시작하기
    </button>
  </section>

  <div v-if="sync.data && !sync.loading" class="row g-4">
    <div class="col-lg-5">
      <RoutineList
        :routines="routines"
        :today="today"
        :checks="checks"
        :show-samples="!isEmpty"
        @add-samples="planner.addRoutineSamples"
        @add="planner.addRoutine"
        @toggle="planner.toggleRoutine"
        @edit="planner.editRoutine"
        @remove="planner.removeRoutine"
      />
    </div>
    <div class="col-lg-7">
      <section class="panel h-100">
        <ul class="nav nav-pills gap-2 mb-4">
          <li v-for="tab in TABS" :key="tab.value" class="nav-item">
            <button
              type="button"
              :class="['nav-link', { active: activeTab === tab.value }]"
              :aria-pressed="activeTab === tab.value"
              @click="activeTab = tab.value"
            >
              {{ tab.label }}
            </button>
          </li>
        </ul>

        <MonthlyGoals
          v-if="activeTab === 'month'"
          :goals="goals"
          :current-month="today.slice(0, 7)"
          :show-samples="!isEmpty"
          @add-samples="planner.addMonthlySamples"
          @add="planner.addGoal"
          @toggle="planner.toggleGoal"
          @edit="planner.editGoal"
          @remove="planner.removeGoal"
        />
        <WeeklyReview
          v-else-if="activeTab === 'week'"
          :goals="weekGoals"
          :reviews="reviews"
          :checks="checks"
          :goal-hours="goalHours"
          :today="today"
          @add="planner.addWeekGoal"
          @toggle="planner.toggleWeekGoal"
          @edit="planner.editWeekGoal"
          @remove="planner.removeWeekGoal"
          @update="planner.updateReview"
          @update-goal-hours="planner.setGoalHours"
        />
        <CompanyList
          v-else
          :companies="companies"
          @save="planner.saveCompany"
          @remove="planner.removeCompany"
        />
      </section>
    </div>
  </div>
</template>

<style scoped>
/* 캐릭터 카드는 다른 배너 그림보다 넓고, 좁은 화면에서는 글 아래로 내려온다. */
.goal-banner :deep(.art) {
  width: 26rem;
}
@media (max-width: 991.98px) {
  .goal-banner :deep(.inner) {
    display: block;
  }
  .goal-banner :deep(.art) {
    position: static;
    width: 100%;
    margin-top: 1rem;
  }
  .goal-banner :deep(.inner .text > *) {
    margin-right: 0;
  }
}
.final-goal {
  background: rgba(255, 255, 255, 0.85);
}
.final-goal p {
  overflow-wrap: anywhere;
}
.sample {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
</style>
