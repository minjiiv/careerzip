<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { growthOf } from '@/utils/goals'
import FolderMascot from '@/components/common/FolderMascot.vue'
import HillScene from '@/components/common/HillScene.vue'
import AptitudeFloat from '@/components/home/AptitudeFloat.vue'
import GoalGauge from '@/components/goals/GoalGauge.vue'
import GrowthCharacter from '@/components/goals/GrowthCharacter.vue'

const props = defineProps({
  loggedIn: { type: Boolean, required: true },
  plannerReady: { type: Boolean, required: true },
  plannerError: { type: Boolean, required: true },
  points: { type: Number, default: 0 },
  month: { type: Number, required: true },
  goals: { type: Array, default: () => [] }, // 이번 달 목표
  stats: { type: Array, required: true }, // [{ label, value, to }]
})

const growth = computed(() => growthOf(props.points))
</script>

<template>
  <section class="hero full-bleed tone-green">
    <HillScene />
    <div class="edge inner">
      <AptitudeFloat v-if="loggedIn" />
      <div class="text">
        <h1>나의 경험을 <br />하나의 취업 자산으로</h1>
        <p class="lead">지금까지의 경험을 정리하고, 지원과 자소서로 연결해 보세요.</p>
        <template v-if="loggedIn">
          <p v-if="plannerError" class="goal">
            목표 기록을 불러오지 못했어요. <RouterLink to="/goals">목표 기록 확인</RouterLink>
          </p>
          <p v-else-if="!plannerReady" class="goal" role="status">목표 기록을 불러오는 중이에요.</p>
          <div v-else-if="goals.length" class="goal">
            <strong>{{ month }}월 목표</strong>
            <GoalGauge :items="goals" :label="`${month}월 목표`" />
          </div>
          <p v-else class="goal">
            <RouterLink to="/goals">{{ month }}월 목표를 세우고 캐릭터를 키워 보세요</RouterLink>
          </p>
        </template>
        <div class="actions">
          <RouterLink to="/experiences?new=1" class="btn btn-dark btn-lg">+ 경험 등록</RouterLink>
          <RouterLink to="/essays" class="btn btn-outline-dark btn-lg">자소서 쓰기</RouterLink>
        </div>
        <ul class="stats">
          <li v-for="stat in stats" :key="stat.label">
            <RouterLink :to="stat.to">
              {{ stat.label }} <strong>{{ stat.value }}</strong>
            </RouterLink>
          </li>
        </ul>
      </div>
      <RouterLink v-if="loggedIn && plannerReady" to="/goals" class="mascot">
        <GrowthCharacter :level="growth.level" :overall="growth.overall" />
        <span class="stage">Lv.{{ growth.level + 1 }} {{ growth.stage.name }}</span>
      </RouterLink>
      <FolderMascot v-else-if="!loggedIn" class="mascot" sparkle />
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative;
  margin-top: -1.5rem;
  overflow: hidden;
  background: linear-gradient(100deg, var(--cz-bg) 8%, #f0f5e4 48%, #e6efd6);
}
.inner {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 2rem;
  min-height: 30rem;
  padding-block: 2.5rem;
}
.text {
  flex: 0 1 38rem;
}
h1 {
  margin-bottom: 1rem;
  font-size: clamp(2.1rem, 4.6vw, 3.6rem);
  font-weight: 800;
  line-height: 1.18;
}
.lead {
  margin-bottom: 1.5rem;
  color: #574f49;
  font-size: 1.15rem;
}
.goal {
  max-width: 26rem;
  margin-bottom: 1.5rem;
}
.goal :deep(.bar) {
  background: #fff;
}
.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}
.stats {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem 1.75rem;
  margin: 0;
  padding: 0;
  list-style: none;
}
.stats a {
  color: #574f49;
  text-decoration: none;
}
.stats a:hover {
  text-decoration: underline;
}
.stats strong {
  font-family: var(--cz-title-font);
  margin-left: 0.2rem;
  color: var(--cz-green-ink);
  font-size: 1.35rem;
  font-weight: 800;
}
.mascot {
  flex: 0 1 23rem;
  min-width: 0;
  margin-right: 3%;
  text-align: center;
  text-decoration: none;
}
.mascot svg {
  width: 100%;
  max-height: 24rem;
}
.stage {
  display: inline-block;
  margin-top: 0.75rem;
  padding: 0.3rem 1rem;
  border-radius: 999px;
  background: #fff;
  color: var(--cz-green-ink);
  font-weight: 700;
}
.mascot:hover .stage {
  background: var(--cz-green);
}
@media (max-width: 767.98px) {
  .inner {
    flex-direction: column;
    align-items: stretch;
    gap: 0.5rem;
    min-height: 0;
    padding-block: 1.75rem 1.5rem;
  }
  .text {
    flex: none;
  }
  .mascot {
    flex: none;
    align-self: center;
    width: 11rem;
    margin: 0;
  }
}
</style>
