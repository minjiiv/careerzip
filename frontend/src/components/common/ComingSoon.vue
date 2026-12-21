<script setup>
import FolderMascot from '@/components/common/FolderMascot.vue'
import SceneBox from '@/components/common/SceneBox.vue'

defineProps({
  title: { type: String, required: true },
  note: { type: String, default: '' },
})
</script>

<template>
  <SceneBox wide class="text-center">
    <FolderMascot class="mascot mb-3" />
    <h1 class="page-title mb-3">{{ title }}</h1>
    <p class="text-muted-cz mb-1">준비 중인 화면이에요.</p>
    <p v-if="note" class="text-muted-cz small">{{ note }}</p>
  </SceneBox>
</template>

<style scoped>
.mascot {
  width: 9rem;
}
</style>
