<script setup>
// 배너 뒤에 깔리는 언덕. 부모는 position: relative와 overflow: hidden이어야 하고, 색은 .tone-*을 따른다.
</script>

<template>
  <svg class="hills" viewBox="0 0 1440 300" preserveAspectRatio="none" aria-hidden="true">
    <path d="M560 300C720 130 900 70 1080 96s260 90 360 60v144z" fill="var(--tone-bg)" />
    <path
      d="M820 300c120-90 250-120 380-104s180 30 240 10v94z"
      fill="var(--tone-fill)"
      opacity="0.6"
    />
  </svg>
</template>

<style scoped>
.hills {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 100%;
  height: 72%;
}
@media (max-width: 767.98px) {
  .hills {
    height: 45%;
  }
}
</style>
