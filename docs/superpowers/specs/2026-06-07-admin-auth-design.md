# 管理后台登录注册功能设计

## 概述

为管理后台 `/admin` 增加登录/注册保护，采用 Session Cookie 认证，新增独立登录页 `/admin/login`，通过路由守卫拦截未登录访问。

---

## 架构

### 新增文件

| 文件 | 职责 |
|------|------|
| `frontend/src/views/AdminLoginView.vue` | 登录/注册页面（含两个 Tab） |
| `frontend/src/stores/auth.js` | Pinia store，维护登录态和用户信息 |

### 修改文件

| 文件 | 变动内容 |
|------|----------|
| `frontend/src/router/index.js` | 新增 `/admin/login` 路由；添加导航守卫 |
| `frontend/src/views/AdminView.vue` | 顶部 Header 增加账号名 + 退出按钮 |

---

## 认证流程

```
用户访问 /admin（或任意 /admin/* 子路由）
  └── 路由守卫调用 GET /api/auth/me
        ├── 200 OK → 写入 auth store → 放行进入管理后台
        └── 401    → redirect 到 /admin/login
                        ↓
              登录 Tab：POST /api/auth/login { username, password }
              注册 Tab：POST /api/auth/register { username, password }
                        ↓
              服务端写入 httpOnly Session Cookie
                        ↓
              前端 redirect 回 /admin
```

---

## 后端接口约定

| 方法 | 路径 | 请求体 | 成功响应 | 失败响应 |
|------|------|--------|----------|----------|
| POST | `/api/auth/register` | `{ username, password }` | `200 { username }` | `409` 用户已存在 |
| POST | `/api/auth/login` | `{ username, password }` | `200 { username }` | `401` 用户名或密码错误 |
| GET  | `/api/auth/me` | — | `200 { username }` | `401` 未登录 |
| POST | `/api/auth/logout` | — | `200` | — |

Cookie 由服务端设置，属性：`httpOnly`、`SameSite=Lax`、合理过期时间。

---

## 前端组件设计

### AdminLoginView.vue

- 居中卡片，深色背景，沿用现有 CSS 变量风格
- 顶部显示系统名称和景区图标
- 两个 Tab：**登录** / **注册**
  - 登录：用户名 + 密码 + 提交按钮
  - 注册：用户名 + 密码 + 确认密码 + 提交按钮
- 前端校验：注册时两次密码不一致则提示，不发请求
- 提交中：按钮 loading 状态
- 后端错误：表单下方红色提示文字（不使用弹窗）
- 登录/注册成功：300ms 后跳转 `/admin`
- 左下角「← 返回游客端」链接

### auth.js（Pinia store）

```js
state: {
  user: null,       // { username } 或 null
  checked: false,   // 是否已完成首次 /me 检查
}
actions:
  checkSession()   // GET /api/auth/me
  login()          // POST /api/auth/login
  register()       // POST /api/auth/register
  logout()         // POST /api/auth/logout → 清空 user → redirect /admin/login
```

### 路由守卫（router/index.js）

```js
router.beforeEach(async (to) => {
  if (!to.path.startsWith('/admin')) return true
  if (to.path === '/admin/login') return true
  const auth = useAuthStore()
  if (!auth.checked) await auth.checkSession()
  if (!auth.user) return '/admin/login'
})
```

### AdminView.vue Header 修改

顶部右侧增加：
- 账号名（如 `👤 admin`）
- 退出按钮 → 调用 `auth.logout()`

---

## 错误处理

| 场景 | 处理方式 |
|------|----------|
| 注册时用户名已存在 | 后端返回 409，前端提示「用户名已被注册」 |
| 登录失败 | 后端返回 401，前端提示「用户名或密码错误」 |
| `/api/auth/me` 网络异常 | 视为未登录，跳转登录页 |
| 已登录访问 `/admin/login` | 自动跳转 `/admin` |
| 管理后台接口返回 401 | 清空 auth store，跳转登录页 |
