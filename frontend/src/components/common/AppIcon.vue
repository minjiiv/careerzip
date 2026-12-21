<script setup>
// 화면에서 함께 쓰는 선 아이콘. 옆에 항상 글자가 있으므로 장식으로 처리한다.
defineProps({ name: { type: String, required: true } })

const PATHS = {
  layers: ['M12 3 3 8l9 5 9-5z', 'M3 12l9 5 9-5', 'M3 16l9 5 9-5'],
  calendar: [
    'M5 5h14a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z',
    'M4 10h16M8 3v4M16 3v4',
  ],
  check: ['M12 3a9 9 0 1 0 9 9', 'M8.5 12l2.5 2.5L20 6'],
  note: [
    'M14 20H6a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h11a1 1 0 0 1 1 1v5',
    'M8 8h7M8 12h4',
    'M13 17l6-6 2 2-6 6-3 1z',
  ],
  wand: ['M4 20 14 10M12 8l4 4', 'M17 3v4M15 5h4M20 11v3M18.5 12.5h3M9 3v3M7.5 4.5h3'],
  chat: [
    'M5 5h14a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-8l-5 4v-4H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z',
    'M8 9h8M8 12h5',
  ],
  chevron: ['M9 5l7 7-7 7'],
  user: ['M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M4.5 20a7.5 7.5 0 0 1 15 0'],
}
</script>

<template>
  <svg
    class="app-icon"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path v-for="path in PATHS[name]" :key="path" :d="path" />
  </svg>
</template>

<style scoped>
.app-icon {
  width: 1em;
  height: 1em;
  flex-shrink: 0;
}
</style>
