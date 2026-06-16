<template>
  <div class="leaf-wrap" aria-hidden="true">
    <svg
      v-for="i in 8"
      :key="i"
      class="leaf"
      :style="leafStyle(i)"
      viewBox="0 0 30 50"
      xmlns="http://www.w3.org/2000/svg"
    >
      <path d="M15 5 Q28 25 15 45 Q2 25 15 5Z" fill="#0077B6" opacity="0.30" />
      <line x1="15" y1="5" x2="15" y2="45" stroke="#97CBE0" stroke-width="1" opacity="0.40" />
    </svg>
  </div>
</template>

<script setup>
function leafStyle(i) {
  return {
    left: `${(i * 13) % 100}%`,
    animationDelay: `${(i * 0.9).toFixed(1)}s`,
    animationDuration: `${7 + (i % 3)}s`,
    width: `${18 + (i % 3) * 6}px`
  }
}
</script>

<style scoped>
.leaf-wrap {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}
.leaf {
  position: absolute;
  top: -50px;
  animation: leafFall linear infinite;
}
@keyframes leafFall {
  0%   { top: -50px; transform: rotate(0deg) translateX(0); opacity: 0.8; }
  100% { top: 110%; transform: rotate(180deg) translateX(-15px); opacity: 0; }
}
</style>
