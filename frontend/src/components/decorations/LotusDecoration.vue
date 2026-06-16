<template>
  <!-- 佛教主题：飘落莲花花瓣装饰 -->
  <div class="lotus-wrap" aria-hidden="true">
    <svg
      v-for="i in 8"
      :key="i"
      class="petal"
      :style="petalStyle(i)"
      viewBox="0 0 40 60"
      xmlns="http://www.w3.org/2000/svg"
    >
      <ellipse cx="20" cy="30" rx="10" ry="20" fill="#004098" opacity="0.30" />
      <ellipse cx="20" cy="30" rx="6" ry="14" fill="#97CBE0" opacity="0.22" />
    </svg>
  </div>
</template>

<script setup>
function petalStyle(i) {
  const left = (i * 13) % 100
  const delay = (i * 0.7).toFixed(1)
  const size = 20 + (i % 3) * 8
  return {
    left: `${left}%`,
    width: `${size}px`,
    animationDelay: `${delay}s`,
    animationDuration: `${6 + (i % 4)}s`
  }
}
</script>

<style scoped>
.lotus-wrap {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}
.petal {
  position: absolute;
  top: -60px;
  animation: fall linear infinite;
}
@keyframes fall {
  0%   { top: -60px; transform: rotate(0deg) translateX(0); opacity: 0.8; }
  100% { top: 110%; transform: rotate(360deg) translateX(20px); opacity: 0; }
}
</style>
