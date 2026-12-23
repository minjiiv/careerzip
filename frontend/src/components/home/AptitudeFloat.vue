<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { TYPES, pullResult, readResult } from '@/utils/aptitude'
import AptitudeMascot from '@/components/aptitude/AptitudeMascot.vue'

// 홈 상단에 떠 있는 직무 성향 퀴즈 안내. 닫으면 이 탭에서는 다시 띄우지 않는다.
const CLOSED_KEY = 'cz-aptitude-float-closed'

const auth = useAuthStore()
const closed = ref(sessionStorage.getItem(CLOSED_KEY) === '1')
const result = ref(null)
// 브라우저 사본을 먼저 보여 주고, 계정에 저장된 결과로 맞춘다.
let pullToken = 0
watch(
  () => auth.user?.id,
  async (id) => {
    const token = ++pullToken
    result.value = readResult(id)
    const remote = await pullResult(id)
    if (token === pullToken) result.value = remote
  },
  { immediate: true },
)
const type = computed(() => result.value?.main ?? 'E')

function close() {
  closed.value = true
  sessionStorage.setItem(CLOSED_KEY, '1')
}
</script>

<template>
  <aside v-if="!closed" class="apt-float" aria-label="직무 성향 퀴즈 안내">
    <RouterLink to="/aptitude" class="bubble">
      <span class="face"><AptitudeMascot :type="type" /></span>
      <span class="words">
        <template v-if="result">
          <span class="small-line">내 직무 성향은</span>
          <strong>{{ TYPES[result.main].name }} · {{ TYPES[result.main].character }}</strong>
          <span class="go">결과 다시 보기 ›</span>
        </template>
        <template v-else>
          <span class="small-line">나랑 잘 맞는 직무는?</span>
          <strong>직무 성향 퀴즈</strong>
          <span class="go">1분 만에 알아보기 ›</span>
        </template>
      </span>
    </RouterLink>
    <button type="button" class="close" aria-label="퀴즈 안내 닫기" @click="close">×</button>
  </aside>
</template>

<style scoped>
.apt-float {
  position: absolute;
  top: 1.25rem;
  /* 본문 오른쪽 끝에 맞춘다. */
  right: var(--edge);
  z-index: 2;
  animation: float 3.2s ease-in-out infinite;
}
/* 누르려고 할 때는 멈춘다. */
.apt-float:hover,
.apt-float:focus-within {
  animation-play-state: paused;
}
.bubble {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0.55rem 1.1rem 0.55rem 0.6rem;
  border: 2px solid #fff;
  border-radius: 999px;
  background: linear-gradient(110deg, #fff 35%, var(--cz-yellow));
  box-shadow: 0 10px 26px rgba(70, 55, 40, 0.2);
  color: var(--cz-ink);
  text-decoration: none;
  transition:
    transform 0.15s,
    box-shadow 0.15s;
}
.bubble:hover,
.bubble:focus-visible {
  transform: scale(1.04);
  box-shadow: 0 14px 30px rgba(70, 55, 40, 0.26);
}
/* 말풍선 꼬리 */
.bubble::after {
  content: '';
  position: absolute;
  bottom: -0.45rem;
  right: 2.4rem;
  width: 1rem;
  height: 1rem;
  background: var(--cz-yellow);
  transform: rotate(45deg);
  border-radius: 0.2rem;
  z-index: -1;
}
.face {
  display: grid;
  place-items: center;
  width: 3.8rem;
  height: 3.8rem;
  border-radius: 50%;
  background: #fff;
  flex-shrink: 0;
}
.face svg {
  width: 3.6rem;
}
.words {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}
.small-line {
  font-size: 0.8rem;
  color: var(--cz-muted);
}
.words strong {
  font-family: var(--cz-title-font);
  font-size: 1.1rem;
}
.go {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--cz-yellow-ink);
}
.close {
  position: absolute;
  top: -0.45rem;
  right: -0.45rem;
  width: 1.6rem;
  height: 1.6rem;
  border: 0;
  border-radius: 50%;
  background: var(--cz-ink);
  color: #fff;
  font-size: 1rem;
  line-height: 1;
}
.close:hover,
.close:focus-visible {
  background: #000;
}
@keyframes float {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-8px);
  }
}
@media (prefers-reduced-motion: reduce) {
  .apt-float {
    animation: none;
  }
}
@media (max-width: 767.98px) {
  .apt-float {
    position: relative;
    top: auto;
    right: auto;
    align-self: flex-end;
    margin: 0.25rem 0.45rem 0.5rem 0;
  }
}
</style>
