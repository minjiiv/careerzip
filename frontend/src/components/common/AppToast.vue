<script setup>
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
</script>

<template>
  <div class="toast-area">
    <div
      v-for="item in toast.items"
      :key="item.id"
      :class="['alert', `alert-${item.variant}`, 'shadow-sm', 'py-2', 'px-3', 'mb-2']"
      role="status"
      @click="toast.remove(item.id)"
    >
      {{ item.message }}
    </div>
  </div>
</template>

<style scoped>
.toast-area {
  position: fixed;
  right: 1.5rem;
  bottom: 1.5rem;
  z-index: 1080;
  max-width: 360px;
}
.alert-dark {
  background: var(--cz-ink);
  color: #fff;
}
</style>
