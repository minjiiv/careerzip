<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { fetchPosts } from '@/api/posts'
import { useQuerySync } from '@/composables/useQuerySync'
import { useAuthStore } from '@/stores/auth'
import { parseError } from '@/utils/errors'
import { formatDateTime } from '@/utils/date'
import { postCategoryLabel, postCategoryTone } from '@/utils/community'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'

const route = useRoute()
const auth = useAuthStore()
const { state: filters, apply } = useQuerySync({ q: '', page: '1' })
const searchText = ref(filters.q)
const items = ref([])
const count = ref(0)
const loading = ref(true)
const error = ref('')
let requestId = 0

async function load() {
  if (route.name !== 'posts') return
  const current = ++requestId
  loading.value = true
  error.value = ''
  try {
    const { data } = await fetchPosts({ q: filters.q || undefined, page: filters.page })
    if (current !== requestId) return
    items.value = data.results
    count.value = data.count
  } catch (cause) {
    if (current !== requestId) return
    if (cause.response?.status === 404 && filters.page !== '1') return apply({ page: '1' })
    error.value = parseError(cause).message
  } finally {
    if (current === requestId) loading.value = false
  }
}
watch(() => route.query, load, { immediate: true })
watch(
  () => filters.q,
  (q) => {
    searchText.value = q
  },
)
</script>

<template>
  <PageBanner
    title="커뮤니티"
    :count="count"
    description="취업 정보와 후기를 나누고, 궁금한 걸 물어봐요."
    tone="blue"
  >
    <RouterLink v-if="auth.isLoggedIn" to="/community/new" class="btn btn-dark btn-lg"
      >글쓰기</RouterLink
    >
    <RouterLink
      v-else
      :to="{ name: 'login', query: { redirect: '/community/new' } }"
      class="btn btn-dark btn-lg"
      >로그인 후 글쓰기</RouterLink
    >
    <template #art><FolderArt item="chat" /></template>
  </PageBanner>
  <form
    class="d-flex gap-2 mb-4"
    role="search"
    @submit.prevent="apply({ q: searchText.trim(), page: '1' })"
  >
    <input
      v-model="searchText"
      type="search"
      class="form-control"
      aria-label="게시글 검색"
      placeholder="제목·본문 검색"
    />
    <button type="submit" class="btn btn-outline-dark text-nowrap">검색</button>
  </form>
  <LoadingSkeleton v-if="loading" />
  <div v-else-if="error" class="panel" role="alert">
    <p>{{ error }}</p>
    <button class="btn btn-outline-dark" @click="load">다시 시도</button>
  </div>
  <EmptyState
    v-else-if="!items.length && filters.q"
    message="조건에 맞는 게시글이 없어요."
    action-label="검색 초기화"
    @action="apply({ q: '', page: '1' })"
  />
  <EmptyState v-else-if="!items.length" message="아직 게시글이 없어요. 첫 이야기를 나눠 보세요." />
  <template v-else>
    <ul class="card-grid">
      <li
        v-for="post in items"
        :key="post.id"
        :class="['post-item lift', `tone-${postCategoryTone(post.category)}`]"
      >
        <span class="tone-badge">{{ postCategoryLabel(post.category) }}</span>
        <h2 class="h5 my-3">
          <RouterLink :to="`/community/${post.id}`" class="title-link stretched-link">{{
            post.title
          }}</RouterLink>
        </h2>
        <p class="small text-muted-cz mt-auto mb-0">
          {{ post.author.username }} · {{ formatDateTime(post.created_at) }}
        </p>
      </li>
    </ul>
    <PaginationBar
      :page="Number(filters.page)"
      :count="count"
      @change="(page) => apply({ page: String(page) })"
    />
  </template>
</template>

<style scoped>
.post-item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  min-height: 10.5rem;
  padding: 1.2rem;
  border: 1px solid var(--cz-line);
  border-top: 6px solid var(--tone-fill);
  border-radius: var(--cz-radius);
  background: #fff;
  overflow-wrap: anywhere;
}
</style>
