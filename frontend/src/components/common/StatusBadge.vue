<script setup>
import { computed } from 'vue'
import { labelOf, STATUS_TONE } from '@/utils/constants'

const props = defineProps({
  kind: { type: String, default: 'status' }, // status | outcome
  value: { type: String, default: '' },
})

const label = computed(() => labelOf(props.kind, props.value))
const tone = computed(() => STATUS_TONE[props.value] ?? 'gray')
</script>

<template>
  <span :class="['tone-badge', `tone-${tone}`]">{{ label }}</span>
</template>
