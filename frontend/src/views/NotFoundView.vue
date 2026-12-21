<script setup>
import { RouterLink } from 'vue-router'
import FolderMascot from '@/components/common/FolderMascot.vue'
</script>

<template>
  <section class="panel narrow text-center py-5">
    <FolderMascot class="mascot mb-3" />
    <h1 class="page-title mb-3">페이지를 찾을 수 없어요</h1>
    <RouterLink to="/" class="btn btn-dark">홈으로</RouterLink>
  </section>
</template>

<style scoped>
.mascot {
  width: 9rem;
}
</style>
