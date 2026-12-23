<script setup>
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import AppIcon from '@/components/common/AppIcon.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import FolderMascot from '@/components/common/FolderMascot.vue'

const auth = useAuthStore()

const HIGHLIGHTS = [
  { icon: 'wand', text: 'AI 기능 5가지' },
  { icon: 'calendar', text: '공공기관 공고 매일 갱신' },
  { icon: 'layers', text: '성향 캐릭터 6종' },
]

// 서비스 흐름 순서대로 보여 주는 기능 타일. item은 FolderArt가 그리는 물건이다.
const FEATURES = [
  { item: 'project', tone: 'green', title: '경험 보관함', text: '프로젝트·인턴·동아리를 8가지로 모아요.' },
  { item: 'award', tone: 'yellow', title: 'AI STAR 분석', text: '상황·과제·행동·결과로 정리해요.' },
  { item: 'letter', tone: 'pink', title: '자소서 경험 추천', text: '문항에 맞는 내 경험을 골라 줘요.' },
  { item: 'calendar', tone: 'blue', title: '지원·일정 달력', text: '마감과 전형을 한눈에 봐요.' },
  { item: 'chat', tone: 'green', title: '예상 면접 질문', text: '내 경험으로 꼬리질문까지 준비해요.' },
  { item: 'job', tone: 'yellow', title: '맞춤 채용공고', text: '희망 직무와 역량으로 추천해요.' },
]
</script>

<template>
  <div class="start-page">
    <section class="start">
      <span class="blob blob-a" aria-hidden="true"></span>
      <span class="blob blob-b" aria-hidden="true"></span>
      <span class="blob blob-c" aria-hidden="true"></span>
      <svg class="hills" viewBox="0 0 1440 320" preserveAspectRatio="none" aria-hidden="true">
        <path d="M0 150C240 40 520 30 760 130s480 120 680-20v210H0z" fill="#edf3e2" />
        <path d="M0 240c300-90 620-80 900-20s400 20 540-30v130H0z" fill="#e0ebd0" />
      </svg>

      <div class="hero">
        <div class="copy">
          <p class="eyebrow"><span aria-hidden="true">✨</span> AI와 함께 쓰는 취업 준비 기록장</p>
          <p class="brand">Career.zip</p>
          <h1>흩어진 경험을 모아<br /><span class="mark">취업 자산</span>으로 만들어요</h1>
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

          <ul class="highlights">
            <li v-for="highlight in HIGHLIGHTS" :key="highlight.text">
              <AppIcon :name="highlight.icon" /> {{ highlight.text }}
            </li>
          </ul>
        </div>

        <!-- 서비스 화면을 줄여 그린 장식. 실제 데이터가 아니라 스크린 리더에서는 숨긴다. -->
        <div class="scene" aria-hidden="true">
          <span class="halo"></span>
          <span class="spark s1">✦</span>
          <span class="spark s2">✦</span>
          <span class="spark s3">✧</span>
          <span class="spark s4">✦</span>
          <FolderMascot class="mascot" sparkle />

          <div class="float card-star">
            <p class="float-title">AI STAR 분석</p>
            <p class="star-row"><b class="tone-green">S</b> 상황</p>
            <p class="star-row"><b class="tone-yellow">T</b> 과제</p>
            <p class="star-row"><b class="tone-pink">A</b> 행동</p>
            <p class="star-row"><b class="tone-blue">R</b> 결과</p>
          </div>

          <div class="float card-dday">
            <span class="dday">D-3</span>
            <span>
              <b class="d-block">서류 마감</b>
              <small>지원 일정 알림</small>
            </span>
          </div>

          <div class="float card-match">
            <p class="float-title"><span class="check">✓</span> 추천 경험 3개</p>
            <span class="chip tone-badge tone-green">협업</span>
            <span class="chip tone-badge tone-yellow">문제 해결</span>
          </div>

          <div class="float card-grow">
            <p class="float-title">🌷 꽃봉오리 단계</p>
            <span class="meter"><span></span></span>
            <small>목표를 이룰수록 자라요</small>
          </div>
        </div>
      </div>
    </section>

    <section class="features" aria-labelledby="feature-title">
      <h2 id="feature-title">경험 하나가 취업 준비 전체로 이어져요</h2>
      <ul class="feature-grid">
        <li
          v-for="(feature, index) in FEATURES"
          :key="feature.title"
          :class="['feature', `tone-${feature.tone}`]"
        >
          <span class="step">{{ index + 1 }}</span>
          <FolderArt class="feature-art" :item="feature.item" />
          <strong>{{ feature.title }}</strong>
          <span>{{ feature.text }}</span>
        </li>
      </ul>
    </section>
  </div>
</template>

<style scoped>
.start-page {
  overflow-x: hidden;
}
.start {
  position: relative;
  display: grid;
  place-items: center;
  min-height: 100vh;
  min-height: 100svh;
  padding: 3rem 1.25rem 7rem;
  overflow: hidden;
  background:
    radial-gradient(circle at 12% 18%, #fff3d6 0, transparent 32%),
    radial-gradient(circle at 88% 12%, #e6efd6 0, transparent 36%),
    radial-gradient(rgba(88, 120, 63, 0.09) 1.2px, transparent 1.3px) 0 0 / 22px 22px,
    var(--cz-bg);
}
.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(2px);
  opacity: 0.55;
}
.blob-a {
  top: -6rem;
  left: -5rem;
  width: 20rem;
  height: 20rem;
  background: var(--cz-yellow);
}
.blob-b {
  top: 30%;
  right: -7rem;
  width: 22rem;
  height: 22rem;
  background: var(--cz-pink);
  opacity: 0.4;
}
.blob-c {
  bottom: 18%;
  left: 38%;
  width: 9rem;
  height: 9rem;
  background: var(--cz-blue);
  opacity: 0.45;
}
.hills {
  position: absolute;
  inset: auto 0 0;
  width: 100%;
  height: 34%;
}
.hero {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
  align-items: center;
  gap: 2rem;
  width: min(1200px, 100%);
}

/* 왼쪽 글 */
.eyebrow {
  display: inline-flex;
  gap: 0.35rem;
  margin-bottom: 0.9rem;
  border: 1px solid #d5e2c2;
  border-radius: 999px;
  padding: 0.35rem 0.95rem;
  background: rgba(255, 255, 255, 0.8);
  color: var(--cz-green-ink);
  font-size: 0.92rem;
  font-weight: 700;
  box-shadow: 0 4px 14px rgba(88, 120, 63, 0.12);
}
.brand {
  font-family: var(--cz-title-font);
  margin: 0 0 0.25rem;
  color: var(--cz-primary);
  font-size: 1.4rem;
}
.start h1 {
  margin-bottom: 1rem;
  font-size: clamp(2rem, 4.6vw, 3.6rem);
  font-weight: 800;
  line-height: 1.25;
}
.mark {
  background: linear-gradient(transparent 58%, #f9dca4 58%, #f9dca4 92%, transparent 92%);
  padding: 0 0.1em;
}
.lead-text {
  margin-bottom: 1.75rem;
  font-size: 1.15rem;
}
.start-button {
  --bs-btn-font-size: 1.25rem;
  --bs-btn-padding-x: 2.2rem;
  --bs-btn-padding-y: 0.95rem;
  --bs-btn-border-radius: 1rem;
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  box-shadow: 0 10px 24px rgba(70, 98, 48, 0.3);
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.start-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 28px rgba(70, 98, 48, 0.36);
}
.highlights {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 1.75rem 0 0;
  padding: 0;
  list-style: none;
}
.highlights li {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  border-radius: 999px;
  padding: 0.4rem 0.85rem;
  background: #fff;
  color: var(--cz-ink);
  font-size: 0.9rem;
  font-weight: 700;
  box-shadow: 0 2px 10px rgba(70, 55, 40, 0.08);
}
.highlights :deep(svg) {
  color: var(--cz-primary);
}

/* 오른쪽 그림 */
.scene {
  position: relative;
  aspect-ratio: 1 / 0.92;
  width: 100%;
  max-width: 560px;
  justify-self: center;
}
.halo {
  position: absolute;
  inset: 8% 10%;
  border-radius: 50%;
  background: radial-gradient(circle, #fff 0, #eef4e3 55%, #e0ebd0 100%);
  box-shadow: 0 0 0 18px rgba(255, 255, 255, 0.55), 0 0 0 40px rgba(224, 235, 208, 0.35);
}
.mascot {
  position: absolute;
  left: 50%;
  top: 52%;
  width: 52%;
  transform: translate(-50%, -50%);
}
.spark {
  position: absolute;
  color: #e3b24f;
  font-size: 1.6rem;
}
.s1 { top: 6%; left: 22%; }
.s2 { top: 16%; right: 6%; font-size: 1.1rem; color: #d98b80; }
.s3 { bottom: 12%; left: 6%; font-size: 1.3rem; color: #7ea05d; }
.s4 { bottom: 6%; right: 26%; font-size: 1rem; }
.float {
  position: absolute;
  border: 1px solid var(--cz-line);
  border-radius: 1rem;
  padding: 0.75rem 0.9rem;
  background: #fff;
  font-size: 0.85rem;
  box-shadow: 0 12px 28px rgba(70, 55, 40, 0.14);
}
.float p {
  margin: 0;
}
.float-title {
  margin-bottom: 0.35rem !important;
  font-weight: 800;
}
.card-star {
  top: 4%;
  left: 0;
  width: 9.5rem;
}
.star-row {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  margin-top: 0.25rem !important;
  color: var(--cz-muted);
}
.star-row b {
  display: inline-grid;
  place-items: center;
  width: 1.4rem;
  height: 1.4rem;
  border-radius: 0.45rem;
  background: var(--tone-bg);
  color: var(--tone-ink);
  font-size: 0.78rem;
}
.card-dday {
  top: 10%;
  right: 0;
  display: flex;
  align-items: center;
  gap: 0.6rem;
}
.dday {
  border-radius: 0.7rem;
  padding: 0.4rem 0.55rem;
  background: var(--cz-pink);
  color: var(--cz-pink-ink);
  font-family: var(--cz-title-font);
  font-size: 1.15rem;
}
.card-dday small,
.card-grow small {
  color: var(--cz-muted);
}
.card-match {
  bottom: 12%;
  left: 0;
}
.check {
  display: inline-grid;
  place-items: center;
  width: 1.2rem;
  height: 1.2rem;
  border-radius: 50%;
  background: var(--cz-primary);
  color: #fff;
  font-size: 0.7rem;
}
.chip {
  margin-right: 0.25rem;
}
.card-grow {
  right: 0;
  bottom: 2%;
  width: 11rem;
}
.meter {
  display: block;
  height: 0.5rem;
  margin: 0.2rem 0 0.35rem;
  border-radius: 999px;
  background: var(--cz-green);
  overflow: hidden;
}
.meter span {
  display: block;
  width: 68%;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #9cc07a, var(--cz-primary));
}

/* 기능 타일 */
.features {
  padding: 3rem max(1.25rem, calc((100% - 1200px) / 2)) 4.5rem;
  background: linear-gradient(#e0ebd0, var(--cz-bg) 260px);
}
.features h2 {
  margin-bottom: 1.5rem;
  font-family: var(--cz-title-font);
  font-size: clamp(1.4rem, 3vw, 2rem);
  text-align: center;
}
.feature-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 1rem;
  margin: 0;
  padding: 0;
  list-style: none;
}
.feature {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  border-radius: var(--cz-radius);
  padding: 1rem 1rem 1.15rem;
  background: linear-gradient(160deg, var(--tone-soft), var(--tone-bg) 55%, var(--tone-fill));
  color: var(--tone-ink);
  box-shadow: 0 8px 20px rgba(70, 55, 40, 0.1);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.feature:hover {
  transform: translateY(-4px);
  box-shadow: 0 14px 28px rgba(70, 55, 40, 0.16);
}
.feature strong {
  color: var(--cz-ink);
  font-family: var(--cz-title-font);
  font-size: 1.15rem;
  font-weight: 400;
}
.feature > span:last-child {
  font-size: 0.86rem;
  line-height: 1.45;
}
.step {
  position: absolute;
  top: 0.7rem;
  left: 0.8rem;
  display: grid;
  place-items: center;
  width: 1.6rem;
  height: 1.6rem;
  border-radius: 50%;
  background: #fff;
  font-weight: 800;
  font-size: 0.82rem;
}
.feature-art {
  width: 78%;
  margin: 0.3rem auto 0.4rem;
}

@media (prefers-reduced-motion: no-preference) {
  .float {
    animation: bob 6s ease-in-out infinite;
  }
  .card-dday { animation-delay: -1.5s; }
  .card-match { animation-delay: -3s; }
  .card-grow { animation-delay: -4.5s; }
  .spark {
    animation: twinkle 3s ease-in-out infinite;
  }
  .s2 { animation-delay: -1s; }
  .s3 { animation-delay: -2s; }
}
@keyframes bob {
  50% { transform: translateY(-8px); }
}
@keyframes twinkle {
  50% { opacity: 0.35; transform: scale(0.8); }
}

@media (max-width: 1199.98px) {
  .feature-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
@media (max-width: 991.98px) {
  .hero {
    grid-template-columns: 1fr;
    text-align: center;
  }
  .highlights {
    justify-content: center;
  }
  .scene {
    max-width: 460px;
    order: -1;
  }
  .start {
    padding-top: 2rem;
  }
}
@media (max-width: 575.98px) {
  .scene {
    max-width: 340px;
  }
  .float {
    padding: 0.55rem 0.65rem;
    font-size: 0.74rem;
  }
  .card-star,
  .card-grow {
    display: none;
  }
  .card-dday {
    top: 6%;
  }
  .card-match {
    bottom: 6%;
  }
  .feature-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.7rem;
  }
  .feature {
    padding: 0.85rem 0.8rem 1rem;
  }
}
</style>
