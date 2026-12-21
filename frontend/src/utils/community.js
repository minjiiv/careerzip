export const POST_CATEGORY = [
  { value: 'information', label: '취업 정보' },
  { value: 'review', label: '후기' },
  { value: 'question', label: '질문' },
  { value: 'free', label: '자유' },
]

export const postCategoryLabel = (value) =>
  POST_CATEGORY.find((item) => item.value === value)?.label ?? value
export const canEdit = (item, user) => !!user && item?.author?.id === user.id
export const canDelete = (item, user) => canEdit(item, user) || !!user?.is_staff
