<script setup>
import { ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { removeJobBookmark, saveJobBookmark } from '@/api/jobPostings'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'

const props = defineProps({
  jobId: { type: Number, required: true },
  bookmarked: { type: Boolean, default: false },
  compact: { type: Boolean, default: false },
})
const emit = defineEmits(['change'])
const route = useRoute()
const auth = useAuthStore()
const toast = useToastStore()
const busy = ref(false)

async function toggle() {
  if (busy.value) return
  busy.value = true
  try {
    const update = props.bookmarked ? removeJobBookmark : saveJobBookmark
    const { data } = await update(props.jobId)
    emit('change', data.is_bookmarked)
    toast.success(data.is_bookmarked ? '관심 공고에 저장했어요.' : '관심 공고에서 뺐어요.')
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <button
    v-if="auth.isLoggedIn"
    type="button"
    class="btn bookmark-button"
    :class="[bookmarked ? 'btn-dark' : 'btn-outline-dark', compact ? 'btn-sm' : 'btn-lg']"
    aria-label="관심 공고"
    :aria-pressed="bookmarked"
    :title="bookmarked ? '관심 공고 해제' : '관심 공고 저장'"
    :disabled="busy"
    @click="toggle"
  >
    <span class="bookmark-star" aria-hidden="true">{{ bookmarked ? '★' : '☆' }}</span>
    <span v-if="!compact">관심 공고</span>
  </button>
  <RouterLink
    v-else
    :to="{ name: 'login', query: { redirect: route.fullPath } }"
    class="btn btn-outline-dark bookmark-button"
    :class="compact ? 'btn-sm' : 'btn-lg'"
    aria-label="로그인 후 관심 공고 저장"
    title="로그인 후 관심 공고 저장"
  >
    <span class="bookmark-star" aria-hidden="true">☆</span>
    <span v-if="!compact">관심 공고</span>
  </RouterLink>
</template>

<style scoped>
.bookmark-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.35rem;
  flex-shrink: 0;
}
.bookmark-star {
  font-size: 1.2em;
  line-height: 1;
}
</style>
