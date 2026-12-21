<script setup>
import { onMounted, reactive, ref } from 'vue'
import { fetchProfile, updateProfile } from '@/api/profile'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'
import AppIcon from '@/components/common/AppIcon.vue'
import TagInput from '@/components/common/TagInput.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'

const auth = useAuthStore()
const toast = useToastStore()

const loading = ref(true)
const busy = ref(false)
const errors = ref({})
const form = reactive({ major: '', target_role: '', skills: [], certificates: [], goal: '' })

function fill(data) {
  form.major = data.major ?? ''
  form.target_role = data.target_role ?? ''
  form.skills = [...(data.skills ?? [])]
  form.certificates = [...(data.certificates ?? [])]
  form.goal = data.goal ?? ''
}

onMounted(async () => {
  try {
    const { data } = await fetchProfile()
    fill(data)
    auth.setUser(data)
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    loading.value = false
  }
})

async function onSubmit() {
  busy.value = true
  errors.value = {}
  try {
    const { data } = await updateProfile({ ...form })
    fill(data)
    auth.setUser(data)
    toast.success('프로필을 저장했어요.')
  } catch (error) {
    const parsed = parseError(error)
    errors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <PageBanner
    title="마이페이지"
    description="희망 직무와 기술을 입력하면 채용공고 추천에 사용돼요."
  >
    <template #art><FolderArt item="internship" /></template>
  </PageBanner>
  <section class="narrow">
    <LoadingSkeleton v-if="loading" :rows="4" />

    <form v-else class="panel" novalidate @submit.prevent="onSubmit">
      <div class="d-flex align-items-center gap-3 border-bottom pb-4 mb-4">
        <span class="icon-box tone-green rounded-circle"><AppIcon name="user" /></span>
        <div>
          <span class="text-muted-cz small d-block">아이디</span>
          <strong class="fs-5">{{ auth.user?.username }}</strong>
        </div>
      </div>
      <div class="row g-3 mb-3">
        <div class="col-md-6">
          <label for="profile-major" class="form-label">전공</label>
          <input
            id="profile-major"
            v-model.trim="form.major"
            class="form-control"
            :class="{ 'is-invalid': errors.major }"
            maxlength="100"
            placeholder="예: 산업공학"
          />
          <div class="invalid-feedback">{{ errors.major }}</div>
        </div>
        <div class="col-md-6">
          <label for="profile-role" class="form-label">희망 직무</label>
          <input
            id="profile-role"
            v-model.trim="form.target_role"
            class="form-control"
            :class="{ 'is-invalid': errors.target_role }"
            maxlength="100"
            placeholder="예: 백엔드 개발, 생산관리"
          />
          <div class="invalid-feedback">{{ errors.target_role }}</div>
        </div>
      </div>
      <div class="mb-3">
        <label for="profile-skills" class="form-label">기술</label>
        <TagInput
          v-model="form.skills"
          input-id="profile-skills"
          placeholder="예: Python 입력 후 Enter"
        />
        <div v-if="errors.skills" class="text-danger small mt-1">{{ errors.skills }}</div>
      </div>
      <div class="mb-3">
        <label for="profile-certs" class="form-label">자격증</label>
        <TagInput
          v-model="form.certificates"
          input-id="profile-certs"
          placeholder="예: 정보처리기사 입력 후 Enter"
        />
        <div v-if="errors.certificates" class="text-danger small mt-1">
          {{ errors.certificates }}
        </div>
      </div>
      <div class="mb-4">
        <label for="profile-goal" class="form-label">취업 목표</label>
        <input
          id="profile-goal"
          v-model.trim="form.goal"
          class="form-control"
          :class="{ 'is-invalid': errors.goal }"
          maxlength="255"
          placeholder="예: 2027년 상반기 공공기관 IT 직무 입사"
        />
        <div class="invalid-feedback">{{ errors.goal }}</div>
      </div>
      <div class="text-end">
        <button type="submit" class="btn btn-dark" :disabled="busy">
          {{ busy ? '저장 중…' : '저장' }}
        </button>
      </div>
    </form>
  </section>
</template>
