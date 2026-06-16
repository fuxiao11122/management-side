<template>
  <div ref="wrap" class="live2d-wrap">
    <canvas ref="canvas" class="live2d-canvas" />
    <transition name="fade">
      <div v-if="loading" class="l2d-loading">
        <div class="spin-ring" />
        <span>数字人加载中…</span>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as PIXI from 'pixi.js'
import { Live2DModel } from 'pixi-live2d-display/cubism4'

// 强制 WebGL 1（Cubism 渲染器直接操作 framebuffer，WebGL 2 下 PIXI 的 MSAA 中间缓冲会导致渲染丢失）
PIXI.settings.PREFER_ENV = PIXI.ENV.WEBGL_LEGACY

// 把 PIXI Ticker 注册给 live2d-display
Live2DModel.registerTicker(PIXI.Ticker)

const props = defineProps({
  modelPath: { type: String, default: '/live2d/model/xxxx.model3.json' },
  emotion:   { type: String, default: 'neutral' },
  isSpeaking:{ type: Boolean, default: false },
})

const wrap   = ref(null)
const canvas = ref(null)
const loading = ref(true)

let app    = null
let model  = null
let currentEmotion = 'neutral'

// ── audio ──────────────────────────────────────────────────────
let audioCtx  = null
let curSrc    = null
let animId    = null
const SMOOTH  = 0.6

// ── mouth parameter name（Cubism 4 通用）──────────────────────
const MOUTH_PARAM = 'ParamMouthOpenY'

// ── emotion → parameter values（Hiyori free 无 expression 文件，用参数模拟）
const EMOTION_PARAMS = {
  happy:      { ParamMouthForm: 1,    ParamEyeLSmile: 1,    ParamEyeRSmile: 1,    ParamCheek: 0.8, ParamBrowLForm: 0,    ParamBrowRForm: 0 },
  excited:    { ParamMouthForm: 1,    ParamEyeLSmile: 0.5,  ParamEyeRSmile: 0.5,  ParamCheek: 1,   ParamBrowLForm: -0.5, ParamBrowRForm: -0.5 },
  neutral:    { ParamMouthForm: 0,    ParamEyeLSmile: 0,    ParamEyeRSmile: 0,    ParamCheek: 0,   ParamBrowLForm: 0,    ParamBrowRForm: 0 },
  curious:    { ParamMouthForm: -0.3, ParamEyeLSmile: 0,    ParamEyeRSmile: 0,    ParamCheek: 0,   ParamBrowLForm: -0.8, ParamBrowRForm: -0.8 },
  empathetic: { ParamMouthForm: -0.5, ParamEyeLSmile: 0,    ParamEyeRSmile: 0,    ParamCheek: 0.3, ParamBrowLForm: 0.5,  ParamBrowRForm: 0.5 },
  apologetic: { ParamMouthForm: -0.7, ParamEyeLSmile: 0,    ParamEyeRSmile: 0,    ParamCheek: 0,   ParamBrowLForm: 0.8,  ParamBrowRForm: 0.8 },
}

// ── init PIXI + Live2D ────────────────────────────────────────
async function init() {
  await nextFrame()    // 等 DOM 渲染好再取尺寸
  if (!wrap.value) return
  const w = wrap.value.offsetWidth  || 400
  const h = wrap.value.offsetHeight || 600

  app = new PIXI.Application({
    view:            canvas.value,
    width:           w,
    height:          h,
    transparent:     true,   // PIXI v5 透明背景（v6+ 用 backgroundAlpha）
    antialias:       false,
  })

  try {
    model = await Live2DModel.from(props.modelPath, { autoInteract: false })
    console.log('[Live2D] model loaded:', model.width, 'x', model.height)
    // Cubism 5 Core → Cubism 4 API 兼容：renderOrders 别名
    patchCubism5(model.internalModel.coreModel)

    app.stage.addChild(model)

    // 居中 + 缩放适配
    // model.width/height 在 pixi-live2d-display 中是初始化时固定的属性（不随 scale 更新）
    // 必须在 scale.set() 之前捕获原始尺寸，然后手动计算显示尺寸
    const modelW = model.width   // 原始宽（未缩放）
    const modelH = model.height  // 原始高（未缩放）
    const scaleX = w / modelW
    const scaleY = h / modelH
    const scale  = Math.min(scaleX, scaleY) * 0.9
    model.scale.set(scale)
    model.x = (w - modelW * scale) / 2
    model.y = (h - modelH * scale) * 0.05
    console.log('[Live2D] placed: scale=', scale.toFixed(4), 'x=', model.x.toFixed(1), 'y=', model.y.toFixed(1))

    // 播放默认 idle 动作
    playIdle()
    currentEmotion = props.emotion

    // 每帧在 motion 更新后叠加情绪参数（防止被 idle 动作覆盖）
    const _origUpdate = model.internalModel.update.bind(model.internalModel)
    model.internalModel.update = function(dt) {
      _origUpdate(dt)
      _applyEmotionParams()
    }

    loading.value = false
  } catch (e) {
    console.error('[Live2D] 加载失败:', e)
    loading.value = false
  }
}

function nextFrame() {
  return new Promise(r => requestAnimationFrame(r))
}

// Cubism 5 Core → Cubism 4 API 兼容：cubism4.es.js 第1093行仍读 renderOrders
// vertexPositions / vertexUvs / canvasinfo 已由 cubism4.es.js 直接处理，无需再 patch
function patchCubism5(coreModel) {
  const db = coreModel._model?.drawables
  if (!db) return
  if (db.renderOrders === undefined && db.drawOrders !== undefined) {
    Object.defineProperty(db, 'renderOrders', { get: () => db.drawOrders })
  }
}

function playIdle() {
  if (!model) return
  try { model.motion('Idle', undefined, 3) } catch {}
}

// ── speak：传入 blob URL，播音 + 驱动口型 ───────────────────────
async function speak(audioUrl) {
  if (curSrc) { try { curSrc.stop() } catch {} }
  if (animId) cancelAnimationFrame(animId)

  if (!audioCtx || audioCtx.state === 'closed') {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)()
  }
  if (audioCtx.state === 'suspended') await audioCtx.resume()

  const resp    = await fetch(audioUrl)
  const arrBuf  = await resp.arrayBuffer()
  const audioBuf = await audioCtx.decodeAudioData(arrBuf)

  const src      = audioCtx.createBufferSource()
  src.buffer     = audioBuf
  curSrc         = src

  const analyser = audioCtx.createAnalyser()
  analyser.fftSize = 256
  analyser.smoothingTimeConstant = 0.4
  const data = new Uint8Array(analyser.frequencyBinCount)

  src.connect(analyser)
  analyser.connect(audioCtx.destination)

  let mouthVal = 0
  function tick() {
    analyser.getByteFrequencyData(data)
    let sum = 0
    for (let i = 2; i < 18; i++) sum += data[i]
    const target = Math.min(1, sum / (16 * 85))
    mouthVal = mouthVal * SMOOTH + target * (1 - SMOOTH)
    setMouth(mouthVal)
    animId = requestAnimationFrame(tick)
  }

  return new Promise(resolve => {
    src.onended = () => {
      cancelAnimationFrame(animId)
      animId = null
      setMouth(0)
      curSrc = null
      resolve()
    }
    src.start()
    tick()
  })
}

function setMouth(v) {
  if (!model?.internalModel) return
  try {
    // Cubism 4
    model.internalModel.coreModel.setParameterValueById(MOUTH_PARAM, v)
  } catch {
    try {
      // Cubism 2 fallback
      model.internalModel.coreModel.setParamFloat('PARAM_MOUTH_OPEN_Y', v)
    } catch {}
  }
}

// ── emotion 切换（通过参数驱动，Hiyori free 无 expression 文件）
function _applyEmotionParams() {
  if (!model?.internalModel) return
  const params = EMOTION_PARAMS[currentEmotion] || EMOTION_PARAMS.neutral
  const core = model.internalModel.coreModel
  Object.entries(params).forEach(([id, val]) => {
    try { core.setParameterValueById(id, val) } catch {}
  })
}

watch(() => props.emotion, (e) => { currentEmotion = e })

defineExpose({ speak })

onMounted(() => init())
onUnmounted(() => {
  if (animId)  cancelAnimationFrame(animId)
  if (curSrc)  try { curSrc.stop() } catch {}
  if (audioCtx && audioCtx.state !== 'closed') audioCtx.close()
  if (app)     app.destroy(true)
})
</script>

<style scoped>
.live2d-wrap {
  position: relative;
  width: 100%; height: 100%;
  overflow: hidden;
}
.live2d-canvas {
  display: block;
  width: 100%;
  height: 100%;
}
.l2d-loading {
  position: absolute; inset: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 16px;
  background: rgba(0,0,0,0.6);
  color: rgba(255,255,255,0.5); font-size: 13px;
}
.spin-ring {
  width: 48px; height: 48px; border-radius: 50%;
  border: 3px solid rgba(255,255,255,0.1);
  border-top-color: #004098;
  animation: spin 0.9s linear infinite;
}
.fade-enter-active, .fade-leave-active { transition: opacity .4s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
