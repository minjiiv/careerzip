<script setup>
import SuitFolder from '@/components/common/SuitFolder.vue'

// 서비스 캐릭터. 의미를 전달하지 않는 장식이라 스크린 리더에서는 숨긴다.
defineProps({ sparkle: { type: Boolean, default: false } }) // 반짝이며 손을 흔든다.
</script>

<template>
  <svg
    viewBox="24 118 208 146"
    fill="none"
    stroke="#3f5a2b"
    stroke-width="4"
    stroke-linejoin="round"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <SuitFolder :mood="sparkle ? 'cheer' : 'smile'" :blush="sparkle" />
    <path v-if="sparkle" d="M196 134l5-13M206 144l12-9M210 157l13-3" />
  </svg>
</template>
