<script setup>
import { RouterView, useRoute } from 'vue-router'
import AppHeader from '@/components/common/AppHeader.vue'
import AppToast from '@/components/common/AppToast.vue'

const route = useRoute()
</script>

<template>
  <!-- 첫 화면이 정해지기 전에는 메뉴를 그리지 않는다. -->
  <AppHeader v-if="route.matched.length && !route.meta.bare" />
  <main :class="{ 'container py-4': !route.meta.bare }">
    <RouterView />
  </main>
  <AppToast />
</template>
