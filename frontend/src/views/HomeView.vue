<template>
  <div class="home">
    <!-- ── 左：品牌面板 ── -->
    <div class="brand-panel">
      <div class="brand-body">
        <div class="brand-mark">
          <Landmark :size="22" :stroke-width="1.5" />
        </div>
        <h1 class="brand-name">景区<br>数字人</h1>
        <div class="brand-rule" />
        <p class="brand-sub">诗意山水 · 文化传承</p>

        <!-- 已选景区展示 -->
        <transition name="fade">
          <div v-if="sceneStore.selectedSpot" class="selected-spot">
            <div class="spot-icon-wrap">
              <component :is="themeIcon(sceneStore.selectedSpot.theme)" :size="14" :stroke-width="1.5" />
            </div>
            <div>
              <div class="spot-name">{{ sceneStore.selectedSpot.name }}</div>
              <div class="spot-province">{{ sceneStore.selectedSpot.province }}</div>
            </div>
          </div>
          <div v-else class="spot-placeholder">
            <MapPin :size="13" :stroke-width="1.5" />
            <span>请先选择景区</span>
          </div>
        </transition>

        <div class="brand-tags">
          <span class="brand-tag"><Mountain :size="11" :stroke-width="1.5" />自然山水</span>
          <span class="brand-tag"><Landmark :size="11" :stroke-width="1.5" />历史文化</span>
          <span class="brand-tag"><Leaf :size="11" :stroke-width="1.5" />人文民俗</span>
        </div>
      </div>
      <div class="brand-footer">
        <span>第十五届中国软件杯 · A 组</span>
        <span>v 1.0</span>
      </div>
      <div class="brand-mountain" aria-hidden="true">
        <svg viewBox="0 0 300 100" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
          <path d="M0,100 L0,72 L18,56 L38,68 L62,38 L85,54 L108,22 L130,46 L152,30 L175,50 L198,36 L220,54 L242,40 L265,58 L285,44 L300,55 L300,100 Z" fill="rgba(255,255,255,0.04)"/>
          <path d="M0,100 L0,80 L28,66 L52,74 L78,62 L105,72 L128,63 L152,72 L176,65 L202,74 L228,66 L255,75 L278,68 L300,76 L300,100 Z" fill="rgba(255,255,255,0.055)"/>
          <path d="M0,100 L0,88 L45,80 L88,87 L122,79 L158,85 L194,80 L230,87 L264,81 L300,87 L300,100 Z" fill="rgba(255,255,255,0.04)"/>
        </svg>
      </div>
    </div>

    <!-- ── 右：选择面板 ── -->
    <div class="select-panel">

      <!-- 第一步：选择景区 -->
      <div class="step-section">
        <div class="step-label">
          <span class="step-num">1</span>选择景区
        </div>

        <!-- 搜索 + GPS -->
        <div class="search-row">
          <div class="search-box" :class="{ focused: searchFocus }">
            <Search :size="13" :stroke-width="1.5" class="search-ico" />
            <input
              v-model="searchText"
              class="search-input"
              placeholder="搜索景区名称或省份…"
              @focus="searchFocus=true" @blur="searchFocus=false"
            />
            <button v-if="searchText" class="clear-btn" @click="searchText=''">
              <X :size="12" :stroke-width="2" />
            </button>
          </div>
          <button class="gps-btn" :class="{ loading: gpsLoading, active: gpsUsed }" @click="handleGPS" :title="gpsUsed ? '已定位' : 'GPS自动定位'">
            <Loader2 v-if="gpsLoading" :size="14" :stroke-width="1.5" class="spin" />
            <Navigation v-else :size="14" :stroke-width="1.5" />
            <span>{{ gpsLoading ? '定位中' : gpsUsed ? '已定位' : 'GPS' }}</span>
          </button>
        </div>

        <!-- GPS 提示 -->
        <p v-if="gpsError" class="gps-err">
          <AlertCircle :size="11" :stroke-width="2" />{{ gpsError }}
        </p>
        <p v-if="gpsUsed && !gpsError" class="gps-ok">
          <MapPin :size="11" :stroke-width="2" />已按距离排序，最近景区在顶部
        </p>

        <!-- 景区列表 -->
        <div class="spot-list">
          <div
            v-for="spot in filteredSpots" :key="spot.id"
            class="spot-item"
            :class="{ selected: sceneStore.selectedSpot?.id === spot.id }"
            @click="sceneStore.selectSpot(spot)"
          >
            <div class="spot-item-icon" :style="{ background: themeColor(spot.theme) + '18', color: themeColor(spot.theme) }">
              <component :is="themeIcon(spot.theme)" :size="13" :stroke-width="1.5" />
            </div>
            <div class="spot-item-body">
              <span class="spot-item-name">{{ spot.name }}</span>
              <span class="spot-item-meta">{{ spot.province }} · {{ spot.desc }}</span>
            </div>
            <div class="spot-item-right">
              <span class="theme-badge" :style="{ color: themeColor(spot.theme), background: themeColor(spot.theme)+'18' }">
                {{ themeLabel(spot.theme) }}
              </span>
              <span v-if="spot.distance != null" class="dist-badge">{{ formatDist(spot.distance) }}</span>
              <Check v-if="sceneStore.selectedSpot?.id === spot.id" :size="13" :stroke-width="2.5" class="check-ico" />
            </div>
          </div>
          <div v-if="filteredSpots.length === 0" class="spot-empty">
            <SearchX :size="20" :stroke-width="1" />
            <p>未找到"{{ searchText }}"相关景区</p>
          </div>
        </div>
      </div>

      <!-- 分隔线 -->
      <div class="section-divider" />

      <!-- 第二步：选择身份 -->
      <div class="step-section" :class="{ dimmed: !sceneStore.selectedSpot }">
        <div class="step-label">
          <span class="step-num">2</span>选择身份
          <span v-if="!sceneStore.selectedSpot" class="step-tip">（请先选择景区）</span>
        </div>

        <div class="entry-list">
          <router-link to="/tourist" class="entry-card tourist-card" :class="{ disabled: !sceneStore.selectedSpot }" @click.prevent="goTourist">
            <div class="entry-card-inner">
              <div class="entry-icon tourist-icon">
                <Compass :size="18" :stroke-width="1.5" />
              </div>
              <div class="entry-body">
                <div class="entry-header">
                  <h2>游客导览</h2>
                  <span class="entry-badge tourist-badge">游客</span>
                </div>
                <p class="entry-desc">与数字讲解员对话，探索景区每处胜景</p>
              </div>
              <ChevronRight :size="16" :stroke-width="1.5" class="entry-arrow" />
            </div>
          </router-link>

          <router-link to="/admin" class="entry-card admin-card">
            <div class="entry-card-inner">
              <div class="entry-icon admin-icon">
                <LayoutDashboard :size="18" :stroke-width="1.5" />
              </div>
              <div class="entry-body">
                <div class="entry-header">
                  <h2>管理后台</h2>
                  <span class="entry-badge admin-badge">管理员</span>
                </div>
                <p class="entry-desc">景区运营管理与数字人配置中心</p>
              </div>
              <ChevronRight :size="16" :stroke-width="1.5" class="entry-arrow" />
            </div>
          </router-link>
        </div>
      </div>

      <p class="select-footer">通义万相 · 智能驱动</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useSceneStore } from '@/stores/scene'
import {
  Landmark, Compass, LayoutDashboard, Check, ChevronRight,
  MapPin, Search, Navigation, X, AlertCircle,
  Loader2, SearchX, Mountain, Building2, Leaf, Flame, Cpu as CpuIcon
} from 'lucide-vue-next'

const router     = useRouter()
const sceneStore = useSceneStore()

const searchText  = ref('')
const searchFocus = ref(false)
const gpsLoading  = ref(false)
const gpsError    = ref('')
const gpsUsed     = ref(false)

// 每个景区附带的距离（GPS 后填入）
const spotsWithDist = ref(sceneStore.scenicSpots.map(s => ({ ...s, distance: null })))

const filteredSpots = computed(() => {
  let list = spotsWithDist.value
  if (searchText.value.trim()) {
    const q = searchText.value.trim()
    list = list.filter(s => s.name.includes(q) || s.province.includes(q) || s.desc.includes(q))
  }
  return list
})

function themeIcon(theme) {
  return { buddhist:'Mountain', nature:'Leaf', ancient_town:'Flame', historical:'Building2', modern:'CpuIcon' }[theme]
    ? ({ buddhist: Mountain, nature: Leaf, ancient_town: Flame, historical: Building2, modern: CpuIcon })[theme]
    : MapPin
}

function themeColor(theme) {
  return { buddhist:'#004098', nature:'#005A8B', ancient_town:'#1A5BAE', historical:'#002D70', modern:'#0052CC' }[theme] || '#004098'
}

function themeLabel(theme) {
  return { buddhist:'佛教文化', nature:'自然山水', ancient_town:'古镇民俗', historical:'历史遗址', modern:'现代主题' }[theme] || '综合'
}

function formatDist(m) {
  return m < 1000 ? `${Math.round(m)}m` : `${(m/1000).toFixed(1)}km`
}

function haversine(lat1, lng1, lat2, lng2) {
  const R = 6371000, toRad = d => d * Math.PI / 180
  const dLat = toRad(lat2 - lat1), dLng = toRad(lng2 - lng1)
  const a = Math.sin(dLat/2)**2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng/2)**2
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a))
}

function handleGPS() {
  if (!navigator.geolocation) { gpsError.value = '浏览器不支持 GPS 定位'; return }
  gpsLoading.value = true; gpsError.value = ''
  navigator.geolocation.getCurrentPosition(
    pos => {
      const { latitude: lat, longitude: lng } = pos.coords
      spotsWithDist.value = spotsWithDist.value.map(s => ({
        ...s,
        distance: haversine(lat, lng, s.lat, s.lng)
      })).sort((a, b) => a.distance - b.distance)
      gpsUsed.value = true
      gpsLoading.value = false
      // 自动选中最近景区
      if (!sceneStore.selectedSpot) sceneStore.selectSpot(spotsWithDist.value[0])
    },
    err => {
      gpsLoading.value = false
      gpsError.value = err.code === 1 ? '定位权限被拒绝，请手动选择' : '定位失败，请手动选择'
    },
    { timeout: 8000 }
  )
}

function goTourist() {
  if (!sceneStore.selectedSpot) return
  router.push('/tourist')
}
</script>

<style scoped lang="scss">
.home {
  display: flex;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

/* ── 左：品牌面板 ─────────────────────────────── */
.brand-panel {
  width: 300px;
  flex-shrink: 0;
  background: linear-gradient(168deg, #030C1E 0%, #071428 50%, #030C1E 100%);
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 48px 36px;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    inset: 0;
    background:
      radial-gradient(ellipse at 90% 8%, rgba(0,64,152,0.08) 0%, transparent 55%),
      radial-gradient(ellipse at 10% 85%, rgba(45,122,79,0.05) 0%, transparent 50%);
    pointer-events: none;
    z-index: 0;
  }
}

.brand-mountain {
  position: absolute;
  bottom: 0; left: 0; right: 0;
  height: 100px;
  pointer-events: none;
  z-index: 0;

  svg { width: 100%; height: 100%; display: block; }
}

.brand-body { position: relative; z-index: 1; }

.brand-mark {
  width: 42px; height: 42px;
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: var(--radius);
  display: flex; align-items: center; justify-content: center;
  color: var(--c-gold-2);
  margin-bottom: 22px;
}

.brand-name {
  font-family: var(--font-serif);
  font-size: 34px;
  font-weight: 700;
  color: #E9F3FF;
  letter-spacing: 3px;
  line-height: 1.25;
  margin-bottom: 16px;
}

.brand-rule {
  width: 28px; height: 2px;
  background: var(--c-gold);
  border-radius: 1px;
  margin-bottom: 10px;
}

.brand-sub {
  font-size: 11px;
  color: rgba(255,255,255,0.45);
  letter-spacing: 2.5px;
  margin-bottom: 20px;
}

/* 已选景区 */
.selected-spot {
  display: flex; align-items: center; gap: 10px;
  background: rgba(0,64,152,0.10);
  border: 1px solid rgba(0,64,152,0.22);
  border-radius: var(--radius-sm);
  padding: 9px 12px;
  margin-bottom: 20px;

  .spot-icon-wrap {
    width: 26px; height: 26px; border-radius: 6px;
    background: rgba(0,64,152,0.15); color: var(--c-gold-2);
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
  }
  .spot-name    { font-size: 13px; font-weight: 600; color: #E9F3FF; }
  .spot-province{ font-size: 10px; color: rgba(255,255,255,0.3); margin-top: 2px; }
}

.spot-placeholder {
  display: flex; align-items: center; gap: 7px;
  font-size: 11px; color: rgba(255,255,255,0.2);
  margin-bottom: 20px;
  svg { color: rgba(255,255,255,0.15); }
}

.brand-tags {
  display: flex; flex-direction: column; gap: 8px;
}

.brand-tag {
  display: flex; align-items: center; gap: 7px;
  font-size: 11px; color: rgba(255,255,255,0.25);
  svg { color: rgba(255,255,255,0.15); }
}

.brand-footer {
  position: relative; z-index: 1;
  display: flex; justify-content: space-between;
  font-size: 10px; color: rgba(255,255,255,0.15);
  letter-spacing: 0.5px;
}

/* ── 右：选择面板 ─────────────────────────────── */
.select-panel {
  flex: 1;
  background: var(--c-paper-2);
  display: flex;
  flex-direction: column;
  padding: 28px 32px;
  gap: 0;
  overflow-y: auto;
}

.step-section {
  transition: opacity 0.2s;
  &.dimmed { opacity: 0.5; pointer-events: none; }
}

.step-label {
  display: flex; align-items: center; gap: 8px;
  font-size: 12px; font-weight: 600; color: var(--c-ink-3);
  letter-spacing: 0.5px; margin-bottom: 12px;

  .step-num {
    width: 18px; height: 18px; border-radius: 50%;
    background: var(--c-gold); color: #fff;
    font-size: 10px; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
  }
  .step-tip { font-size: 11px; color: var(--c-ink-4); font-weight: 400; margin-left: 2px; }
}

.section-divider {
  height: 1px; background: var(--c-border); margin: 18px 0;
}

/* 搜索行 */
.search-row {
  display: flex; gap: 8px; margin-bottom: 8px;
}

.search-box {
  flex: 1; display: flex; align-items: center; gap: 7px;
  border: 1px solid var(--c-border); border-radius: var(--radius-sm);
  background: var(--c-surface); padding: 7px 10px;
  transition: all 0.15s;
  &.focused { border-color: var(--c-gold); box-shadow: 0 0 0 2px rgba(0,64,152,0.12); }
  .search-ico { color: var(--c-ink-4); flex-shrink: 0; }
  .search-input { flex:1; border:none; background:transparent; outline:none; font-size:12px; color:var(--c-ink); font-family:var(--font-sans); &::placeholder { color:var(--c-ink-4); } }
  .clear-btn { background:none; border:none; cursor:pointer; color:var(--c-ink-4); padding:0; display:flex; &:hover { color:var(--c-ink-3); } }
}

.gps-btn {
  display: flex; align-items: center; gap: 5px;
  padding: 7px 12px; border-radius: var(--radius-sm);
  border: 1px solid var(--c-border); background: var(--c-surface);
  font-size: 12px; color: var(--c-ink-3); cursor: pointer;
  transition: all 0.15s; font-family: var(--font-sans); white-space: nowrap;

  &:hover { border-color: var(--c-blue-bdr); color: var(--c-blue); background: var(--c-blue-bg); }
  &.loading { opacity: 0.7; pointer-events: none; }
  &.active { border-color: var(--c-blue-bdr); color: var(--c-blue); background: var(--c-blue-bg); }
}

.gps-err { font-size: 11px; color: var(--c-red); display:flex; align-items:center; gap:4px; margin-bottom:6px; }
.gps-ok  { font-size: 11px; color: var(--c-green); display:flex; align-items:center; gap:4px; margin-bottom:6px; }

/* 景区列表 */
.spot-list {
  max-height: 240px;
  overflow-y: auto;
  border: 1px solid var(--c-border);
  border-radius: var(--radius);
  background: var(--c-surface);
}

.spot-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 12px; cursor: pointer; transition: all 0.12s;
  border-bottom: 1px solid var(--c-border);
  &:last-child { border-bottom: none; }
  &:hover { background: var(--c-paper); }
  &.selected { background: var(--c-gold-bg); }

  .spot-item-icon { width:28px; height:28px; border-radius:6px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
  .spot-item-body { flex:1; min-width:0; }
  .spot-item-name { font-size:13px; font-weight:600; color:var(--c-ink); display:block; }
  .spot-item-meta { font-size:10px; color:var(--c-ink-4); margin-top:1px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; display:block; }

  .spot-item-right { display:flex; align-items:center; gap:6px; flex-shrink:0; }
  .theme-badge { font-size:9px; padding:1px 6px; border-radius:99px; white-space:nowrap; }
  .dist-badge  { font-size:10px; color:var(--c-blue); background:var(--c-blue-bg); padding:1px 6px; border-radius:99px; }
  .check-ico   { color:var(--c-gold); }
}

.spot-empty {
  display:flex; flex-direction:column; align-items:center; gap:6px;
  padding:24px; color:var(--c-ink-4);
  svg { color:var(--c-border-2); }
  p { font-size:12px; }
}

/* 身份选择 */
.entry-list {
  display: flex; gap: 10px;
}

.entry-card {
  flex: 1; display: block; text-decoration: none;
  border-radius: var(--radius-lg); border: 1px solid var(--c-border);
  background: var(--c-surface); box-shadow: var(--shadow-xs);
  transition: all 0.2s; overflow: hidden;

  &:hover:not(.disabled) {
    box-shadow: var(--shadow); transform: translateY(-1px);
    .entry-arrow { transform: translateX(3px); opacity: 1; }
  }
  &.tourist-card:hover:not(.disabled) { border-color: var(--c-gold-bdr); }
  &.admin-card:hover   { border-color: var(--c-blue-bdr); }
  &.disabled { opacity: 0.5; cursor: not-allowed; }
}

.entry-card-inner {
  display: flex; align-items: center; gap: 12px; padding: 16px;
}

.entry-icon {
  width: 38px; height: 38px; border-radius: var(--radius-sm);
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.tourist-icon { background:var(--c-gold-bg); color:var(--c-gold); border:1px solid var(--c-gold-bdr); }
.admin-icon   { background:var(--c-blue-bg); color:var(--c-blue); border:1px solid var(--c-blue-bdr); }

.entry-body { flex:1; min-width:0; }
.entry-header {
  display:flex; align-items:center; gap:7px; margin-bottom:3px;
  h2 { font-size:13px; font-weight:600; color:var(--c-ink); font-family:var(--font-serif); }
}
.entry-badge { font-size:9px; padding:1px 6px; border-radius:99px; font-weight:500; }
.tourist-badge { background:var(--c-gold-bg); color:var(--c-gold); border:1px solid var(--c-gold-bdr); }
.admin-badge   { background:var(--c-blue-bg); color:var(--c-blue); border:1px solid var(--c-blue-bdr); }
.entry-desc  { font-size:11px; color:var(--c-ink-4); line-height:1.5; }

.entry-arrow { color:var(--c-ink-4); flex-shrink:0; opacity:0.4; transition:all 0.2s; }

/* 底部 */
.select-footer {
  font-size:11px; color:var(--c-ink-4);
  margin-top:auto; padding-top:16px;
  letter-spacing: 0.5px;
}

/* 动画 */
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s, transform 0.2s; }
.fade-enter-from { opacity:0; transform:translateY(-4px); }
.fade-leave-to   { opacity:0; transform:translateY(4px); }

.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
