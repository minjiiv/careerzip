<script setup>
import SuitFolder from '@/components/common/SuitFolder.vue'

// 정장을 입은 폴더에서 화면이나 경험 유형에 맞는 물건이 나오는 그림. 색은 바깥 요소의 .tone-*을 따른다.
// item: 경험 분류(EXPERIENCE_CATEGORY) 또는 job, calendar, letter, chat, chart. 그 밖에는 별을 그린다.
defineProps({ item: { type: String, default: 'other' } })
</script>

<template>
  <svg
    viewBox="24 50 208 212"
    fill="none"
    stroke="var(--tone-ink)"
    stroke-width="4"
    stroke-linejoin="round"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <SuitFolder back-fill="var(--tone-bg)" front-fill="#fffaf0" shadow="rgba(70, 55, 40, 0.1)">
      <!-- 물건의 아래쪽(97, 94)을 폴더 사이(130, 178)에 맞추고 키운다. -->
      <g transform="translate(130 178) scale(1.32) translate(-97 -94)" stroke-width="3">
        <g class="item" fill="#fff">
          <template v-if="item === 'project'">
            <rect x="58" y="14" width="78" height="76" rx="8" />
            <path d="M58 32h78M84 46l-10 10 10 10M110 46l10 10-10 10M101 42l-8 28" fill="none" />
          </template>
          <template v-else-if="item === 'internship'">
            <path d="M90 2l7 16 7-16" fill="none" />
            <rect x="68" y="18" width="58" height="76" rx="8" />
            <circle cx="97" cy="44" r="10" fill="var(--tone-fill)" />
            <path d="M80 72a17 17 0 0 1 34 0z" fill="var(--tone-fill)" />
          </template>
          <template v-else-if="item === 'club'">
            <circle cx="70" cy="40" r="12" />
            <path d="M48 90a22 32 0 0 1 44 0z" />
            <circle cx="126" cy="40" r="12" />
            <path d="M104 90a22 32 0 0 1 44 0z" />
            <circle cx="98" cy="28" r="15" fill="var(--tone-fill)" />
            <path d="M70 92a28 42 0 0 1 56 0z" fill="var(--tone-fill)" />
          </template>
          <template v-else-if="item === 'parttime'">
            <path d="M122 38h10a13 13 0 0 1 0 26h-10" fill="none" />
            <path d="M66 28h58v62H66z" />
            <path d="M66 46h58" fill="none" />
            <path d="M82 18c-5-6 5-8 0-15M106 18c-5-6 5-8 0-15" fill="none" />
          </template>
          <template v-else-if="item === 'award'">
            <path d="M74 20H56c0 20 8 28 22 30M120 20h18c0 20-8 28-22 30" fill="none" />
            <path d="M73 10h48v30a24 24 0 0 1-48 0z" fill="var(--tone-fill)" />
            <path d="M91 64h12v28H91z" />
            <path d="M97 20l4 8 8 1-6 6 2 8-8-4-8 4 2-8-6-6 8-1z" />
          </template>
          <template v-else-if="item === 'education'">
            <path
              d="M97 30c-12-10-28-12-44-8v62c16-4 32-2 44 8 12-10 28-12 44-8V22c-16-4-32-2-44 8z"
            />
            <path d="M97 30v60M66 38c7-1 13 0 19 3M109 41c6-3 12-4 19-3" fill="none" />
          </template>
          <template v-else-if="item === 'volunteer'">
            <path
              d="M97 88C66 66 54 52 57 35c3-18 28-22 40-3 12-19 37-15 40 3 3 17-9 31-40 53z"
              fill="var(--tone-fill)"
            />
            <path d="M70 38c0-7 4-11 10-12" fill="none" stroke="#fff" />
          </template>
          <template v-else-if="item === 'job'">
            <path d="M113 58l22 26" stroke-width="11" />
            <circle cx="93" cy="36" r="30" />
            <circle cx="93" cy="28" r="9" fill="var(--tone-fill)" />
            <path d="M76 52a17 15 0 0 1 34 0z" fill="var(--tone-fill)" />
          </template>
          <template v-else-if="item === 'calendar'">
            <rect x="60" y="16" width="74" height="76" rx="9" />
            <path d="M60 25a9 9 0 0 1 9-9h56a9 9 0 0 1 9 9v13H60z" fill="var(--tone-fill)" />
            <path d="M79 9v13M115 9v13M84 60l9 9 18-18" fill="none" />
          </template>
          <template v-else-if="item === 'letter'">
            <path d="M62 10h50l18 18v64H62z" />
            <path d="M112 10v18h18M74 38h32M74 52h22" fill="none" />
            <path d="M100 74l34-38 11 10-34 38-14 4z" fill="var(--tone-fill)" />
          </template>
          <template v-else-if="item === 'chat'">
            <path d="M90 38h50a8 8 0 0 1 8 8v28a8 8 0 0 1-8 8h-8v14l-16-14H90z" />
            <path
              d="M52 8h54a8 8 0 0 1 8 8v32a8 8 0 0 1-8 8H78L62 70V56H52a8 8 0 0 1-8-8V16a8 8 0 0 1 8-8z"
              fill="var(--tone-fill)"
            />
            <path d="M60 27h38M60 39h24" fill="none" />
          </template>
          <template v-else-if="item === 'chart'">
            <rect x="60" y="50" width="20" height="44" rx="4" />
            <rect x="87" y="32" width="20" height="62" rx="4" fill="var(--tone-fill)" />
            <rect x="114" y="12" width="20" height="82" rx="4" />
          </template>
          <path
            v-else
            d="M97 6l12 25 27 4-20 19 5 27-24-13-24 13 5-27-20-19 27-4z"
            fill="var(--tone-fill)"
          />
        </g>
      </g>
    </SuitFolder>
  </svg>
</template>

<style scoped>
.item {
  transition: transform 0.25s ease;
}
</style>
