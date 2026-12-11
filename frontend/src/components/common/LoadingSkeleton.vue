<script setup>
defineProps({ rows: { type: Number, default: 3 } })
</script>

<template>
  <div class="placeholder-glow">
    <div v-for="n in rows" :key="n" class="mb-3">
      <span class="placeholder col-4 mb-2"></span>
      <span class="placeholder col-12"></span>
      <span class="placeholder col-8"></span>
    </div>
  </div>
</template>
