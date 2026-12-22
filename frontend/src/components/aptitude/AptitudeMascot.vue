<script setup>
import { computed } from 'vue'
import SuitFolder from '@/components/common/SuitFolder.vue'
import { TYPES } from '@/utils/aptitude'

// 성향 유형별 색과 상징을 단 폴더 캐릭터. 장식이라 스크린 리더에서는 숨긴다.
const props = defineProps({ type: { type: String, required: true } })

const info = computed(() => TYPES[props.type] ?? TYPES.I)

// 배지(가운데 160, 128) 안의 상징. fill이 있으면 면으로, 없으면 선으로 그린다.
const SYMBOLS = {
  R: { d: 'M151 137l11-11M162 126a6 6 0 1 0 5-8' },
  I: { d: 'M163 124a6 6 0 1 1-12 0 6 6 0 0 1 12 0zM161.5 128.5l6 6' },
  A: { d: 'M160 117l3 7 7 .5-5.5 4.5 2 7-6.5-4-6.5 4 2-7-5.5-4.5 7-.5z', fill: true },
  S: {
    d: 'M160 137s-9-5.5-9-11a4.5 4.5 0 0 1 9-1.5 4.5 4.5 0 0 1 9 1.5c0 5.5-9 11-9 11z',
    fill: true,
  },
  E: { d: 'M154 138v-20M154 119h12l-3 4 3 4h-12' },
  C: { d: 'M153 121h3M159 121h8M153 128h3M159 128h8M153 135h3M159 135h8' },
}
const symbol = computed(() => SYMBOLS[props.type] ?? SYMBOLS.I)
</script>

<template>
  <svg
    viewBox="24 104 208 160"
    fill="none"
    stroke="#3f5a2b"
    stroke-width="4"
    stroke-linejoin="round"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <SuitFolder
      mood="cheer"
      blush
      :back-fill="info.colors.back"
      :front-fill="info.colors.front"
      :shadow="info.colors.back"
    >
      <circle cx="160" cy="128" r="17" :fill="info.colors.badge" stroke="#fff" stroke-width="3" />
      <path :d="symbol.d" stroke="#fff" stroke-width="2.6" :fill="symbol.fill ? '#fff' : 'none'" />
    </SuitFolder>
    <path d="M196 134l5-13M206 144l12-9M210 157l13-3" />
  </svg>
</template>
