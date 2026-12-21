<script setup>
import { RouterLink } from 'vue-router'
import HillScene from '@/components/common/HillScene.vue'

// 화면 맨 위의 배너. 배경은 화면 끝까지 이어지고 글은 본문과 줄이 맞는다.
defineProps({
  title: { type: String, required: true },
  count: { type: Number, default: null },
  description: { type: String, default: '' },
  tone: { type: String, default: 'green' },
  backTo: { type: String, default: '' },
  backLabel: { type: String, default: '' },
})
</script>

<template>
  <section :class="['banner full-bleed', `tone-${tone}`]">
    <HillScene />
    <div class="edge inner">
      <div class="text">
        <RouterLink v-if="backTo" :to="backTo" class="back-link">← {{ backLabel }}</RouterLink>
        <div v-if="$slots.eyebrow" class="eyebrow"><slot name="eyebrow" /></div>
        <h1 class="page-title">
          {{ title }}<small v-if="count !== null">{{ count }}건</small>
        </h1>
        <p v-if="description" class="description">{{ description }}</p>
        <div v-if="$slots.default" class="extra"><slot /></div>
      </div>
      <div v-if="$slots.art" class="art"><slot name="art" /></div>
    </div>
  </section>
</template>

<style scoped>
.banner {
  position: relative;
  margin-top: -1.5rem;
  margin-bottom: 2rem;
  overflow: hidden;
  background: linear-gradient(100deg, var(--cz-bg) 8%, var(--tone-soft) 45%, var(--tone-bg));
}
.inner {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 2rem;
  min-height: 15rem;
  padding-block: 1.75rem;
}
.text {
  flex: 1 1 auto;
  min-width: 0;
  max-width: 44rem;
}
.back-link {
  display: inline-block;
  margin-bottom: 0.75rem;
}
.eyebrow {
  margin-bottom: 0.6rem;
}
h1.page-title {
  font-size: clamp(1.8rem, 3.6vw, 2.7rem);
  line-height: 1.25;
  overflow-wrap: anywhere;
}
.page-title small {
  color: var(--tone-ink);
  background: #fff;
}
.description {
  margin: 0.6rem 0 0;
  color: #574f49;
  font-size: 1.05rem;
}
.extra {
  margin-top: 1.25rem;
}
.art {
  flex: 0 0 auto;
  width: 13rem;
  margin-right: 3%;
}
@media (max-width: 767.98px) {
  .inner {
    min-height: 0;
    padding-block: 1.25rem 1.5rem;
  }
  .art {
    position: absolute;
    top: 0.75rem;
    right: 0.75rem;
    width: 6rem;
    margin: 0;
  }
  /* 글이 그림과 겹치지 않게 한다. */
  .inner:has(.art) .back-link,
  .inner:has(.art) .eyebrow,
  .inner:has(.art) .page-title,
  .inner:has(.art) .description {
    margin-right: 7rem;
  }
}
</style>
