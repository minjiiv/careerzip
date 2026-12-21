<script setup>
// 서비스 캐릭터. 의미를 전달하지 않는 장식이라 스크린 리더에서는 숨긴다.
defineProps({ sparkle: { type: Boolean, default: false } })
</script>

<template>
  <svg
    viewBox="0 0 240 190"
    fill="none"
    stroke="#3f5a2b"
    stroke-width="4"
    stroke-linejoin="round"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <g transform="rotate(6 120 95)">
      <path
        d="M58 52V30a10 10 0 0 1 10-10h42a10 10 0 0 1 8 4l8 11h70a10 10 0 0 1 10 10v92a10 10 0 0 1-10 10h-20z"
        fill="#c9dbb2"
      />
      <path
        d="M24 62a10 10 0 0 1 10-10h46a10 10 0 0 1 8 4l9 12h76a10 10 0 0 1 10 10v84a10 10 0 0 1-10 10H34a10 10 0 0 1-10-10z"
        fill="#fff3d9"
      />
      <path d="M84 112v5M124 112v5M94 128q10 10 20 0" stroke-width="5" />
    </g>
    <path v-if="sparkle" d="M212 22l3-16M222 34l13-13M226 48l12-5" />
  </svg>
</template>
