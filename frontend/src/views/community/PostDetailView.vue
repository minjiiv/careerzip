<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import {
  fetchPost,
  deletePost,
  fetchComments,
  createComment,
  updateComment,
  deleteComment,
} from '@/api/posts'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { useQuerySync } from '@/composables/useQuerySync'
import { canEdit, canDelete, postCategoryLabel, postCategoryTone } from '@/utils/community'
import { formatDateTime } from '@/utils/date'
import { listReturn } from '@/utils/listReturn'
import { parseError } from '@/utils/errors'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'
import CommentList from '@/components/community/CommentList.vue'
import CommentForm from '@/components/community/CommentForm.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const toast = useToastStore()
const { state: filters, apply } = useQuerySync({ comment_page: '1', returnTo: '' })
const backTo = computed(() => listReturn(route.query.returnTo, '/community'))
const post = ref(null)
const comments = ref([])
const count = ref(0)
const loading = ref(true)
const error = ref('')
const busy = ref(false)
const editingId = ref(null)
const editErrors = ref({})
const createErrors = ref({})
const formKey = ref(0)
const confirmPost = ref(false)
const deletingId = ref(null)
let requestId = 0

async function load() {
  if (route.name !== 'post-detail') return
  const current = ++requestId
  loading.value = true
  error.value = ''
  editingId.value = null
  try {
    const [postResponse, commentResponse] = await Promise.all([
      fetchPost(route.params.id),
      fetchComments(route.params.id, { page: filters.comment_page }),
    ])
    if (current !== requestId) return
    post.value = postResponse.data
    comments.value = commentResponse.data.results
    count.value = commentResponse.data.count
  } catch (cause) {
    if (current !== requestId) return
    if (cause.response?.status === 404 && filters.comment_page !== '1')
      return apply({ comment_page: '1' })
    error.value = parseError(cause).message
  } finally {
    if (current === requestId) loading.value = false
  }
}
watch(() => [route.params.id, route.query.comment_page], load, { immediate: true })

async function removePost() {
  busy.value = true
  try {
    await deletePost(post.value.id)
    toast.success('게시글을 삭제했어요.')
    router.replace(backTo.value)
  } catch (cause) {
    toast.error(parseError(cause).message)
  } finally {
    busy.value = false
    confirmPost.value = false
  }
}

async function addComment(payload) {
  busy.value = true
  createErrors.value = {}
  try {
    await createComment(post.value.id, payload)
    formKey.value += 1
    toast.success('댓글을 등록했어요.')
    const page = String(Math.max(1, Math.ceil((count.value + 1) / 20)))
    if (page === filters.comment_page) await load()
    else apply({ comment_page: page })
  } catch (cause) {
    const parsed = parseError(cause)
    createErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    busy.value = false
  }
}

async function saveComment(id, payload) {
  busy.value = true
  editErrors.value = {}
  try {
    const { data } = await updateComment(post.value.id, id, payload)
    comments.value = comments.value.map((item) => (item.id === id ? data : item))
    editingId.value = null
    toast.success('댓글을 수정했어요.')
  } catch (cause) {
    const parsed = parseError(cause)
    editErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    busy.value = false
  }
}

async function removeComment() {
  busy.value = true
  try {
    await deleteComment(post.value.id, deletingId.value)
    toast.success('댓글을 삭제했어요.')
    const page = String(
      Math.min(Number(filters.comment_page), Math.max(1, Math.ceil((count.value - 1) / 20))),
    )
    if (page === filters.comment_page) await load()
    else apply({ comment_page: page })
  } catch (cause) {
    toast.error(parseError(cause).message)
  } finally {
    busy.value = false
    deletingId.value = null
  }
}
</script>

<template>
  <LoadingSkeleton v-if="loading" />
  <template v-else-if="error">
    <RouterLink :to="backTo" class="back-link">← 커뮤니티</RouterLink>
    <div class="panel mt-3" role="alert">
      <p>{{ error }}</p>
      <button class="btn btn-outline-dark" @click="load">다시 시도</button>
    </div>
  </template>
  <template v-else-if="post">
    <article class="mb-4">
      <PageBanner
        :title="post.title"
        :description="`${post.author.username} · ${formatDateTime(post.created_at)}`"
        :tone="postCategoryTone(post.category)"
        :back-to="backTo"
        back-label="커뮤니티"
      >
        <template #eyebrow>
          <span class="tone-badge bg-white">{{ postCategoryLabel(post.category) }}</span>
        </template>
        <template #art><FolderArt item="chat" /></template>
      </PageBanner>
      <div class="panel narrow">
        <p class="post-body">{{ post.body }}</p>
        <div class="d-flex gap-2">
          <RouterLink
            v-if="canEdit(post, auth.user)"
            :to="{ name: 'post-edit', params: { id: post.id }, query: { returnTo: backTo } }"
            class="btn btn-outline-dark btn-sm"
            >게시글 수정</RouterLink
          >
          <button
            v-if="canDelete(post, auth.user)"
            class="btn btn-outline-danger btn-sm"
            :disabled="busy"
            @click="confirmPost = true"
          >
            게시글 삭제
          </button>
        </div>
      </div>
    </article>
    <section class="panel narrow" aria-label="댓글">
      <h2 class="h5 fw-bold">댓글 {{ count }}개</h2>
      <CommentList
        :comments="comments"
        :user="auth.user"
        :editing-id="editingId"
        :errors="editErrors"
        :busy="busy"
        @edit="
          (id) => {
            editingId = id
            editErrors = {}
          }
        "
        @save="saveComment"
        @cancel="editingId = null"
        @delete="(id) => (deletingId = id)"
      />
      <p v-if="!comments.length" class="text-muted-cz">첫 댓글을 남겨 보세요.</p>
      <PaginationBar
        :page="Number(filters.comment_page)"
        :count="count"
        @change="(page) => apply({ comment_page: String(page) })"
      />
      <CommentForm
        v-if="auth.isLoggedIn"
        :key="formKey"
        class="mt-4"
        :errors="createErrors"
        :busy="busy"
        @submit="addComment"
      />
      <p v-else class="mt-3">
        <RouterLink :to="{ name: 'login', query: { redirect: route.fullPath } }"
          >로그인 후 댓글 작성</RouterLink
        >
      </p>
    </section>
  </template>
  <ConfirmModal
    :show="confirmPost"
    title="게시글을 삭제할까요?"
    message="게시글과 댓글이 함께 삭제되며 되돌릴 수 없어요."
    :busy="busy"
    @confirm="removePost"
    @cancel="confirmPost = false"
  />
  <ConfirmModal
    :show="deletingId !== null"
    title="댓글을 삭제할까요?"
    :busy="busy"
    @confirm="removeComment"
    @cancel="deletingId = null"
  />
</template>

<style scoped>
.post-body {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
</style>
