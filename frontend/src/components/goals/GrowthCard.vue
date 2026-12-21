<script setup>
import { computed } from 'vue'
import { GOAL_POINT, growthOf, ROUTINE_POINT, STAGES, WEEKLY_POINT } from '@/utils/goals'
import GrowthCharacter from '@/components/goals/GrowthCharacter.vue'

const props = defineProps({ points: { type: Number, required: true } })

const growth = computed(() => growthOf(props.points))
</script>

<template>
  <section class="growth" aria-label="성장 캐릭터">
    <p class="bubble">{{ growth.stage.message }}</p>
    <GrowthCharacter class="character" :level="growth.level" :overall="growth.overall" />
    <h2 class="h4 fw-bold mb-1">
      <span class="level">Lv.{{ growth.level + 1 }}</span> {{ growth.stage.name }}
    </h2>
    <p class="text-muted-cz small mb-2">
      성장 점수 <strong>{{ points }}점</strong>
      <template v-if="growth.next">
        · ‘{{ growth.next.name }}’까지 {{ growth.next.need - points }}점
      </template>
      <template v-else> · 끝까지 다 자랐어요!</template>
    </p>
    <div
      class="bar"
      role="progressbar"
      aria-label="다음 단계까지"
      aria-valuemin="0"
      aria-valuemax="100"
      :aria-valuenow="growth.percent"
    >
      <span :style="{ width: `${growth.percent}%` }"></span>
    </div>
    <ol class="stages">
      <li
        v-for="(stage, index) in STAGES"
        :key="stage.name"
        :class="{ reached: index <= growth.level }"
        :aria-current="index === growth.level ? 'step' : undefined"
      >
        {{ stage.name }}
      </li>
    </ol>
    <p class="text-muted-cz small mb-0">
      월별 목표 {{ GOAL_POINT }}점 · 주간 목표 {{ WEEKLY_POINT }}점 · 오늘의 할 일
      {{ ROUTINE_POINT }}점
    </p>
  </section>
</template>

<style scoped>
.growth {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 1.5rem;
  border-radius: var(--cz-radius);
  background: linear-gradient(#f3f6ea 60%, #e6eed9);
  text-align: center;
}
.bubble {
  position: relative;
  margin-bottom: 0.75rem;
  padding: 0.6rem 1rem;
  border-radius: 1rem;
  background: #fff;
  font-weight: 600;
}
.bubble::after {
  content: '';
  position: absolute;
  bottom: -7px;
  left: calc(50% - 7px);
  border: 7px solid transparent;
  border-top-color: #fff;
  border-bottom: 0;
}
.character {
  width: min(250px, 70%);
  margin-bottom: 0.75rem;
}
.level {
  color: var(--cz-primary);
}
.bar {
  width: 100%;
  max-width: 320px;
  height: 0.75rem;
  overflow: hidden;
  border-radius: 999px;
  background: #fff;
}
.bar span {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: var(--cz-primary);
  transition: width 0.5s ease;
}
.stages {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.35rem;
  margin: 1rem 0;
  padding: 0;
  list-style: none;
}
.stages li {
  padding: 0.1rem 0.6rem;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.7);
  color: var(--cz-muted);
  font-size: 0.8rem;
}
.stages .reached {
  background: #cfe0b9;
  color: var(--cz-green-ink);
  font-weight: 700;
}
</style>
