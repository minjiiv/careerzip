export const POST_CATEGORY = [
  { value: 'information', label: '취업 정보', tone: 'green' },
  { value: 'review', label: '후기', tone: 'yellow' },
  { value: 'question', label: '질문', tone: 'pink' },
  { value: 'free', label: '자유', tone: 'gray' },
]

export const postCategoryLabel = (value) =>
  POST_CATEGORY.find((item) => item.value === value)?.label ?? value
export const postCategoryTone = (value) =>
  POST_CATEGORY.find((item) => item.value === value)?.tone ?? 'gray'
export const canEdit = (item, user) => !!user && item?.author?.id === user.id
export const canDelete = (item, user) => canEdit(item, user) || !!user?.is_staff
