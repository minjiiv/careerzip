<script setup>
// 경험을 나타내는 폴더 그림. 색은 바깥 요소의 .tone-* 클래스를 따른다.
</script>

<template>
  <svg class="folder" viewBox="0 0 48 40" aria-hidden="true">
    <path
      d="M2 7a4 4 0 0 1 4-4h11l5 5h20a4 4 0 0 1 4 4v21a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4z"
      fill="var(--tone-fill)"
      stroke="var(--tone-ink)"
      stroke-opacity="0.35"
      stroke-width="1.5"
    />
  </svg>
</template>

<style scoped>
.folder {
  flex: 0 0 2.75rem;
  width: 2.75rem;
  height: 2.3rem;
}
</style>
