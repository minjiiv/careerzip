<script setup>
defineProps({
  title: { type: String, required: true },
  note: { type: String, default: '' },
})
</script>

<template>
  <section class="text-center py-5">
    <h1 class="page-title mb-3">{{ title }}</h1>
    <p class="text-muted-cz mb-1">준비 중인 화면이에요.</p>
    <p v-if="note" class="text-muted-cz small">{{ note }}</p>
  </section>
</template>
