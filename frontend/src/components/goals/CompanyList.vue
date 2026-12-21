<script setup>
import { computed, nextTick, reactive, ref } from 'vue'
import { COMPANY_TYPE, companyType } from '@/utils/goals'

const props = defineProps({ companies: { type: Array, required: true } })
const emit = defineEmits(['save', 'remove'])

const blank = () => ({ id: null, name: '', type: COMPANY_TYPE[0].value, role: '', memo: '' })
const form = reactive(blank())
const showForm = ref(false)
const nameInput = ref(null)

const summary = computed(() =>
  COMPANY_TYPE.map((type) => ({
    label: type.label,
    count: props.companies.filter((item) => item.type === type.value).length,
  }))
    .filter((item) => item.count)
    .map((item) => `${item.label} ${item.count}`)
    .join(' · '),
)

async function openForm(company) {
  Object.assign(form, blank(), company)
  showForm.value = true
  await nextTick()
  nameInput.value?.focus()
}

function onSubmit() {
  const name = form.name.trim()
  if (!name) return
  emit('save', { ...form, name, role: form.role.trim(), memo: form.memo.trim() })
  showForm.value = false
}
</script>

<template>
  <section aria-label="목표 기업">
    <div class="d-flex justify-content-between align-items-center gap-2 mb-3">
      <span class="text-muted-cz">{{ summary || '가고 싶은 기업을 모아 보세요.' }}</span>
      <button
        v-if="!showForm"
        type="button"
        class="btn btn-dark btn-sm text-nowrap"
        @click="openForm()"
      >
        + 기업 추가
      </button>
    </div>

    <form v-if="showForm" class="company-form mb-3" @submit.prevent="onSubmit">
      <div class="row g-3 mb-3">
        <div class="col-sm-4">
          <label for="company-name" class="form-label">
            기업 이름 <span class="text-danger">*</span>
          </label>
          <input
            id="company-name"
            ref="nameInput"
            v-model="form.name"
            class="form-control"
            maxlength="100"
            required
          />
        </div>
        <div class="col-sm-4">
          <label for="company-type" class="form-label">구분</label>
          <select id="company-type" v-model="form.type" class="form-select">
            <option v-for="type in COMPANY_TYPE" :key="type.value" :value="type.value">
              {{ type.label }}
            </option>
          </select>
        </div>
        <div class="col-sm-4">
          <label for="company-role" class="form-label">희망 직무</label>
          <input id="company-role" v-model="form.role" class="form-control" maxlength="100" />
        </div>
        <div class="col-12">
          <label for="company-memo" class="form-label">메모</label>
          <input
            id="company-memo"
            v-model="form.memo"
            class="form-control"
            maxlength="200"
            placeholder="예: 어학 기준과 가점 확인하기"
          />
        </div>
      </div>
      <div class="d-flex justify-content-end gap-2">
        <button type="button" class="btn btn-outline-secondary" @click="showForm = false">
          취소
        </button>
        <button type="submit" class="btn btn-dark">기업 저장</button>
      </div>
    </form>

    <ul v-if="companies.length" class="companies">
      <li v-for="company in companies" :key="company.id">
        <div class="flex-grow-1">
          <span :class="['tone-badge', `tone-${companyType(company.type).tone}`]">
            {{ companyType(company.type).label }}
          </span>
          <strong class="d-block mt-2">{{ company.name }}</strong>
          <span v-if="company.role" class="small">{{ company.role }}</span>
          <p v-if="company.memo" class="text-muted-cz small mb-0">{{ company.memo }}</p>
        </div>
        <div class="actions">
          <button
            type="button"
            class="btn btn-link btn-sm p-0"
            :aria-label="`${company.name} 수정`"
            @click="openForm(company)"
          >
            수정
          </button>
          <button
            type="button"
            class="btn-close"
            :aria-label="`${company.name} 삭제`"
            @click="emit('remove', company.id)"
          ></button>
        </div>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.company-form {
  padding: 1.25rem;
  border-radius: 0.9rem;
  background: #faf7f1;
}
.companies {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(17rem, 100%), 1fr));
  gap: 0.75rem;
  margin: 0;
  padding: 0;
  list-style: none;
}
.companies li {
  display: flex;
  gap: 0.75rem;
  padding: 1rem 1.1rem;
  border: 1px solid var(--cz-line);
  border-radius: 0.9rem;
  overflow-wrap: anywhere;
}
.actions {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  align-self: flex-start;
  gap: 0.6rem;
}
.actions .btn-close {
  font-size: 0.6rem;
  opacity: 0.35;
}
.actions .btn-close:hover,
.actions .btn-close:focus-visible {
  opacity: 1;
}
</style>
