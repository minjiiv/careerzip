<script setup>
import { computed } from 'vue'
import { labelOf, STATUS_VARIANT } from '@/utils/constants'

const props = defineProps({
  kind: { type: String, default: 'status' }, // status | outcome
  value: { type: String, default: '' },
})

const label = computed(() => labelOf(props.kind, props.value))
const variant = computed(() => STATUS_VARIANT[props.value] ?? 'secondary')
</script>

<template>
  <span :class="['badge', 'rounded-pill', `text-bg-${variant}`]">{{ label }}</span>
</template>
