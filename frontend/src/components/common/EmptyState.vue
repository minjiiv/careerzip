<script setup>
defineProps({
  message: { type: String, required: true },
  actionLabel: { type: String, default: '' },
})
const emit = defineEmits(['action'])
</script>

<template>
  <div class="empty-state text-center py-5">
    <p class="text-muted-cz mb-3">{{ message }}</p>
    <button v-if="actionLabel" type="button" class="btn btn-dark" @click="emit('action')">
      {{ actionLabel }}
    </button>
  </div>
</template>

<style scoped>
.empty-state {
  border: 1px dashed var(--cz-line);
  border-radius: 0.5rem;
}
</style>
