# 管理后台登录注册 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为管理后台 `/admin` 增加基于 Session Cookie 的登录/注册保护，未登录时自动跳转 `/admin/login`。

**Architecture:** 新建 Pinia auth store 封装所有认证请求；新建独立登录页 AdminLoginView；在 Vue Router 导航守卫中调用 `checkSession()` 决定是否放行；AdminView 顶部增加账号名和退出按钮。

**Tech Stack:** Vue 3 + Vite、Pinia、Vue Router 4、Element Plus、axios

---

## 文件清单

| 操作 | 路径 | 职责 |
|------|------|------|
| 新建 | `frontend/src/stores/auth.js` | 认证状态 + 四个 action |
| 新建 | `frontend/src/views/AdminLoginView.vue` | 登录/注册双 Tab 页 |
| 修改 | `frontend/src/router/index.js` | 新增路由 + 导航守卫 |
| 修改 | `frontend/src/views/AdminView.vue` | Header 增加账号名 + 退出按钮 |

---

## Task 1：新建 auth.js Pinia Store

**Files:**
- Create: `frontend/src/stores/auth.js`

- [ ] **Step 1: 创建文件，写入完整 store**

`frontend/src/stores/auth.js`:
```js
import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  const user    = ref(null)   // { username } 或 null
  const checked = ref(false)  // 是否已做过 /me 检查

  async function checkSession() {
    try {
      const res = await axios.get('/api/auth/me', { withCredentials: true })
      user.value = res.data
    } catch {
      user.value = null
    } finally {
      checked.value = true
    }
  }

  async function login(username, password) {
    const res = await axios.post('/api/auth/login', { username, password }, { withCredentials: true })
    user.value = res.data
  }

  async function register(username, password) {
    const res = await axios.post('/api/auth/register', { username, password }, { withCredentials: true })
    user.value = res.data
  }

  async function logout(router) {
    try {
      await axios.post('/api/auth/logout', {}, { withCredentials: true })
    } catch { /* 无论后端是否报错都清空本地状态 */ }
    user.value = null
    checked.value = false
    router.push('/admin/login')
  }

  return { user, checked, checkSession, login, register, logout }
})
```

- [ ] **Step 2: 验证文件语法**

在终端运行：
```bash
cd D:\Desktop\数字人\frontend && node --input-type=module < src/stores/auth.js
```
预期：无报错（若有 `Cannot use import`，说明 Node 版本问题，忽略，Vite 会处理）

---

## Task 2：新建 AdminLoginView.vue

**Files:**
- Create: `frontend/src/views/AdminLoginView.vue`

- [ ] **Step 1: 创建文件，写入完整组件**

`frontend/src/views/AdminLoginView.vue`:
```vue
<template>
  <div class="login-page">
    <div class="login-bg" />

    <div class="login-card">
      <!-- 标题 -->
      <div class="login-title">
        <span class="login-icon">⛩</span>
        <h2>景区AI数字人</h2>
        <p>管理后台</p>
      </div>

      <!-- Tab 切换 -->
      <div class="login-tabs">
        <button
          class="tab-btn" :class="{ active: tab === 'login' }"
          @click="switchTab('login')"
        >登录</button>
        <button
          class="tab-btn" :class="{ active: tab === 'register' }"
          @click="switchTab('register')"
        >注册</button>
      </div>

      <!-- 表单 -->
      <div class="login-form">
        <div class="form-item">
          <label>用户名</label>
          <el-input v-model="username" placeholder="请输入用户名" @keyup.enter="submit" />
        </div>
        <div class="form-item">
          <label>密码</label>
          <el-input v-model="password" type="password" placeholder="请输入密码" show-password @keyup.enter="submit" />
        </div>
        <div v-if="tab === 'register'" class="form-item">
          <label>确认密码</label>
          <el-input v-model="confirmPassword" type="password" placeholder="再次输入密码" show-password @keyup.enter="submit" />
        </div>

        <!-- 错误提示 -->
        <div v-if="errorMsg" class="error-msg">{{ errorMsg }}</div>

        <!-- 提交按钮 -->
        <el-button
          class="submit-btn" type="primary" :loading="loading"
          @click="submit"
        >{{ tab === 'login' ? '登录' : '注册' }}</el-button>
      </div>

      <!-- 返回游客端 -->
      <div class="back-link">
        <el-button text @click="$router.push('/')">← 返回游客端</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth   = useAuthStore()

const tab             = ref('login')
const username        = ref('')
const password        = ref('')
const confirmPassword = ref('')
const loading         = ref(false)
const errorMsg        = ref('')

function switchTab(t) {
  tab.value = t
  errorMsg.value = ''
  password.value = ''
  confirmPassword.value = ''
}

async function submit() {
  errorMsg.value = ''
  if (!username.value.trim() || !password.value) {
    errorMsg.value = '用户名和密码不能为空'
    return
  }
  if (tab.value === 'register' && password.value !== confirmPassword.value) {
    errorMsg.value = '两次密码输入不一致'
    return
  }

  loading.value = true
  try {
    if (tab.value === 'login') {
      await auth.login(username.value.trim(), password.value)
    } else {
      await auth.register(username.value.trim(), password.value)
    }
    setTimeout(() => router.push('/admin'), 300)
  } catch (e) {
    const status = e?.response?.status
    if (tab.value === 'login') {
      errorMsg.value = status === 401 ? '用户名或密码错误' : '登录失败，请稍后重试'
    } else {
      errorMsg.value = status === 409 ? '用户名已被注册' : '注册失败，请稍后重试'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  width: 100vw; height: 100vh;
  display: flex; align-items: center; justify-content: center;
  background: #1a0a00; position: relative; overflow: hidden;
}

.login-bg {
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 50% 40%, rgba(201,168,76,0.08) 0%, transparent 70%);
}

.login-card {
  position: relative; z-index: 1;
  width: 360px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
  padding: 36px 32px 28px;
  backdrop-filter: blur(12px);
}

.login-title {
  text-align: center; margin-bottom: 28px;
  .login-icon { font-size: 40px; display: block; margin-bottom: 8px; }
  h2 { margin: 0; font-size: 20px; font-weight: 700; color: #C9A84C; letter-spacing: 2px; }
  p  { margin: 4px 0 0; font-size: 12px; color: rgba(255,255,255,0.35); }
}

.login-tabs {
  display: flex; border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 24px;
  .tab-btn {
    flex: 1; background: none; border: none; padding: 10px 0;
    font-size: 14px; color: rgba(255,255,255,0.4); cursor: pointer;
    border-bottom: 2px solid transparent; margin-bottom: -1px; transition: all 0.2s;
    &.active { color: #C9A84C; border-bottom-color: #C9A84C; }
    &:hover:not(.active) { color: rgba(255,255,255,0.7); }
  }
}

.login-form {
  display: flex; flex-direction: column; gap: 16px;
}

.form-item {
  display: flex; flex-direction: column; gap: 6px;
  label { font-size: 12px; color: rgba(255,255,255,0.5); }
}

:deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.12);
  box-shadow: none;
  &:hover, &.is-focus { border-color: #C9A84C; }
}
:deep(.el-input__inner) { color: #F5E6C8; }

.error-msg {
  font-size: 12px; color: #FF6B6B;
  padding: 8px 12px; border-radius: 6px;
  background: rgba(255,107,107,0.1); border: 1px solid rgba(255,107,107,0.2);
}

.submit-btn {
  width: 100%; margin-top: 4px;
  background: linear-gradient(135deg, #C9A84C, #FFD700);
  border: none; color: #1a0a00; font-weight: 700; font-size: 15px;
  height: 42px; border-radius: 8px;
  &:hover { opacity: 0.9; }
}

.back-link {
  text-align: center; margin-top: 20px;
  :deep(.el-button) { color: rgba(255,255,255,0.3); font-size: 12px; }
}
</style>
```

- [ ] **Step 2: 在浏览器验证页面可渲染（完成 Task 3 后操作）**

访问 `http://localhost:5173/admin/login`，应看到居中卡片、登录/注册 Tab、三个输入框。

---

## Task 3：修改 router/index.js

**Files:**
- Modify: `frontend/src/router/index.js`

- [ ] **Step 1: 替换 router/index.js 全部内容**

`frontend/src/router/index.js`:
```js
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/',
    name: 'Tourist',
    component: () => import('@/views/TouristView.vue'),
    meta: { title: '智慧景区 · AI数字人导览' }
  },
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('@/views/AdminLoginView.vue'),
    meta: { title: '管理后台 · 登录' }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/AdminView.vue'),
    meta: { title: '数字人形象管理', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.afterEach((to) => {
  document.title = to.meta.title || '景区数字人导览'
})

router.beforeEach(async (to) => {
  // 已登录用户访问登录页 → 跳回管理后台
  if (to.path === '/admin/login') {
    const auth = useAuthStore()
    if (!auth.checked) await auth.checkSession()
    if (auth.user) return '/admin'
    return true
  }

  // 需要认证的页面
  if (to.meta.requiresAuth) {
    const auth = useAuthStore()
    if (!auth.checked) await auth.checkSession()
    if (!auth.user) return '/admin/login'
  }
})

export default router
```

- [ ] **Step 2: 验证路由守卫生效**

确保 `npm run dev` 正在运行，在浏览器：
1. 访问 `http://localhost:5173/admin` → 应跳转到 `/admin/login`
2. 访问 `http://localhost:5173/admin/login` → 应显示登录页（不再跳转）
3. 访问 `http://localhost:5173/` → 应正常显示游客端（不受影响）

- [ ] **Step 3: 提交**

```bash
cd D:\Desktop\数字人\frontend
git add src/stores/auth.js src/views/AdminLoginView.vue src/router/index.js
git commit -m "feat: add admin login/register with session cookie auth"
```

---

## Task 4：修改 AdminView.vue — 顶部增加账号信息和退出

**Files:**
- Modify: `frontend/src/views/AdminView.vue` (admin-header 区域)

- [ ] **Step 1: 在 AdminView.vue 的 `<script setup>` 顶部增加 auth 导入**

找到 `script setup` 开头，在现有 import 后追加：
```js
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
```

在 `const sceneStore = useSceneStore()` 下方追加：
```js
const authStore = useAuthStore()
const router    = useRouter()

function handleLogout() {
  authStore.logout(router)
}
```

- [ ] **Step 2: 修改 admin-header 模板，增加账号名和退出按钮**

找到 `<div class="admin-header">` 内的 `<span class="powered-by">` 行，在其后追加：
```html
<div class="header-user" v-if="authStore.user">
  <span class="user-name">👤 {{ authStore.user.username }}</span>
  <el-button size="small" text @click="handleLogout" class="logout-btn">退出登录</el-button>
</div>
```

- [ ] **Step 3: 在 admin-header 的 `<style scoped>` 中追加样式**

在 `.admin-header` 规则块末尾（`}` 前面）追加：
```scss
  .header-user {
    display: flex; align-items: center; gap: 10px;
    .user-name { font-size: 13px; color: rgba(255,255,255,0.6); }
    .logout-btn { color: rgba(255,255,255,0.35); font-size: 12px;
      &:hover { color: #FF6B6B; }
    }
  }
```

- [ ] **Step 4: 浏览器端对端验证**

后端若未启动，用以下方式绕过验证测试 UI：

在浏览器控制台执行（手动注入登录态模拟）：
```js
// 临时绕过：直接写入 pinia store（仅用于 UI 验证）
const { useAuthStore } = await import('/src/stores/auth.js')
const auth = useAuthStore()
auth.user = { username: 'admin' }
auth.checked = true
```
然后访问 `/admin`，应看到顶部显示 `👤 admin` 和 `退出登录` 按钮。

- [ ] **Step 5: 验证退出流程**

点击「退出登录」，应跳转到 `/admin/login`，再访问 `/admin` 应再次跳转回 `/admin/login`。

- [ ] **Step 6: 提交**

```bash
cd D:\Desktop\数字人\frontend
git add src/views/AdminView.vue
git commit -m "feat: show account name and logout button in admin header"
```

---

## Task 5：后端接口（FastAPI）

> 此 Task 为后端实现指引，如后端已实现可跳过。

**Files:**
- Create: `backend/routers/auth_router.py`
- Modify: `backend/main.py`

- [ ] **Step 1: 创建 auth_router.py**

`backend/routers/auth_router.py`:
```python
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel
import hashlib, secrets, json
from pathlib import Path

router = APIRouter(prefix="/api/auth", tags=["auth"])

USERS_FILE = Path(__file__).parent.parent / "data" / "users.json"
SESSIONS: dict[str, str] = {}  # session_token → username（内存，重启清空）

def _load_users() -> dict:
    if not USERS_FILE.exists():
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        USERS_FILE.write_text("{}")
    return json.loads(USERS_FILE.read_text())

def _save_users(users: dict):
    USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2))

def _hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

class AuthBody(BaseModel):
    username: str
    password: str

@router.post("/register")
def register(body: AuthBody, response: Response):
    users = _load_users()
    if body.username in users:
        raise HTTPException(status_code=409, detail="用户名已被注册")
    users[body.username] = _hash_pw(body.password)
    _save_users(users)
    token = secrets.token_hex(32)
    SESSIONS[token] = body.username
    response.set_cookie("session", token, httponly=True, samesite="lax", max_age=86400 * 7)
    return {"username": body.username}

@router.post("/login")
def login(body: AuthBody, response: Response):
    users = _load_users()
    if users.get(body.username) != _hash_pw(body.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = secrets.token_hex(32)
    SESSIONS[token] = body.username
    response.set_cookie("session", token, httponly=True, samesite="lax", max_age=86400 * 7)
    return {"username": body.username}

@router.get("/me")
def me(request: Request):
    token = request.cookies.get("session")
    username = SESSIONS.get(token) if token else None
    if not username:
        raise HTTPException(status_code=401, detail="未登录")
    return {"username": username}

@router.post("/logout")
def logout(request: Request, response: Response):
    token = request.cookies.get("session")
    if token:
        SESSIONS.pop(token, None)
    response.delete_cookie("session")
    return {"ok": True}
```

- [ ] **Step 2: 在 main.py 中注册路由**

找到 `backend/main.py`，在其他 `include_router` 行附近追加：
```python
from routers.auth_router import router as auth_router
app.include_router(auth_router)
```

- [ ] **Step 3: 验证后端接口**

启动后端后，用 curl 验证：
```bash
# 注册
curl -c cookies.txt -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'
# 预期: {"username":"admin"}

# 查询会话
curl -b cookies.txt http://localhost:8000/api/auth/me
# 预期: {"username":"admin"}

# 退出
curl -b cookies.txt -c cookies.txt -X POST http://localhost:8000/api/auth/logout
curl -b cookies.txt http://localhost:8000/api/auth/me
# 预期: 401
```

- [ ] **Step 4: 提交**

```bash
cd D:\Desktop\数字人
git add backend/routers/auth_router.py backend/main.py
git commit -m "feat: add session-based auth API (register/login/me/logout)"
```

---

## Task 6：端对端联调验证

- [ ] **Step 1: 同时启动前后端**

终端 1（后端）：
```bash
cd D:\Desktop\数字人\backend
uvicorn main:app --reload --port 8000
```
终端 2（前端）：
```bash
cd D:\Desktop\数字人\frontend
npm run dev
```

- [ ] **Step 2: 完整流程验证**

按顺序操作：

1. 浏览器访问 `http://localhost:5173/admin` → 应跳转到 `/admin/login`
2. 点「注册」Tab，输入用户名 `admin`、密码 `123456`，点注册 → 应跳转到 `/admin`，顶部显示 `👤 admin`
3. 刷新页面 → 应保持在 `/admin`（Session Cookie 有效）
4. 点「退出登录」→ 跳转到 `/admin/login`
5. 用同一账号点「登录」Tab 登录 → 应成功跳入 `/admin`
6. 访问 `http://localhost:5173/admin/login`（已登录状态）→ 应自动跳转 `/admin`

- [ ] **Step 3: 错误场景验证**

1. 登录输入错误密码 → 应显示「用户名或密码错误」红色提示
2. 注册已存在用户名 → 应显示「用户名已被注册」
3. 注册两次密码不一致 → 前端直接提示，不发请求
4. 用户名或密码为空提交 → 前端直接提示
