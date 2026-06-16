<template>
  <div class="avatar-wrap" :class="`emo-${emotion}`">
    <svg class="avatar-svg" viewBox="0 0 200 300" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="skinG" cx="50%" cy="35%" r="65%">
          <stop offset="0%" stop-color="#FFF3E8"/>
          <stop offset="100%" stop-color="#F5C8A0"/>
        </radialGradient>
        <radialGradient id="irisG" cx="35%" cy="30%" r="65%">
          <stop offset="0%" stop-color="#7B5A42"/>
          <stop offset="100%" stop-color="#2C1A0E"/>
        </radialGradient>
        <filter id="soft">
          <feGaussianBlur stdDeviation="0.6"/>
        </filter>
        <clipPath id="eyeClipL">
          <ellipse cx="76" cy="128" rx="17" ry="15"/>
        </clipPath>
        <clipPath id="eyeClipR">
          <ellipse cx="124" cy="128" rx="17" ry="15"/>
        </clipPath>
      </defs>

      <!-- ── Hair back ── -->
      <ellipse cx="100" cy="108" rx="62" ry="72" :fill="hairCol"/>

      <!-- ── Neck ── -->
      <rect x="87" y="215" width="26" height="38" rx="9" fill="url(#skinG)"/>

      <!-- ── Outfit / collar ── -->
      <path d="M50 242 Q75 264 100 260 Q125 264 150 242 L160 300 H40 Z"
            :fill="themeCol" opacity="0.88"/>
      <path d="M76 252 Q100 272 124 252" :stroke="accentCol" stroke-width="2.5" fill="none"/>

      <!-- ── Face ── -->
      <ellipse cx="100" cy="138" rx="60" ry="70" fill="url(#skinG)"/>

      <!-- ── Ears ── -->
      <ellipse cx="40" cy="143" rx="10" ry="13" fill="url(#skinG)"/>
      <ellipse cx="160" cy="143" rx="10" ry="13" fill="url(#skinG)"/>

      <!-- ── Hair front ── -->
      <path d="M40 118 Q42 72 52 58 Q65 40 100 34 Q135 40 148 58 Q158 72 160 118
               Q143 82 100 80 Q57 82 40 118 Z" :fill="hairCol"/>
      <!-- side tresses -->
      <path d="M40 118 Q33 148 37 185 Q44 162 50 144 Z" :fill="hairCol"/>
      <path d="M160 118 Q167 148 163 185 Q156 162 150 144 Z" :fill="hairCol"/>

      <!-- ── Eyebrows ── -->
      <path :d="browL" :stroke="hairCol" stroke-width="3.5" fill="none" stroke-linecap="round"
            style="transition:d 0.35s"/>
      <path :d="browR" :stroke="hairCol" stroke-width="3.5" fill="none" stroke-linecap="round"
            style="transition:d 0.35s"/>

      <!-- ── Left eye ── -->
      <g clip-path="url(#eyeClipL)">
        <ellipse cx="76" cy="128" rx="17" ry="15" fill="white"/>
        <ellipse cx="76" cy="129" rx="10.5" :ry="eyeL" fill="url(#irisG)"
                 style="transition:ry 0.08s"/>
        <ellipse cx="76" cy="129" rx="6" :ry="eyeL*0.58" fill="#110808"
                 style="transition:ry 0.08s"/>
        <ellipse v-if="eyeL>4" cx="80" cy="125" rx="3" ry="3" fill="white"/>
        <ellipse v-if="eyeL>4" cx="72" cy="132" rx="1.4" ry="1.4" fill="white" opacity="0.55"/>
      </g>
      <!-- top lash -->
      <path v-if="eyeL>7" d="M59 118 Q68 110 76 113 Q84 110 93 118"
            :stroke="hairCol" stroke-width="2" fill="none"/>

      <!-- ── Right eye ── -->
      <g clip-path="url(#eyeClipR)">
        <ellipse cx="124" cy="128" rx="17" ry="15" fill="white"/>
        <ellipse cx="124" cy="129" rx="10.5" :ry="eyeR" fill="url(#irisG)"
                 style="transition:ry 0.08s"/>
        <ellipse cx="124" cy="129" rx="6" :ry="eyeR*0.58" fill="#110808"
                 style="transition:ry 0.08s"/>
        <ellipse v-if="eyeR>4" cx="128" cy="125" rx="3" ry="3" fill="white"/>
        <ellipse v-if="eyeR>4" cx="120" cy="132" rx="1.4" ry="1.4" fill="white" opacity="0.55"/>
      </g>
      <path v-if="eyeR>7" d="M107 118 Q116 110 124 113 Q132 110 141 118"
            :stroke="hairCol" stroke-width="2" fill="none"/>

      <!-- ── Nose (subtle) ── -->
      <ellipse cx="97" cy="163" rx="3" ry="2" fill="#E8A888" opacity="0.55"/>
      <ellipse cx="103" cy="163" rx="3" ry="2" fill="#E8A888" opacity="0.55"/>

      <!-- ── Blush ── -->
      <ellipse cx="63" cy="158" rx="14" ry="7" fill="#FFB0B0" opacity="0.28"/>
      <ellipse cx="137" cy="158" rx="14" ry="7" fill="#FFB0B0" opacity="0.28"/>

      <!-- ── Mouth ── -->
      <g :transform="`translate(100,184)`">
        <!-- closed: smile curve -->
        <path v-if="mouth<0.12" :d="smileD"
              :stroke="accentCol" stroke-width="2.4" fill="none" stroke-linecap="round"
              style="transition:d 0.3s"/>
        <!-- open: oval -->
        <g v-else>
          <ellipse cx="0" cy="0" rx="13" :ry="mouth*13+3" fill="#7A2535"/>
          <ellipse cx="0" cy="-1" rx="10" :ry="mouth*7+1" fill="#F0DADA"/>
          <line v-if="mouth>0.3" x1="-9" y1="1" x2="9" y2="1"
                stroke="#9A3545" stroke-width="0.8"/>
        </g>
        <!-- upper lip always visible -->
        <path :d="lipTopD" :fill="accentCol" opacity="0.6"/>
        <!-- lower lip -->
        <ellipse cx="0" :cy="mouth<0.12 ? 5 : mouth*14+5"
                 rx="9" ry="3.5" :fill="accentCol" opacity="0.45"/>
      </g>

      <!-- ── Theme accessory ── -->
      <!-- Buddhist: lotus hairpin -->
      <g v-if="decoration==='lotus'" transform="translate(148,58)">
        <line x1="0" y1="0" x2="0" y2="14" stroke="#004098" stroke-width="2"/>
        <circle cx="0" cy="-2" r="6" fill="#97CBE0" opacity="0.9"/>
        <path d="M-5-1 Q0-9 5-1 Q2 2 -2 2 Z" fill="#FF9B7A" opacity="0.9"/>
        <path d="M-8 3 Q-13-4-6-7 Q-3-1-2 2Z" fill="#FFB89A" opacity="0.85"/>
        <path d="M8 3 Q13-4 6-7 Q3-1 2 2Z" fill="#FFB89A" opacity="0.85"/>
        <path d="M-3 7 Q0 14 3 7 Q1 3-1 3Z" fill="#FF9B7A" opacity="0.85"/>
      </g>
      <!-- Nature: bamboo leaf pin -->
      <g v-else-if="decoration==='leaf'" transform="translate(148,54)">
        <line x1="0" y1="0" x2="0" y2="16" stroke="#1A6B45" stroke-width="2"/>
        <path d="M0-2 Q10 4 0 12 Q-10 4 0-2Z" fill="#0077B6" opacity="0.9"/>
        <path d="M0-2 Q0 5 0 12" stroke="#1A6B45" stroke-width="1" fill="none"/>
      </g>
      <!-- Ancient town: plum blossom -->
      <g v-else-if="decoration==='ink'" transform="translate(148,56)">
        <line x1="0" y1="0" x2="0" y2="14" stroke="#8B4513" stroke-width="2"/>
        <circle cx="0" cy="-2" r="3.5" fill="#E8324E"/>
        <circle cx="5" cy="-6" r="3.5" fill="#E8324E"/>
        <circle cx="-5" cy="-6" r="3.5" fill="#E8324E"/>
        <circle cx="-8" cy="-1" r="3.5" fill="#FF6B8A"/>
        <circle cx="8" cy="-1" r="3.5" fill="#FF6B8A"/>
      </g>
      <!-- Historical: phoenix ornament -->
      <g v-else-if="decoration==='bronze'" transform="translate(148,54)">
        <line x1="0" y1="0" x2="0" y2="16" stroke="#004098" stroke-width="2"/>
        <polygon points="0,-12 2.5,-4 10,-4 4,1 6,9 0,4 -6,9 -4,1 -10,-4 -2.5,-4"
                 fill="#004098" opacity="0.92"/>
      </g>
      <!-- Modern: tech earring -->
      <g v-else-if="decoration==='circuit'" transform="translate(152,140)">
        <circle cx="0" cy="0" r="5" fill="#97CBE0" opacity="0.8"/>
        <circle cx="0" cy="0" r="2.5" fill="#004098"/>
        <line x1="0" y1="-5" x2="0" y2="-9" stroke="#97CBE0" stroke-width="1.5"/>
      </g>
    </svg>

    <!-- speaking glow ring -->
    <transition name="ring-fade">
      <div v-if="isSpeaking" class="speak-ring" :style="`--ring:${accentCol}`"/>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useSceneStore } from '@/stores/scene'

const props = defineProps({
  isSpeaking: { type: Boolean, default: false },
  emotion:    { type: String,  default: 'neutral' },
})

const sceneStore = useSceneStore()

// ── theme colours ─────────────────────────────────────────────
const themeCol  = computed(() => sceneStore.activeColors.primary)
const accentCol = computed(() => sceneStore.activeColors.accent)
const hairCol   = computed(() => ({
  buddhist:    '#080C18',
  nature:      '#060F18',
  ancient_town:'#080C18',
  historical:  '#050810',
  modern:      '#050912',
}[sceneStore.currentTheme] || '#080C18'))

const decoration = computed(() => sceneStore.activeTheme?.decoration)

// ── blink ─────────────────────────────────────────────────────
const eyeL = ref(11)
const eyeR = ref(11)
let blinkTimer = null

function schedBlink () {
  blinkTimer = setTimeout(async () => {
    eyeL.value = 0.4; eyeR.value = 0.4
    await new Promise(r => setTimeout(r, 115))
    eyeL.value = 11;  eyeR.value = 11
    schedBlink()
  }, 2600 + Math.random() * 2800)
}

// ── expressions ───────────────────────────────────────────────
const browL = computed(() => ({
  happy:       'M62 107 Q70 101 80 104',
  excited:     'M62 105 Q70 98  80 102',
  curious:     'M62 107 Q70 99  80 106',
  empathetic:  'M62 104 Q70 108 80 107',
  apologetic:  'M62 103 Q70 108 80 107',
}[props.emotion] || 'M62 107 Q70 103 80 107'))

const browR = computed(() => ({
  happy:       'M120 104 Q130 101 138 107',
  excited:     'M120 102 Q130 98  138 105',
  curious:     'M120 106 Q130 103 138 107',
  empathetic:  'M120 107 Q130 108 138 104',
  apologetic:  'M120 107 Q130 108 138 103',
}[props.emotion] || 'M120 107 Q130 103 138 107'))

const smileD = computed(() => ({
  happy:      'M-13 0 Q0 11 13 0',
  excited:    'M-13 0 Q0 13 13 0',
  empathetic: 'M-10 4 Q0 -2 10 4',
  apologetic: 'M-10 5 Q0 -3 10 5',
}[props.emotion] || 'M-10 0 Q0 8 10 0'))

const lipTopD = computed(() =>
  mouth.value < 0.12
    ? `M-13 ${smileD.value.includes('-') ? 2 : 0} Q-5 -4 0 -3 Q5 -4 13 ${smileD.value.includes('-') ? 2 : 0}`
    : 'M-13 0 Q-5 -5 0 -4 Q5 -5 13 0'
)

// ── mouth / audio sync ─────────────────────────────────────────
const mouth = ref(0)
let audioCtx   = null
let curSource  = null
let animFrameId = null

const SMOOTH = 0.65  // smoothing factor

async function speak (audioUrl) {
  // cancel previous
  if (curSource) { try { curSource.stop() } catch {} ; curSource = null }
  if (animFrameId) cancelAnimationFrame(animFrameId)

  if (!audioCtx || audioCtx.state === 'closed') {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)()
  }
  if (audioCtx.state === 'suspended') await audioCtx.resume()

  const resp    = await fetch(audioUrl)
  const arrBuf  = await resp.arrayBuffer()
  const audioBuf = await audioCtx.decodeAudioData(arrBuf)

  const source   = audioCtx.createBufferSource()
  source.buffer  = audioBuf
  curSource      = source

  const analyser = audioCtx.createAnalyser()
  analyser.fftSize = 256
  analyser.smoothingTimeConstant = 0.5
  const data = new Uint8Array(analyser.frequencyBinCount)

  source.connect(analyser)
  analyser.connect(audioCtx.destination)

  function animate () {
    analyser.getByteFrequencyData(data)
    // speech fundamental: bins 2-18 (~86-775 Hz at 44kHz/256)
    let sum = 0
    for (let i = 2; i <= 18; i++) sum += data[i]
    const target = Math.min(1, sum / (17 * 80))
    mouth.value = mouth.value * SMOOTH + target * (1 - SMOOTH)
    animFrameId = requestAnimationFrame(animate)
  }

  return new Promise(resolve => {
    source.onended = () => {
      mouth.value = 0
      cancelAnimationFrame(animFrameId)
      animFrameId = null
      curSource   = null
      resolve()
    }
    source.start()
    animate()
  })
}

defineExpose({ speak })

onMounted  (() => schedBlink())
onUnmounted(() => {
  clearTimeout(blinkTimer)
  if (animFrameId) cancelAnimationFrame(animFrameId)
  if (curSource)   try { curSource.stop() } catch {}
  if (audioCtx && audioCtx.state !== 'closed') audioCtx.close()
})
</script>

<style scoped lang="scss">
.avatar-wrap {
  position: relative;
  width: 100%; height: 100%;
  display: flex; align-items: center; justify-content: center;
}

.avatar-svg {
  width: 100%; height: 100%;
  max-height: 100%;
  object-fit: contain;
  filter: drop-shadow(0 10px 30px rgba(0,0,0,0.45));
}

/* emotion: slightly enlarge eyes when happy/excited */
.emo-happy    .avatar-svg, .emo-excited .avatar-svg { filter: drop-shadow(0 10px 30px rgba(0,0,0,0.45)) brightness(1.04); }
.emo-apologetic .avatar-svg { filter: drop-shadow(0 10px 30px rgba(0,0,0,0.45)) brightness(0.96); }

.speak-ring {
  position: absolute;
  bottom: 8%; left: 50%; transform: translateX(-50%);
  width: 110px; height: 110px; border-radius: 50%;
  border: 2px solid var(--ring, #004098);
  pointer-events: none;
  animation: ring-pulse 1.1s ease-out infinite;
}
.ring-fade-enter-active { transition: opacity .3s; }
.ring-fade-leave-active { transition: opacity .3s; }
.ring-fade-enter-from, .ring-fade-leave-to { opacity: 0; }

@keyframes ring-pulse {
  0%   { transform: translateX(-50%) scale(.85); opacity: .75; }
  100% { transform: translateX(-50%) scale(1.55); opacity: 0; }
}
</style>
