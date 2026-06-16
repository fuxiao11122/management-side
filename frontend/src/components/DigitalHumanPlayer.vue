<template>
  <div class="dh-player" :class="`theme-${sceneStore.currentTheme}`">
    <canvas ref="particleCanvas" class="particle-canvas"/>

    <!-- Live2D 2D数字人 -->
    <div class="avatar-stage">
      <Live2DAvatar
        ref="avatarRef"
        :model-path="modelPath"
        :emotion="emotion"
        :is-speaking="isSpeaking"
      />
    </div>

    <!-- 说话波形 -->
    <div v-if="isSpeaking" class="wave-bar">
      <span v-for="i in 5" :key="i" :style="{ animationDelay: `${(i-1)*0.12}s` }"/>
    </div>

    <!-- 情绪标签 -->
    <transition name="fade">
      <div v-if="emotionLabel" class="emotion-badge">{{ emotionLabel }}</div>
    </transition>

    <!-- 状态角标 -->
    <div class="status-badge" :class="statusClass">
      <span class="dot"/>{{ statusText }}
    </div>

    <LotusDecoration v-if="sceneStore.activeTheme.decoration === 'lotus'"/>
    <LeafDecoration  v-else-if="sceneStore.activeTheme.decoration === 'leaf'"/>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useSceneStore } from '@/stores/scene'
import Live2DAvatar    from './Live2DAvatar.vue'
import LotusDecoration from './decorations/LotusDecoration.vue'
import LeafDecoration  from './decorations/LeafDecoration.vue'

const props = defineProps({
  isSpeaking: { type: Boolean, default: false },
  emotion:    { type: String,  default: 'neutral' },
})

const sceneStore  = useSceneStore()
const avatarRef   = ref(null)
const particleCanvas = ref(null)
let particleTimer = null

// 模型路径（与 public/live2d/ 对应）
const modelPath = '/live2d/hiyori_free_zh/hiyori_free_zh/runtime/hiyori_free_t08.model3.json'

// ── emotion label ─────────────────────────────────────────────
const emotionTextMap = {
  happy:'😊 开心', excited:'🤩 兴奋', neutral:'',
  curious:'🤔 好奇', empathetic:'🥺 关切', apologetic:'😅 抱歉',
}
const emotionLabel = computed(() => emotionTextMap[props.emotion] || '')

const statusText = computed(() =>
  props.isSpeaking ? '正在讲解' : (sceneStore.isSessionActive ? '等待提问' : '待机中'))
const statusClass = computed(() => ({
  'status-active':   sceneStore.isSessionActive && !props.isSpeaking,
  'status-speaking': props.isSpeaking,
  'status-idle':     !sceneStore.isSessionActive,
}))

// ── speak via TTS blob URL ────────────────────────────────────
async function speak(audioUrl) {
  return avatarRef.value?.speak(audioUrl)
}

defineExpose({ speak })

// ── particles ─────────────────────────────────────────────────
function initParticles() {
  const canvas = particleCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  canvas.width  = canvas.offsetWidth
  canvas.height = canvas.offsetHeight
  const color = sceneStore.activeColors.accent || '#97CBE0'
  const pts = Array.from({ length: 25 }, () => ({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    r: Math.random() * 2.5 + 0.6,
    dx: (Math.random() - 0.5) * 0.3,
    dy: -Math.random() * 0.5 - 0.1,
    a: Math.random() * 0.4 + 0.15,
  }))
  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    pts.forEach(p => {
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
      ctx.fillStyle = color + Math.floor(p.a * 255).toString(16).padStart(2, '0')
      ctx.fill()
      p.x += p.dx; p.y += p.dy
      if (p.y < 0) { p.y = canvas.height; p.x = Math.random() * canvas.width }
    })
    particleTimer = requestAnimationFrame(draw)
  }
  draw()
}

onMounted  (() => initParticles())
onUnmounted(() => { if (particleTimer) cancelAnimationFrame(particleTimer) })
watch(() => sceneStore.currentTheme, () => {
  if (particleTimer) cancelAnimationFrame(particleTimer)
  initParticles()
})
</script>

<style scoped lang="scss">
.dh-player {
  position: relative; width: 100%; height: 100%;
  border-radius: 16px; overflow: hidden;
  display: flex; align-items: flex-end; justify-content: center;
  background: var(--bg, #030C1E);
}
.particle-canvas {
  position: absolute; inset: 0; width: 100%; height: 100%;
  pointer-events: none; z-index: 1;
}
.avatar-stage {
  position: absolute; inset: 0; z-index: 2;
}
.wave-bar {
  position: absolute; bottom: 24px; left: 50%; transform: translateX(-50%);
  display: flex; gap: 4px; align-items: flex-end; z-index: 10;
  span {
    display: block; width: 4px; background: var(--accent, #97CBE0);
    border-radius: 2px; animation: wave 0.6s ease-in-out infinite alternate;
    &:nth-child(1){height:10px} &:nth-child(2){height:18px} &:nth-child(3){height:26px}
    &:nth-child(4){height:18px} &:nth-child(5){height:10px}
  }
}
.emotion-badge {
  position: absolute; bottom: 62px; left: 50%; transform: translateX(-50%);
  z-index: 10; background: rgba(0,0,0,0.5); backdrop-filter: blur(6px);
  border: 1px solid rgba(255,255,255,0.15); border-radius: 20px;
  padding: 4px 14px; font-size: 13px; color: #fff; white-space: nowrap;
}
.status-badge {
  position: absolute; top: 16px; right: 16px; z-index: 10;
  display: flex; align-items: center; gap: 6px;
  padding: 4px 12px; border-radius: 20px; font-size: 12px; backdrop-filter: blur(8px);
  .dot { width: 7px; height: 7px; border-radius: 50%; }
  &.status-idle    { background:rgba(0,0,0,.4); color:#aaa; .dot{background:#666} }
  &.status-active  { background:rgba(0,200,100,.15); color:#52E5A0; .dot{background:#52E5A0; animation:blink 1.2s infinite} }
  &.status-speaking{ background:rgba(0,64,152,.15); color:#97CBE0; .dot{background:#97CBE0; animation:blink 0.6s infinite} }
}
.fade-enter-active, .fade-leave-active { transition: opacity .4s; }
.fade-enter-from,  .fade-leave-to      { opacity: 0; }
@keyframes wave  { from{transform:scaleY(.45)} to{transform:scaleY(1.5)} }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.3} }
</style>
