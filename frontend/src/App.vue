<script setup>
import { RouterView } from 'vue-router'
import AppHeader from '@/components/common/AppHeader.vue'
import AppToast from '@/components/common/AppToast.vue'
</script>

<template>
  <AppHeader />
  <main class="container py-4">
    <RouterView />
  </main>
  <AppToast />
</template>
