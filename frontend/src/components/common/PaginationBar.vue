<script setup>
import { computed } from 'vue'

const props = defineProps({
  page: { type: Number, required: true },
  count: { type: Number, required: true },
  pageSize: { type: Number, default: 20 }, // 서버 PAGE_SIZE와 같게
})
const emit = defineEmits(['change'])

const totalPages = computed(() => Math.max(1, Math.ceil(props.count / props.pageSize)))
</script>

<template>
  <nav v-if="totalPages > 1" class="d-flex justify-content-center align-items-center gap-3 mt-4">
    <button
      type="button"
      class="btn btn-outline-secondary btn-sm"
      :disabled="page <= 1"
      @click="emit('change', page - 1)"
    >
      이전
    </button>
    <span class="text-muted-cz">{{ page }} / {{ totalPages }}</span>
    <button
      type="button"
      class="btn btn-outline-secondary btn-sm"
      :disabled="page >= totalPages"
      @click="emit('change', page + 1)"
    >
      다음
    </button>
  </nav>
</template>
