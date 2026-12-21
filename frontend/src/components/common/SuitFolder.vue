<script setup>
// 정장을 입은 폴더 캐릭터의 몸. <svg> 안에 넣어 쓰고, 슬롯에 넣은 그림은 두 폴더 사이에 꽂힌다.
// 폴더와 얼굴의 선 색은 바깥 <svg>의 stroke를 따른다. 그림 크기는 가로 27~228, 세로 136~261이다.
defineProps({
  mood: { type: String, default: 'smile' }, // smile | sleep | cheer(활짝 웃으며 손을 든다)
  blush: { type: Boolean, default: false },
  backFill: { type: String, default: '#c9dbb2' },
  frontFill: { type: String, default: '#fff3d9' },
  shadow: { type: String, default: '#d5e2c2' },
})

const ARMS = {
  smile: 'M173 214q14 8 30-2M61 214q-14 4-19 12',
  sleep: 'M173 214q14 8 30-2M61 214q-14 4-19 12',
  cheer: 'M173 214q14 8 30-2M61 214q-14-4-19-20',
}
</script>

<template>
  <g>
    <ellipse cx="120" cy="254" rx="92" ry="7" :fill="shadow" stroke="none" />

    <!-- 뒤쪽 폴더 -->
    <path
      d="M84 160v-14a8 8 0 0 1 8-8h28a8 8 0 0 1 6 3l7 8h47a8 8 0 0 1 8 8v66a8 8 0 0 1-8 8H92z"
      :fill="backFill"
    />

    <slot />

    <!-- 다리와 구두 -->
    <path d="M98 238v11M136 238v11" stroke="#33415c" stroke-width="9" />
    <path
      d="M86 253a8 7 0 0 1 16 0zM132 253a8 7 0 0 1 16 0z"
      fill="#8a6a4f"
      stroke="#5b4636"
      stroke-width="3"
    />

    <!-- 팔: 재킷 뒤에서 나온다. -->
    <path :d="ARMS[mood]" stroke="#33415c" stroke-width="13" />
    <path :d="ARMS[mood]" stroke="#4d6288" stroke-width="7" />

    <!-- 앞쪽 폴더 -->
    <path
      d="M62 164a8 8 0 0 1 8-8h30a8 8 0 0 1 6 3l7 9h51a8 8 0 0 1 8 8v56a8 8 0 0 1-8 8H70a8 8 0 0 1-8-8z"
      :fill="frontFill"
    />

    <!-- 셔츠, 재킷, 넥타이 -->
    <path d="M97 205h40l-20 30z" fill="#fff" stroke-width="3" />
    <path
      d="M62 209l35-4 20 30 20-30 35 4v23a8 8 0 0 1-8 8H70a8 8 0 0 1-8-8z"
      fill="#4d6288"
      stroke="#33415c"
      stroke-width="3.5"
    />
    <path
      d="M97 205l-9 11 8 3-4 5 25 11zM137 205l9 11-8 3 4 5-25 11z"
      fill="#5f77a1"
      stroke="#33415c"
      stroke-width="2.5"
    />
    <path d="M113 212l-4 13 8 8 8-8-4-13z" fill="#d9675c" stroke="#8c332b" stroke-width="2.5" />
    <path d="M111 205h12l-2 7h-8z" fill="#d9675c" stroke="#8c332b" stroke-width="2.5" />
    <path d="M150 217h9" stroke="#fff" stroke-width="3" stroke-linecap="butt" />

    <!-- 서류가방과 손 -->
    <g stroke-width="3">
      <path d="M197 217v-5a4 4 0 0 1 4-4h9a4 4 0 0 1 4 4v5" stroke="#5b4636" />
      <rect x="185" y="217" width="41" height="29" rx="5" fill="#b98554" stroke="#5b4636" />
      <path d="M185 229h41" stroke="#5b4636" />
      <rect x="201" y="225" width="9" height="8" rx="2" fill="#f5d58f" stroke="#5b4636" />
    </g>
    <circle cx="205" cy="208" r="6" :fill="frontFill" stroke-width="3" />
    <circle cx="40" :cy="mood === 'cheer' ? 188 : 232" r="6" :fill="frontFill" stroke-width="3" />

    <!-- 얼굴 -->
    <g v-if="blush" fill="#f7c3bb" stroke="none">
      <ellipse cx="82" cy="193" rx="7" ry="4.5" />
      <ellipse cx="152" cy="193" rx="7" ry="4.5" />
    </g>
    <template v-if="mood === 'sleep'">
      <path d="M88 183q6 5 12 0M134 183q6 5 12 0" />
      <path d="M112 195h10" />
      <path d="M40 140h13l-13 15h13M24 116h9l-9 11h9" stroke-width="3" />
    </template>
    <template v-else-if="mood === 'cheer'">
      <path d="M88 184q6-8 12 0M134 184q6-8 12 0" />
      <path d="M107 190q10 13 20 0z" fill="#f2b5ac" stroke-width="3.5" />
    </template>
    <template v-else>
      <path d="M94 180v5M140 180v5" stroke-width="5" />
      <path d="M108 191q9 8 18 0" />
    </template>
  </g>
</template>
