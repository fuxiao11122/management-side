<template>
  <div class="tourist-page">

    <!-- ── 开始遮罩 ── -->
    <transition name="fade">
      <div v-if="showStartOverlay" class="start-overlay" @click="onStartClick">
        <div class="start-card">
          <div class="card-corner tl" aria-hidden="true" />
          <div class="card-corner tr" aria-hidden="true" />
          <div class="card-corner bl" aria-hidden="true" />
          <div class="card-corner br" aria-hidden="true" />
          <div class="start-icon">
            <Landmark :size="28" :stroke-width="1.5" />
          </div>
          <h2>{{ sceneStore.scenicName }}</h2>
          <p>探寻胜景 · 聆听故事</p>
          <div class="start-divider" />
          <span class="start-hint">
            <MousePointerClick :size="13" :stroke-width="1.5" />
            点击任意位置开始体验
          </span>
        </div>
      </div>
    </transition>

    <!-- ── 顶部栏 ── -->
    <header class="top-bar">
      <div class="top-left">
        <button class="nav-btn" @click="$router.push('/')">
          <ChevronLeft :size="16" :stroke-width="2" />
        </button>
        <div class="scenic-brand">
          <Landmark :size="15" :stroke-width="1.5" class="scenic-ico" />
          <div>
            <h1>{{ sceneStore.scenicName }}</h1>
            <span>人文探索 · 智慧导览</span>
          </div>
        </div>
      </div>
      <div class="top-right">
        <button class="nav-btn" @click="$router.push('/admin')" title="管理后台">
          <Settings :size="15" :stroke-width="1.5" />
        </button>
      </div>
    </header>

    <!-- ── 主体 ── -->
    <main class="main-layout">

      <!-- 左：数字人面板 -->
      <section class="avatar-panel" :style="avatarVars">
        <DigitalHumanPlayer
          ref="playerRef"
          :is-speaking="isSpeaking"
          :emotion="sceneStore.currentEmotion"
        />
        <div v-if="isStarting" class="starting-hint">
          <Loader2 :size="13" class="spin" :stroke-width="1.5" />
          正在启动数字人…
        </div>
      </section>

      <!-- 右：对话面板 -->
      <section class="chat-panel">

        <!-- 消息区 -->
        <div class="messages" ref="msgBox">
          <!-- 欢迎语 -->
          <div v-if="chatHistory.length === 0" class="msg-row ai-row">
            <div class="avatar-ico ai-ico">
              <Bot :size="13" :stroke-width="1.5" />
            </div>
            <div class="bubble ai-bubble">{{ sceneStore.greeting }}</div>
          </div>

          <!-- 历史消息 -->
          <template v-for="(msg, i) in chatHistory" :key="i">
            <div v-if="msg.role === 'user'" class="msg-row user-row">
              <div class="bubble user-bubble">{{ msg.content }}</div>
              <div class="avatar-ico user-ico">
                <User :size="13" :stroke-width="1.5" />
              </div>
            </div>
            <div v-else class="msg-row ai-row">
              <div class="avatar-ico ai-ico" :class="chatEmotions[Math.floor(i/2)]">
                <Bot :size="13" :stroke-width="1.5" />
              </div>
              <div class="bubble ai-bubble">
                <span v-if="i === chatHistory.length - 1 && isSpeaking" class="typing-dot" />
                {{ msg.content }}
              </div>
            </div>
          </template>

          <!-- 思考中 -->
          <div v-if="sceneStore.isChatting && chatHistory.length % 2 === 1" class="msg-row ai-row">
            <div class="avatar-ico ai-ico">
              <Bot :size="13" :stroke-width="1.5" />
            </div>
            <div class="bubble ai-bubble thinking">
              <span /><span /><span />
            </div>
          </div>
        </div>

        <!-- 个性化兴趣 -->
        <div class="interest-bar">
          <div class="interest-bar-header">
            <SlidersHorizontal :size="12" :stroke-width="1.5" />
            <span>个性化导览</span>
            <span class="interest-tip">选择兴趣获取专属推荐</span>
          </div>
          <div class="interest-tags">
            <button
              v-for="tag in interestTags" :key="tag.id"
              class="interest-chip"
              :class="{ active: selectedInterests.includes(tag.id) }"
              @click="toggleInterest(tag)"
            >{{ tag.label }}</button>
          </div>
          <button
            v-if="selectedInterests.length"
            class="route-btn"
            @click="getPersonalizedRoute"
            :disabled="sceneStore.isChatting"
          >
            <Sparkles :size="11" :stroke-width="1.5" />
            获取个性化路线
          </button>
        </div>

        <!-- 快捷景点 -->
        <div class="quick-row">
          <button
            v-for="spot in hotSpots" :key="spot.id"
            class="quick-chip"
            @click="quickAsk(spot.question)"
          >{{ spot.name }}</button>
        </div>

        <!-- 输入区 -->
        <div class="input-area">
          <label class="tool-btn" title="上传图片提问">
            <ImagePlus :size="15" :stroke-width="1.5" />
            <input type="file" accept="image/*" hidden @change="handleImageUpload" />
          </label>
          <button
            class="tool-btn"
            :class="{ recording: isRecording }"
            @click="toggleVoice"
            :title="isRecording ? '停止录音' : '语音输入'"
          >
            <MicOff v-if="isRecording" :size="15" :stroke-width="1.5" />
            <Mic v-else :size="15" :stroke-width="1.5" />
          </button>
          <input
            v-model="userInput"
            class="chat-input"
            :placeholder="isRecording ? '正在聆听…' : '输入问题，或使用语音…'"
            @keyup.enter="handleSend"
          />
          <button
            class="send-btn"
            @click="handleSend"
            :disabled="!userInput.trim() || sceneStore.isChatting"
          >
            <Send :size="14" :stroke-width="1.5" />
          </button>
        </div>

      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { useSceneStore } from '@/stores/scene'
import { chatImage, reportEvent } from '@/api/index'
import DigitalHumanPlayer from '@/components/DigitalHumanPlayer.vue'
import { ElMessage } from 'element-plus'
import {
  Landmark, ChevronLeft, Settings, Bot, User, Mic, MicOff,
  ImagePlus, Send, Loader2, MousePointerClick, SlidersHorizontal,
  Sparkles
} from 'lucide-vue-next'

const sceneStore = useSceneStore()
const playerRef  = ref(null)

// 会话埋点
const _sessionId  = `s_${Date.now().toString(36)}`
const _startTime  = Date.now()
let   _askCount   = 0
const userInput  = ref('')
const isSpeaking = ref(false)
const isStarting = ref(false)
const msgBox     = ref(null)
const chatEmotions     = ref([])
const showStartOverlay = ref(true)

const chatHistory = computed(() => sceneStore.chatHistory)

// 数字人面板使用主题色变量
const avatarVars = computed(() => ({
  '--primary':   sceneStore.activeColors.primary,
  '--secondary': sceneStore.activeColors.secondary,
  '--bg':        sceneStore.activeColors.background,
  '--surface':   sceneStore.activeColors.surface,
  '--text':      sceneStore.activeColors.text,
  '--accent':    sceneStore.activeColors.accent,
}))

const hotSpots = [
  { id:1, name:'大佛简介',   question:`${sceneStore.scenicName}的大佛有什么历史？` },
  { id:2, name:'必看景点',   question:`${sceneStore.scenicName}有哪些必看景点？` },
  { id:3, name:'游览路线',   question:'请推荐一条适合半日游的路线' },
  { id:4, name:'门票信息',   question:'景区门票多少钱？有什么优惠政策？' },
  { id:5, name:'交通指南',   question:'如何前往景区？有哪些交通方式？' },
  { id:6, name:'特色活动',   question:'景区有哪些特色表演或活动？' },
]

// 语音输入
const isRecording = ref(false)
let recognition = null

function initSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SpeechRecognition) return
  recognition = new SpeechRecognition()
  recognition.lang = 'zh-CN'
  recognition.continuous = false
  recognition.interimResults = true
  recognition.onresult = (e) => {
    userInput.value = Array.from(e.results).map(r => r[0].transcript).join('')
  }
  recognition.onend  = () => { isRecording.value = false }
  recognition.onerror = () => {
    isRecording.value = false
    ElMessage.warning('语音识别失败，请检查麦克风权限')
  }
}

function toggleVoice() {
  if (!recognition) {
    ElMessage.warning('当前浏览器不支持语音识别，建议使用 Chrome')
    return
  }
  if (isRecording.value) {
    recognition.stop(); isRecording.value = false
  } else {
    userInput.value = ''; recognition.start(); isRecording.value = true
    reportEvent({ session_id: _sessionId, scenic_id: sceneStore.scenicId || 'lingshan', type: 'feature_open', payload: { feature: 'voice' } })
  }
}

// 个性化推荐
const selectedInterests = ref([])
const interestTags = [
  { id:'history',  label:'历史文化', prompt:'对历史文化感兴趣' },
  { id:'religion', label:'宗教信仰', prompt:'对宗教文化感兴趣' },
  { id:'nature',   label:'自然风光', prompt:'喜欢自然风光' },
  { id:'photo',    label:'摄影打卡', prompt:'喜欢拍照打卡' },
  { id:'food',     label:'美食体验', prompt:'对美食感兴趣' },
  { id:'family',   label:'亲子出游', prompt:'带孩子一起游览' },
]

function toggleInterest(tag) {
  const idx = selectedInterests.value.indexOf(tag.id)
  if (idx >= 0) selectedInterests.value.splice(idx, 1)
  else selectedInterests.value.push(tag.id)
}

async function getPersonalizedRoute() {
  const labels = interestTags
    .filter(t => selectedInterests.value.includes(t.id))
    .map(t => t.prompt).join('、')
  await ask(`我${labels}，请根据我的兴趣推荐最适合的游览路线和重点景点`)
}

// 启动数字人
async function handleStart() {
  isStarting.value = true
  try {
    sceneStore.isSessionActive = true
    const url = await sceneStore.synthesizeSpeech(sceneStore.greeting)
    isSpeaking.value = true
    await playerRef.value?.speak(url)
  } catch (e) {
    ElMessage.error('启动失败：' + (e?.message || '请检查后端是否运行'))
  } finally {
    isSpeaking.value = false; isStarting.value = false
  }
}

async function handleSend() {
  const msg = userInput.value.trim()
  if (!msg || sceneStore.isChatting) return
  userInput.value = ''
  await ask(msg)
}

async function quickAsk(q) {
  if (sceneStore.isChatting) return
  await ask(q)
}

async function ask(message) {
  _askCount++
  const before = chatEmotions.value.length
  const sentences = []
  await sceneStore.askQuestion(message, (s) => sentences.push(s))
  chatEmotions.value[before] = sceneStore.currentEmotion
  scrollToBottom()
  const full = sentences.join('')
  if (full && playerRef.value) {
    try {
      const url = await sceneStore.synthesizeSpeech(full)
      isSpeaking.value = true
      await playerRef.value.speak(url)
    } catch(e) { console.error('TTS失败:', e) }
    finally { isSpeaking.value = false }
  }
}

async function handleImageUpload(e) {
  const file = e.target.files[0]; if (!file) return
  reportEvent({ session_id: _sessionId, scenic_id: sceneStore.scenicId || 'lingshan', type: 'feature_open', payload: { feature: 'photo' } })
  const question = prompt('请输入对图片的问题（留空则使用默认）') || '请介绍一下图片里的内容'
  try {
    const res = await chatImage({ file, question, scenicId: sceneStore.scenicId, sessionId: sceneStore.sessionId || 'anonymous' })
    if (res.reply) {
      sceneStore.chatHistory.push(
        { role:'user', content:`[图片] ${question}` },
        { role:'assistant', content: res.reply }
      )
      scrollToBottom()
      if (playerRef.value) {
        try {
          const url = await sceneStore.synthesizeSpeech(res.reply)
          isSpeaking.value = true; await playerRef.value.speak(url)
        } finally { isSpeaking.value = false }
      }
    }
  } catch { ElMessage.error('图片识别失败') }
}

function scrollToBottom() {
  nextTick(() => { if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight })
}

watch(() => sceneStore.chatHistory.length, () => scrollToBottom())

async function onStartClick() {
  showStartOverlay.value = false
  await handleStart()
}

onMounted(() => {
  initSpeechRecognition()
  reportEvent({
    session_id: _sessionId,
    scenic_id:  sceneStore.scenicId || 'lingshan',
    type:       'session_start',
    group_type: 'adult',
    lang:       'zh',
    payload:    { interests: [], device: /Mobile/.test(navigator.userAgent) ? 'mobile' : 'pc' },
  })
})

onUnmounted(() => {
  if (recognition && isRecording.value) recognition.stop()
  reportEvent({
    session_id: _sessionId,
    scenic_id:  sceneStore.scenicId || 'lingshan',
    type:       'session_end',
    payload:    { duration_s: Math.round((Date.now() - _startTime) / 1000), asks: _askCount, visited: [] },
  })
})
</script>

<style scoped lang="scss">
.tourist-page {
  display: flex;
  flex-direction: column;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  background: var(--c-paper);
  color: var(--c-ink);
  position: relative;
}

/* ── 开始遮罩 ──────────────────────────────── */
.start-overlay {
  position: absolute; inset: 0; z-index: 200;
  background: linear-gradient(180deg, rgba(10,9,8,0.92) 0%, rgba(14,18,10,0.93) 100%);
  backdrop-filter: blur(8px);
  display: flex; align-items: center; justify-content: center;
  cursor: pointer;
}

.start-card {
  background: var(--c-paper);
  border: 1px solid var(--c-gold-bdr);
  border-radius: var(--radius-lg);
  padding: 48px 56px;
  text-align: center;
  box-shadow: var(--shadow-lg);
  max-width: 360px;
  position: relative;

  .start-icon {
    width: 56px; height: 56px;
    border-radius: var(--radius);
    background: var(--c-gold-bg);
    border: 1px solid var(--c-gold-bdr);
    display: flex; align-items: center; justify-content: center;
    color: var(--c-gold); margin: 0 auto 20px;
  }

  h2 {
    font-family: var(--font-serif);
    font-size: 26px; font-weight: 700;
    color: var(--c-ink); margin-bottom: 6px;
    letter-spacing: 4px;
  }

  p { font-size: 13px; color: var(--c-ink-3); margin-bottom: 24px; letter-spacing: 1px; }

  .start-divider {
    width: 32px; height: 1px;
    background: var(--c-gold-bdr);
    margin: 0 auto 20px;
  }

  .start-hint {
    display: flex; align-items: center; justify-content: center; gap: 6px;
    font-size: 12px; color: var(--c-ink-4);
  }
}

.card-corner {
  position: absolute;
  width: 18px; height: 18px;
  border-color: var(--c-gold);
  border-style: solid;
  border-width: 0;
  opacity: 0.55;

  &.tl { top: 18px; left: 18px; border-top-width: 1.5px; border-left-width: 1.5px; }
  &.tr { top: 18px; right: 18px; border-top-width: 1.5px; border-right-width: 1.5px; }
  &.bl { bottom: 18px; left: 18px; border-bottom-width: 1.5px; border-left-width: 1.5px; }
  &.br { bottom: 18px; right: 18px; border-bottom-width: 1.5px; border-right-width: 1.5px; }
}

.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* ── 顶部栏 ──────────────────────────────── */
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 52px;
  background: var(--c-surface);
  border-bottom: 1px solid var(--c-border);
  flex-shrink: 0;
  z-index: 10;
}

.top-left, .top-right {
  display: flex; align-items: center; gap: 10px;
}

.nav-btn {
  width: 30px; height: 30px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--c-border);
  background: transparent;
  color: var(--c-ink-3);
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; transition: all 0.15s;

  &:hover { background: var(--c-paper); color: var(--c-ink); }
}

.scenic-brand {
  display: flex; align-items: center; gap: 8px;

  .scenic-ico { color: var(--c-gold); }

  h1 {
    font-size: 14px; font-weight: 600;
    color: var(--c-ink); margin: 0;
    font-family: var(--font-serif);
    letter-spacing: 1px;
  }
  span { font-size: 10px; color: var(--c-ink-4); display: block; margin-top: 1px; }
}


/* ── 主体布局 ──────────────────────────────── */
.main-layout {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* ── 左：数字人 ──────────────────────────────── */
.avatar-panel {
  width: 38%;
  flex-shrink: 0;
  background: var(--bg, #1C1917);
  position: relative;
  overflow: hidden;

  .starting-hint {
    position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%);
    display: flex; align-items: center; gap: 6px;
    font-size: 12px; color: rgba(255,255,255,0.4);
    background: rgba(0,0,0,0.4); padding: 6px 14px;
    border-radius: 99px;
  }
}

.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* ── 右：对话 ──────────────────────────────── */
.chat-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--c-surface);
  border-left: 1px solid var(--c-border);
  overflow: hidden;
}

/* 消息区 */
.messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.msg-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;

  &.user-row { flex-direction: row-reverse; }
}

.avatar-ico {
  width: 26px; height: 26px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--c-border);
  background: var(--c-paper);
  display: flex; align-items: center; justify-content: center;
  color: var(--c-ink-3); flex-shrink: 0;

  &.ai-ico { background: var(--c-gold-bg); border-color: var(--c-gold-bdr); color: var(--c-gold); }
  &.user-ico { background: var(--c-blue-bg); border-color: var(--c-blue-bdr); color: var(--c-blue); }
}

.bubble {
  max-width: 76%;
  padding: 10px 14px;
  border-radius: var(--radius);
  font-size: 13px;
  line-height: 1.75;
  border: 1px solid;

  &.ai-bubble {
    background: var(--c-paper);
    border-color: var(--c-border);
    color: var(--c-ink);
    border-radius: var(--radius-xs) var(--radius) var(--radius) var(--radius);
  }

  &.user-bubble {
    background: var(--c-gold-bg);
    border-color: var(--c-gold-bdr);
    color: var(--c-ink);
    border-radius: var(--radius) var(--radius-xs) var(--radius) var(--radius);
  }


  &.thinking {
    display: flex; gap: 4px; padding: 12px 16px; align-items: center;
    span {
      width: 5px; height: 5px; border-radius: 50%;
      background: var(--c-border-2);
      animation: bounce 0.9s infinite;
      &:nth-child(2) { animation-delay: 0.15s; }
      &:nth-child(3) { animation-delay: 0.3s; }
    }
  }
}

.typing-dot {
  display: inline-block; width: 2px; height: 14px;
  background: var(--c-gold); border-radius: 1px;
  animation: blink 0.7s infinite; margin-right: 3px; vertical-align: middle;
}

/* 兴趣栏 */
.interest-bar {
  padding: 10px 16px;
  border-top: 1px solid var(--c-border);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  background: var(--c-paper);
}

.interest-bar-header {
  display: flex; align-items: center; gap: 5px;
  font-size: 11px; color: var(--c-ink-3); white-space: nowrap;
  svg { color: var(--c-ink-4); }
  .interest-tip { color: var(--c-ink-4); margin-left: 4px; }
}

.interest-tags { display: flex; flex-wrap: wrap; gap: 5px; }

.interest-chip {
  padding: 3px 10px;
  border-radius: 99px;
  border: 1px solid var(--c-border);
  background: var(--c-surface);
  color: var(--c-ink-3);
  font-size: 11px; cursor: pointer;
  transition: all 0.15s;

  &:hover { border-color: var(--c-gold-bdr); color: var(--c-gold); }
  &.active { border-color: var(--c-gold-bdr); color: var(--c-gold); background: var(--c-gold-bg); }
}

.route-btn {
  display: flex; align-items: center; gap: 5px;
  padding: 4px 12px; border-radius: 99px;
  border: 1px solid var(--c-gold-bdr);
  background: var(--c-gold-bg); color: var(--c-gold);
  font-size: 11px; cursor: pointer; transition: all 0.15s;
  &:hover { background: var(--c-gold); color: #fff; }
  &:disabled { opacity: 0.5; cursor: not-allowed; }
}

/* 快捷按钮 */
.quick-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 8px 16px;
  border-top: 1px solid var(--c-border);
}

.quick-chip {
  padding: 4px 14px;
  border-radius: var(--radius-xs);
  border: 1px solid var(--c-gold-bdr);
  background: var(--c-gold-bg);
  color: var(--c-ink-2);
  font-size: 12px; cursor: pointer;
  transition: all 0.15s;
  white-space: nowrap;
  letter-spacing: 0.3px;

  &:hover { background: var(--c-gold); color: #fff; border-color: var(--c-gold); }
}

/* 输入区 */
.input-area {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 14px;
  border-top: 1px solid var(--c-border);
  background: var(--c-surface);
}

.tool-btn {
  width: 32px; height: 32px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--c-border);
  background: var(--c-surface);
  color: var(--c-ink-3);
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; transition: all 0.15s; flex-shrink: 0;

  &:hover { color: var(--c-gold); border-color: var(--c-gold-bdr); background: var(--c-gold-bg); }

  &.recording {
    color: var(--c-red); border-color: rgba(190,53,53,0.3);
    background: var(--c-red-bg);
    animation: pulse 1.2s ease-in-out infinite;
  }
}

.chat-input {
  flex: 1;
  height: 32px;
  border: 1px solid var(--c-border);
  border-radius: var(--radius-sm);
  background: var(--c-paper);
  color: var(--c-ink);
  font-family: var(--font-sans);
  font-size: 13px;
  padding: 0 12px;
  outline: none;
  transition: border-color 0.15s;

  &::placeholder { color: var(--c-ink-4); }
  &:focus { border-color: var(--c-gold-bdr); background: var(--c-surface); }
}

.send-btn {
  width: 32px; height: 32px;
  border-radius: var(--radius-sm);
  border: none;
  background: var(--c-gold);
  color: #fff;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; transition: all 0.15s; flex-shrink: 0;

  &:hover { background: var(--c-gold-2); }
  &:disabled { opacity: 0.4; cursor: not-allowed; }
}

@keyframes blink  { 0%,100%{opacity:1} 50%{opacity:0.2} }
@keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4px)} }
@keyframes pulse  { 0%,100%{box-shadow:0 0 0 0 rgba(190,53,53,0.3)} 50%{box-shadow:0 0 0 4px rgba(190,53,53,0)} }
</style>
