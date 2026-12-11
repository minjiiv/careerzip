<script setup>
defineProps({
  show: { type: Boolean, default: false },
  title: { type: String, default: '삭제할까요?' },
  message: { type: String, default: '' },
  confirmLabel: { type: String, default: '삭제' },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['confirm', 'cancel'])
</script>

<template>
  <div v-if="show" class="modal d-block" tabindex="-1" role="dialog" @click.self="emit('cancel')">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">{{ title }}</h5>
        </div>
        <div v-if="message" class="modal-body">
          <p class="mb-0">{{ message }}</p>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-outline-secondary" @click="emit('cancel')">
            취소
          </button>
          <button type="button" class="btn btn-danger" :disabled="busy" @click="emit('confirm')">
            {{ confirmLabel }}
          </button>
        </div>
      </div>
    </div>
  </div>
  <div v-if="show" class="modal-backdrop show"></div>
</template>
