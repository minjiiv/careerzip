<script setup>
import HillScene from '@/components/common/HillScene.vue'

// 언덕 배경 가운데에 상자 하나만 놓는 화면(로그인, 준비 중, 404)
defineProps({ wide: { type: Boolean, default: false } })
</script>

<template>
  <section class="scene full-bleed tone-green">
    <HillScene />
    <div :class="['panel box', { wide }]"><slot /></div>
  </section>
</template>

<style scoped>
.scene {
  position: relative;
  display: grid;
  place-items: center;
  min-height: calc(100svh - 4.5rem);
  margin-block: -1.5rem;
  padding: 2rem 0.75rem;
  overflow: hidden;
  background: linear-gradient(100deg, var(--cz-bg) 8%, var(--tone-soft) 45%, var(--tone-bg));
}
.box {
  position: relative;
  width: min(440px, 100%);
  padding: 2rem;
  box-shadow: 0 14px 40px rgba(70, 55, 40, 0.12);
}
.box.wide {
  width: min(640px, 100%);
}
</style>
