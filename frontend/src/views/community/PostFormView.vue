<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { createPost, fetchPost, updatePost } from '@/api/posts'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { canEdit } from '@/utils/community'
import { parseError } from '@/utils/errors'
import { listReturn } from '@/utils/listReturn'
import { useUnsavedGuard } from '@/composables/useUnsavedGuard'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import PostForm from '@/components/community/PostForm.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const toast = useToastStore()
const editing = computed(() => route.name === 'post-edit')
const post = ref(null)
const loading = ref(true)
const error = ref('')
const busy = ref(false)
const errors = ref({})
const dirty = ref(false)
const { asking, answer } = useUnsavedGuard(dirty)
const backTo = computed(() => listReturn(route.query.returnTo, '/community'))
let requestId = 0

async function load() {
  if (!['post-create', 'post-edit'].includes(route.name)) return
  const current = ++requestId
  loading.value = true
  post.value = null
  error.value = ''
  errors.value = {}
  try {
    if (editing.value) {
      const { data } = await fetchPost(route.params.id)
      if (current !== requestId) return
      if (!canEdit(data, auth.user)) {
        toast.error('작성자만 게시글을 수정할 수 있어요.')
        return router.replace({
          name: 'post-detail',
          params: { id: data.id },
          query: { returnTo: backTo.value },
        })
      }
      post.value = data
    }
  } catch (cause) {
    if (current === requestId) error.value = parseError(cause).message
  } finally {
    if (current === requestId) loading.value = false
  }
}
watch(() => [route.name, route.params.id], load, { immediate: true })

function cancel() {
  router.push(
    editing.value
      ? { name: 'post-detail', params: { id: route.params.id }, query: { returnTo: backTo.value } }
      : backTo.value,
  )
}

async function save(payload) {
  busy.value = true
  errors.value = {}
  try {
    const { data } = editing.value
      ? await updatePost(post.value.id, payload)
      : await createPost(payload)
    dirty.value = false
    toast.success('게시글을 저장했어요.')
    router.push({ name: 'post-detail', params: { id: data.id }, query: { returnTo: backTo.value } })
  } catch (cause) {
    const parsed = parseError(cause)
    errors.value = parsed.fields
    toast.error(parsed.message)
    if (
      [403, 404].includes(cause.response?.status) &&
      cause.response?.data?.code !== 'csrf_failed' &&
      cause.response?.data?.code !== 'not_authenticated'
    )
      cancel()
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <PageBanner
    :title="editing ? '게시글 수정' : '글쓰기'"
    :back-to="backTo"
    back-label="커뮤니티"
    tone="blue"
  >
    <template #art><FolderArt item="chat" /></template>
  </PageBanner>
  <LoadingSkeleton v-if="loading" />
  <div v-else-if="error" class="panel" role="alert">
    <p>{{ error }}</p>
    <button class="btn btn-outline-dark" @click="load">다시 시도</button>
  </div>
  <PostForm
    v-else
    :key="`${route.name}-${route.params.id ?? 'new'}`"
    class="panel narrow"
    :initial="post"
    :errors="errors"
    :busy="busy"
    @dirty="dirty = $event"
    @submit="save"
    @cancel="cancel"
  />
  <ConfirmModal
    :show="asking"
    title="저장하지 않은 내용이 있어요"
    message="지금 이동하면 작성 중인 게시글이 사라져요."
    confirm-label="저장하지 않고 이동"
    @confirm="answer(true)"
    @cancel="answer(false)"
  />
</template>
