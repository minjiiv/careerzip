<script setup>
import { computed } from 'vue'

// 폴더 캐릭터 뒤에서 식물이 단계별로 자란다. 단계 이름은 옆에 글자로 함께 보여준다.
const props = defineProps({
  level: { type: Number, required: true }, // utils/goals.js의 STAGES 순서
  overall: { type: Number, default: 0 }, // 0~1, 같은 단계 안에서도 조금씩 커진다.
})

// 어린 단계에서는 머리 위 빈 공간을 줄인다.
const TOPS = [110, 100, 55, 40, 5, 0]
const viewBox = computed(() => `0 ${TOPS[props.level]} 240 ${260 - TOPS[props.level]}`)

const transform = computed(() => {
  const scale = 0.7 + 0.3 * props.overall
  return `translate(${120 * (1 - scale)} ${252 * (1 - scale)}) scale(${scale})`
})
</script>

<template>
  <svg
    :viewBox="viewBox"
    fill="none"
    stroke="#3f5a2b"
    stroke-width="4"
    stroke-linejoin="round"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <ellipse cx="120" cy="251" rx="100" ry="7" fill="#dfe8cf" stroke="none" />
    <g class="body" :transform="transform">
      <path
        d="M56 150v-16a10 10 0 0 1 10-10h40a10 10 0 0 1 8 4l8 10h74a10 10 0 0 1 10 10v82a10 10 0 0 1-10 10H66z"
        fill="#c9dbb2"
      />

      <!-- 단계가 바뀌면 새로 그려 자라는 움직임을 보여준다. -->
      <g :key="level" class="plant">
        <ellipse
          v-if="level === 0"
          cx="142"
          cy="154"
          rx="15"
          ry="19"
          fill="#e8c98d"
          transform="rotate(14 142 154)"
        />

        <template v-else-if="level === 1">
          <path d="M142 176v-54" />
          <path d="M142 124c-4-20-20-26-36-24 2 18 16 28 36 24z" fill="#a9c888" />
          <path d="M142 124c2-24 18-34 38-32 0 22-16 36-38 32z" fill="#bdd89c" />
        </template>

        <template v-else-if="level < 5">
          <path d="M142 176C138 140 146 110 142 74" />
          <path d="M141 146c-10-16-28-18-42-10 8 16 26 20 42 10z" fill="#a9c888" />
          <path d="M143 126c10-18 28-20 44-12-8 18-28 24-44 12z" fill="#bdd89c" />
          <path d="M143 104c-10-14-24-16-36-10 6 14 22 20 36 10z" fill="#bdd89c" />

          <path v-if="level === 2" d="M142 76c-10-14-8-30 4-40 12 12 10 30-4 40z" fill="#a9c888" />
          <template v-else-if="level === 3">
            <path
              d="M142 80c-20-4-24-26-12-44 6 6 10 6 12-2 4 8 8 8 14 2 10 20 4 40-14 44z"
              fill="#f2b5ac"
            />
            <path d="M126 70c8 12 24 12 32 0" fill="#a9c888" />
          </template>
          <template v-else>
            <g fill="#f7c3bb">
              <circle cx="142" cy="30" r="16" />
              <circle cx="166" cy="47" r="16" />
              <circle cx="157" cy="75" r="16" />
              <circle cx="127" cy="75" r="16" />
              <circle cx="118" cy="47" r="16" />
            </g>
            <circle cx="142" cy="55" r="15" fill="#f5d58f" />
          </template>
        </template>

        <template v-else>
          <path d="M133 178c3-26 3-46 0-66h18c-3 20-3 40 0 66z" fill="#d3ab7a" />
          <path
            d="M96 118a27 27 0 0 1-8-52 30 30 0 0 1 30-40 32 32 0 0 1 54 2 30 30 0 0 1 24 40 27 27 0 0 1-12 50z"
            fill="#a9c888"
          />
          <g fill="#f5d58f" stroke-width="3">
            <circle cx="112" cy="62" r="8" />
            <circle cx="150" cy="46" r="8" />
            <circle cx="174" cy="82" r="8" />
          </g>
          <g fill="#f2b5ac" stroke-width="3">
            <circle cx="134" cy="88" r="8" />
            <circle cx="106" cy="96" r="7" />
          </g>
          <path d="M210 34l10-12M216 52l14-4M200 20l3-13" />
        </template>
      </g>

      <path
        d="M32 162a10 10 0 0 1 10-10h42a10 10 0 0 1 8 4l9 13h75a10 10 0 0 1 10 10v63a10 10 0 0 1-10 10H42a10 10 0 0 1-10-10z"
        fill="#fff3d9"
      />
      <g v-if="level >= 3" fill="#f7c3bb" stroke="none">
        <ellipse cx="74" cy="221" rx="8" ry="5" />
        <ellipse cx="144" cy="221" rx="8" ry="5" />
      </g>
      <template v-if="level === 0">
        <path d="M80 206q6 5 12 0M126 206q6 5 12 0" />
        <path d="M104 222h10" />
        <path d="M34 128h13l-13 15h13M18 104h9l-9 11h9" stroke-width="3" />
      </template>
      <template v-else-if="level >= 4">
        <path d="M80 208q6-8 12 0M126 208q6-8 12 0" />
        <path d="M98 217q11 15 22 0z" fill="#f2b5ac" />
      </template>
      <template v-else>
        <path d="M87 203v5M131 203v5" stroke-width="5" />
        <path d="M99 218q10 9 20 0" />
      </template>
    </g>
  </svg>
</template>

<style scoped>
.body {
  transition: transform 0.6s ease;
}
.plant {
  transform-origin: 142px 176px;
  animation: grow 0.7s ease-out;
}
@keyframes grow {
  from {
    transform: scaleY(0.3);
  }
  70% {
    transform: scaleY(1.06);
  }
}
@media (prefers-reduced-motion: reduce) {
  .body {
    transition: none;
  }
  .plant {
    animation: none;
  }
}
</style>
