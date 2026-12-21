<script setup>
import FolderMascot from '@/components/common/FolderMascot.vue'

defineProps({
  message: { type: String, required: true },
  actionLabel: { type: String, default: '' },
})
const emit = defineEmits(['action'])
</script>

<template>
  <div class="empty-state text-center py-5">
    <FolderMascot class="mascot mb-3" />
    <p class="text-muted-cz mb-3">{{ message }}</p>
    <button v-if="actionLabel" type="button" class="btn btn-dark" @click="emit('action')">
      {{ actionLabel }}
    </button>
  </div>
</template>

<style scoped>
.empty-state {
  border: 1px dashed #d8d1c5;
  border-radius: var(--cz-radius);
  background: #fff;
}
.mascot {
  width: 6rem;
}
</style>
