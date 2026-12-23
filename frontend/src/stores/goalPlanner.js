import { computed, reactive, shallowRef, watch } from 'vue'
import { defineStore } from 'pinia'
import { fetchGoalPlanner, saveGoalPlanner } from '@/api/goalPlanner'
import { useAuthStore } from '@/stores/auth'
import { isUntouchedSamplePlanner } from '@/utils/goals'

export const emptyPlanner = () => ({
  nextId: 1,
  routines: [],
  checks: {},
  goals: [],
  weekGoals: [],
  bonus: 0,
  reviews: {},
  goalHours: '',
  companies: [],
})

function readLocal(key) {
  try {
    return JSON.parse(localStorage.getItem(key))
  } catch {
    return null
  }
}

function restoreData(saved) {
  if (Array.isArray(saved?.goals) && Array.isArray(saved?.routines)) {
    return { ...emptyPlanner(), ...saved }
  }
  return null
}

function canRestoreLegacy(remote, legacy) {
  if (!remote.data) return true
  const hasRecords =
    legacy.goals.length ||
    legacy.weekGoals.length ||
    legacy.routines.length ||
    legacy.companies.length ||
    legacy.goalHours ||
    legacy.bonus ||
    Object.keys(legacy.reviews).length ||
    Object.values(legacy.checks).some((ids) => ids.length)
  // The first address may have imported only the unedited examples. A real
  // record from another address may replace those examples before any server edits.
  return (
    remote.revision === 1 &&
    hasRecords &&
    isUntouchedSamplePlanner(remote.data) &&
    !isUntouchedSamplePlanner(legacy)
  )
}

export const useGoalPlannerStore = defineStore('goalPlanner', () => {
  const auth = useAuthStore()
  const current = shallowRef(null)

  function rememberDraft(state) {
    try {
      const raw = JSON.stringify({ revision: state.revision, data: state.data })
      localStorage.setItem(state.draftKey, raw)
      state.draftRaw = raw
      state.backedUp = true
    } catch {
      state.backedUp = false
    }
  }

  function clearDraft(state) {
    try {
      if (localStorage.getItem(state.draftKey) === state.draftRaw) {
        localStorage.removeItem(state.draftKey)
      }
    } catch {
      // A later retry can recognize the same payload if the draft cannot be removed.
    }
    state.draftRaw = null
    state.backedUp = false
  }

  async function save(state) {
    if (state.saving || state.conflict !== null || !state.dirty) return
    state.saving = true
    state.error = ''
    try {
      while (current.value === state && state.dirty) {
        const change = state.change
        const snapshot = JSON.parse(JSON.stringify(state.data))
        const { data: result } = await saveGoalPlanner(state.userId, snapshot, state.revision)
        state.revision = result.revision
        state.dirty = change !== state.change
        if (state.dirty) rememberDraft(state)
        else clearDraft(state)
      }
    } catch (error) {
      if (error.response?.status === 409) state.conflict = error.response.data.revision
      else state.error = 'save'
    } finally {
      state.saving = false
    }
  }

  async function load(state, discardDraft = false) {
    if (state.loading || state.saving) return
    state.loading = true
    state.error = ''
    try {
      const { data: remote } = await fetchGoalPlanner(state.userId)
      if (current.value !== state) return

      if (discardDraft) clearDraft(state)
      const draft = discardDraft ? null : readLocal(state.draftKey)
      const restoredDraft = restoreData(draft?.data)
      const legacy = !discardDraft && restoreData(readLocal(`cz-goals-${state.userId}`))
      const importLegacy = !restoredDraft && legacy && canRestoreLegacy(remote, legacy)
      state.data = restoredDraft || (importLegacy ? legacy : remote.data || emptyPlanner())
      state.revision = restoredDraft ? draft.revision : remote.revision
      state.conflict = null
      state.dirty = Boolean(restoredDraft || importLegacy)
      if (state.dirty) {
        rememberDraft(state)
        void save(state)
      }
    } catch {
      state.error = 'load'
    } finally {
      state.loading = false
    }
  }

  watch(
    () => auth.user?.id,
    (userId) => {
      current.value = userId
        ? reactive({
            userId,
            data: null,
            revision: 0,
            change: 0,
            draftKey: `cz-goals-pending-${userId}`,
            draftRaw: null,
            backedUp: false,
            dirty: false,
            loading: false,
            saving: false,
            conflict: null,
            error: '',
          })
        : null
      if (current.value) void load(current.value)
    },
    { immediate: true, flush: 'sync' },
  )

  function persist() {
    const state = current.value
    if (!state?.data) return
    state.change++
    state.dirty = true
    rememberDraft(state)
    void save(state)
  }

  async function refresh() {
    const state = current.value
    if (!state?.data || state.loading || state.dirty) return
    try {
      const { data: remote } = await fetchGoalPlanner(state.userId)
      if (current.value === state && !state.loading && !state.dirty && remote.revision > state.revision) {
        state.data = remote.data
        state.revision = remote.revision
      }
    } catch {
      // Keep the last server record visible if this background check fails.
    }
  }

  function retry() {
    const state = current.value
    if (!state) return
    if (state.error === 'load') void load(state, state.conflict !== null)
    else void save(state)
  }

  function restoreServerRecord() {
    if (current.value) void load(current.value, true)
  }

  function saveOverConflict() {
    const state = current.value
    if (!state || state.conflict === null || state.loading) return
    state.revision = state.conflict
    state.conflict = null
    rememberDraft(state)
    void save(state)
  }

  return {
    data: computed(() => current.value?.data ?? null),
    loading: computed(() => current.value?.loading ?? false),
    saving: computed(() => current.value?.saving ?? false),
    error: computed(() => current.value?.error ?? ''),
    conflict: computed(() => current.value !== null && current.value.conflict !== null),
    backedUp: computed(() => current.value?.backedUp ?? false),
    persist,
    refresh,
    retry,
    restoreServerRecord,
    saveOverConflict,
  }
})
