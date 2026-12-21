<script setup>
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import AppIcon from '@/components/common/AppIcon.vue'
import FolderMascot from '@/components/common/FolderMascot.vue'

const auth = useAuthStore()

const GUIDES = [
  { icon: 'layers', tone: 'green', title: '경험을 모아요', text: '프로젝트와 활동을 기록해요.' },
  { icon: 'calendar', tone: 'yellow', title: '지원을 관리해요', text: '마감과 전형을 확인해요.' },
  { icon: 'wand', tone: 'pink', title: '자소서로 이어요', text: 'AI가 어울리는 경험을 찾아요.' },
]
</script>

<template>
  <section class="start">
    <svg class="hills" viewBox="0 0 1440 320" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 150C240 40 520 30 760 130s480 120 680-20v210H0z" fill="#edf3e2" />
      <path d="M0 240c300-90 620-80 900-20s400 20 540-30v130H0z" fill="#e0ebd0" />
    </svg>

    <div class="content">
      <FolderMascot class="mascot" sparkle />
      <p class="brand">Career.zip</p>
      <h1>흩어진 경험을 모아<br />취업 자산으로 만들어요</h1>
      <p class="text-muted-cz lead-text">
        경험 정리부터 지원 관리, 자소서까지 한곳에서 이어 가세요.
      </p>

      <RouterLink :to="auth.isLoggedIn ? '/' : '/login'" class="btn btn-dark start-button">
        <span aria-hidden="true">🌱</span> 나의 커리어 키우기
      </RouterLink>
      <p v-if="auth.isLoggedIn" class="text-muted-cz mt-3 mb-0">
        {{ auth.user.username }} 님, 다시 만나 반가워요.
      </p>
      <p v-else class="text-muted-cz mt-3 mb-0">
        처음이신가요? <RouterLink to="/signup">회원가입</RouterLink>
        <span class="mx-2" aria-hidden="true">·</span>
        <RouterLink to="/jobs">채용공고 둘러보기</RouterLink>
      </p>

      <ul class="guides">
        <li v-for="guide in GUIDES" :key="guide.title" class="panel">
          <span :class="['icon-box', `tone-${guide.tone}`]"><AppIcon :name="guide.icon" /></span>
          <span>
            <strong class="d-block">{{ guide.title }}</strong>
            <span class="text-muted-cz small">{{ guide.text }}</span>
          </span>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.start {
  position: relative;
  display: grid;
  place-items: center;
  min-height: 100vh;
  min-height: 100svh;
  padding: 2rem 1.25rem;
  overflow: hidden;
}
.hills {
  position: absolute;
  inset: auto 0 0;
  width: 100%;
  height: 45%;
}
.content {
  position: relative;
  width: min(960px, 100%);
  text-align: center;
}
.mascot {
  width: min(230px, 48vw);
}
.brand {
  font-family: var(--cz-title-font);
  margin: 0.5rem 0;
  color: var(--cz-primary);
  font-size: 1.25rem;
  font-weight: 800;
}
.start h1 {
  margin-bottom: 0.9rem;
  font-size: clamp(1.8rem, 5vw, 3rem);
  font-weight: 800;
  line-height: 1.3;
}
.lead-text {
  margin-bottom: 1.75rem;
  font-size: 1.1rem;
}
.start-button {
  --bs-btn-font-size: 1.2rem;
  --bs-btn-padding-x: 2rem;
  --bs-btn-padding-y: 0.85rem;
  --bs-btn-border-radius: 1rem;
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
}
.guides {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
  margin: 2.75rem 0 0;
  padding: 0;
  list-style: none;
  text-align: left;
}
.guides li {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  padding: 1rem;
}
.guides .icon-box {
  width: 3rem;
  height: 3rem;
  font-size: 1.5rem;
}

@media (max-width: 767.98px) {
  .guides {
    grid-template-columns: 1fr;
    gap: 0.6rem;
    margin-top: 2rem;
  }
}
</style>
