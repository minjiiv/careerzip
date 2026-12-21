<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/common/AppIcon.vue'

// 제목 아래에 카드를 한 줄로 늘어놓고 옆으로 넘겨 보는 목록. 카드는 <li>로 넣는다.
const props = defineProps({
  title: { type: String, required: true },
  note: { type: String, default: '' },
  to: { type: String, default: '' },
  linkLabel: { type: String, default: '전체 보기' },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  retryLabel: { type: String, default: '다시 시도' },
  count: { type: Number, required: true }, // 0이면 empty 슬롯을 보여준다.
})
defineEmits(['retry'])

const track = ref(null)
const canPrev = ref(false)
const canNext = ref(false)
let observer = null

function update() {
  const el = track.value
  canPrev.value = Boolean(el) && el.scrollLeft > 4
  canNext.value = Boolean(el) && el.scrollLeft + el.clientWidth < el.scrollWidth - 4
}

function move(direction) {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  track.value.scrollBy({
    left: direction * track.value.clientWidth * 0.75,
    behavior: reduced ? 'auto' : 'smooth',
  })
}

onMounted(() => {
  observer = new ResizeObserver(update)
  watch(
    [track, () => props.count],
    async () => {
      observer.disconnect()
      if (track.value) observer.observe(track.value)
      await nextTick()
      update()
    },
    { immediate: true },
  )
})
onBeforeUnmount(() => observer?.disconnect())
</script>

<template>
  <section class="poster-row full-bleed" :aria-label="title">
    <div class="edge head">
      <div>
        <h2>{{ title }}</h2>
        <p v-if="note" class="text-muted-cz small mb-0">{{ note }}</p>
      </div>
      <RouterLink v-if="to" :to="to" class="more">
        {{ linkLabel }} <AppIcon name="chevron" />
      </RouterLink>
    </div>

    <div v-if="loading" class="edge placeholder-glow loading" role="status">
      <span class="visually-hidden">{{ title }} 불러오는 중</span>
      <span v-for="n in 5" :key="n" class="placeholder"></span>
    </div>
    <div v-else-if="error" class="edge mt-3" role="alert">
      <p>{{ error }}</p>
      <button type="button" class="btn btn-outline-dark btn-sm" @click="$emit('retry')">
        {{ retryLabel }}
      </button>
    </div>
    <div v-else-if="!count" class="edge mt-3"><slot name="empty" /></div>
    <div v-else class="viewport">
      <button
        v-show="canPrev"
        type="button"
        class="arrow prev"
        :aria-label="`${title} 이전`"
        @click="move(-1)"
      >
        <AppIcon name="chevron" />
      </button>
      <ul ref="track" class="track" @scroll.passive="update">
        <slot />
      </ul>
      <button
        v-show="canNext"
        type="button"
        class="arrow next"
        :aria-label="`${title} 다음`"
        @click="move(1)"
      >
        <AppIcon name="chevron" />
      </button>
    </div>
  </section>
</template>

<style scoped>
.poster-row {
  margin-bottom: 2.25rem;
}
.head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.4rem;
}
h2 {
  margin: 0;
  font-size: 1.45rem;
  font-weight: 800;
}
.more {
  display: inline-flex;
  align-items: center;
  gap: 0.15rem;
  flex-shrink: 0;
  font-size: 0.92rem;
  font-weight: 600;
  text-decoration: none;
}
.loading {
  display: flex;
  gap: 1rem;
  padding-block: 0.6rem;
  overflow: hidden;
}
.loading .placeholder {
  flex: 0 0 13rem;
  height: 12rem;
  border-radius: var(--cz-radius);
  background: var(--cz-line);
}
.viewport {
  position: relative;
}
/* 커진 카드가 잘리지 않게 위아래에 여유를 둔다. */
.track {
  display: flex;
  gap: 1rem;
  margin: 0;
  padding: 0.6rem var(--edge);
  overflow-x: auto;
  list-style: none;
  scroll-padding-inline: var(--edge);
  scroll-snap-type: x proximity;
  scrollbar-width: none;
}
.track::-webkit-scrollbar {
  display: none;
}
.track > :slotted(li) {
  flex-shrink: 0;
  scroll-snap-align: start;
}
.arrow {
  position: absolute;
  top: calc(50% - 1.5rem);
  z-index: 3;
  display: grid;
  place-items: center;
  width: 3rem;
  height: 3rem;
  border: 1px solid var(--cz-line);
  border-radius: 50%;
  background: #fff;
  color: var(--cz-green-ink);
  font-size: 1.4rem;
  box-shadow: 0 4px 14px rgba(70, 55, 40, 0.18);
}
.arrow:hover {
  background: var(--cz-green);
}
.prev {
  left: 1.25rem;
  transform: rotate(180deg);
}
.next {
  right: 1.25rem;
}
/* 손가락으로 넘기는 화면에서는 버튼이 카드를 가리지 않게 숨긴다. */
@media (hover: none), (max-width: 575.98px) {
  .arrow {
    display: none;
  }
}
</style>
