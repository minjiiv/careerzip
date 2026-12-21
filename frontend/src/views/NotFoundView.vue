<script setup>
import { RouterLink } from 'vue-router'
import FolderMascot from '@/components/common/FolderMascot.vue'
import SceneBox from '@/components/common/SceneBox.vue'
</script>

<template>
  <SceneBox wide class="text-center">
    <FolderMascot class="mascot mb-3" />
    <h1 class="page-title mb-3">페이지를 찾을 수 없어요</h1>
    <RouterLink to="/" class="btn btn-dark">홈으로</RouterLink>
  </SceneBox>
</template>

<style scoped>
.mascot {
  width: 9rem;
}
</style>
