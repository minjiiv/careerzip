import { defineStore } from 'pinia'
import { ref } from 'vue'

let nextId = 1

export const useToastStore = defineStore('toast', () => {
  const items = ref([])

  function show(message, variant = 'dark', duration = 3000) {
    const id = nextId++
    items.value.push({ id, message, variant })
    setTimeout(() => remove(id), duration)
  }

  function remove(id) {
    items.value = items.value.filter((item) => item.id !== id)
  }

  return {
    items,
    show,
    remove,
    success: (message) => show(message, 'success'),
    error: (message) => show(message, 'danger', 4000),
  }
})
