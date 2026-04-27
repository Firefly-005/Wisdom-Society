# 社团管理系统 - 前端

基于 React 18 + TypeScript + Vite + Ant Design 5.x 的社团管理系统前端项目。

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| React | 18.x | UI 框架 |
| TypeScript | 5.x | 类型安全 |
| Vite | 8.x | 构建工具 |
| Ant Design | 5.x | UI 组件库 |
| Zustand | 5.x | 状态管理 |
| React Router | 6.x | 路由管理 |
| Axios | 1.x | HTTP 客户端 |
| qrcode.react | 4.x | 二维码生成 |

## 环境要求

- **Node.js** >= 18.x（推荐 20.x LTS）
- **npm** >= 9.x 或 **pnpm** >= 8.x
- **MySQL** >= 8.0（后端数据库）
- **Python** >= 3.10（后端运行环境）
- **后端服务**运行在 `http://localhost:8000`

## 快速开始

### 1. 初始化数据库

确保本地已安装 MySQL 8.0+，然后执行：


脚本会自动：
- 创建 `club_management` 数据库
- 创建所有数据表
- 插入演示数据（3个用户、1个社团、2个活动）

### 2. 安装后端依赖

```bash
# 在项目根目录执行
pip install -r requirements.txt
```

### 3. 启动后端服务

```bash
# 在项目根目录执行
python run.py
```

后端启动在 **http://localhost:8000**，API文档：**http://localhost:8000/docs**

### 4. 安装前端依赖

```bash
cd frontend
npm install
```

### 5. 配置前端环境变量

创建 `frontend/.env` 文件（可选，默认值已适配本地开发）：

```env
# API 基础地址（默认 http://localhost:8000/api/v1）
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### 6. 启动前端开发服务器

```bash
cd frontend
npm run dev
```fastapi dev


启动后访问：**http://localhost:5173**

### 7. 构建生产版本

```bash
cd frontend
npm run build
```

构建产物输出到 `frontend/dist/` 目录。

## 项目结构

```
frontend/
├── public/                  # 静态资源
├── src/
│   ├── api/                 # API 接口层
│   │   ├── request.ts       # Axios 实例（拦截器、Token 注入）
│   │   ├── auth.ts          # 认证模块 API
│   │   ├── clubs.ts         # 社团管理 API
│   │   ├── events.ts        # 活动管理 API
│   │   ├── checkins.ts      # 签到管理 API
│   │   ├── governance.ts    # 招新治理 API
│   │   ├── lottery.ts       # 抽奖积分 API
│   │   ├── recommend.ts     # 智能推荐 API
│   │   ├── dashboard.ts     # 数据看板 API
│   │   └── conflict.ts      # 冲突检测 API
│   ├── stores/              # Zustand 状态管理
│   │   ├── authStore.ts     # 认证状态（user、token、role）
│   │   └── themeStore.ts    # 主题状态（dark/light）
│   ├── router/              # 路由配置
│   │   ├── index.tsx        # 路由定义
│   │   └── AuthGuard.tsx    # 路由守卫（角色校验）
│   ├── layouts/             # 布局组件
│   │   └── MainLayout.tsx   # 主布局（侧边栏+顶栏+内容区）
│   ├── pages/               # 页面组件
│   │   ├── auth/            # 登录/注册
│   │   ├── dashboard/       # 数据看板
│   │   ├── clubs/           # 社团管理
│   │   ├── events/          # 活动管理
│   │   ├── checkins/        # 签到管理
│   │   ├── governance/      # 招新治理
│   │   ├── lottery/         # 抽奖积分
│   │   ├── recommend/       # 智能推荐
│   │   └── conflict/        # 冲突检测
│   ├── components/          # 通用组件
│   ├── hooks/               # 自定义 Hooks
│   ├── utils/               # 工具函数
│   └── styles/              # 全局样式
├── index.html               # HTML 入口
├── vite.config.ts           # Vite 配置
├── tsconfig.json            # TypeScript 配置
└── package.json             # 依赖管理
```

## 前后端对接说明

### API 基础配置

`src/api/request.ts` 中配置了 Axios 实例：

- **baseURL**: `http://localhost:8000/api/v1`（可通过 `VITE_API_BASE_URL` 环境变量覆盖）
- **请求拦截器**: 自动从 localStorage 读取 token，注入 `Authorization: Bearer xxx` 请求头
- **响应拦截器**: 统一错误处理
  - `401` → 清除 token，跳转登录页
  - `403` → 提示权限不足
  - `404` → 提示资源不存在
  - `500` → 提示服务器错误

### 认证流程

```
用户登录 → POST /auth/login → 获取 token → 存入 localStorage
    ↓
页面刷新 → 从 localStorage 读取 token → GET /auth/me → 获取用户信息
    ↓
路由守卫 → 检查 user.role → 允许/拒绝访问
```

### 后端 API 列表

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 认证 | POST | `/auth/login` | 登录（form-data） |
| 认证 | POST | `/auth/register` | 注册 |
| 认证 | GET | `/auth/me` | 获取当前用户 |
| 社团 | GET/POST | `/clubs/` | 社团列表/创建 |
| 社团 | GET/PUT | `/clubs/{id}` | 社团详情/编辑 |
| 活动 | GET/POST | `/events/` | 活动列表/创建 |
| 活动 | GET | `/events/upcoming` | 即将开始的活动 |
| 活动 | GET | `/events/club/{club_id}` | 社团活动列表 |
| 签到 | GET | `/checkins/event/{event_id}/qrcode` | 获取签到二维码 |
| 签到 | POST | `/checkins/qrcode` | 二维码签到 |
| 签到 | POST | `/checkins/code` | 签到码签到 |
| 签到 | GET | `/checkins/my-history` | 签到历史 |
| 招新 | POST | `/governance/recruitments` | 发布招新 |
| 招新 | POST | `/governance/applications` | 提交申请 |
| 招新 | PUT | `/governance/applications/{id}/review` | 审核申请 |
| 缴费 | POST | `/governance/payments/{id}` | 缴费 |
| 学分 | GET/POST | `/governance/credits` | 学分管理 |
| 换届 | POST | `/governance/elections` | 发起选举 |
| 抽奖 | POST | `/lottery/signin-bonus` | 每日签到 |
| 抽奖 | POST | `/lottery/draw` | 抽奖 |
| 抽奖 | GET | `/lottery/points` | 积分查询 |
| 推荐 | GET | `/recommend/events` | 推荐活动 |
| 推荐 | GET | `/recommend/hot-events` | 热门活动 |
| 看板 | GET | `/dashboard/overview` | 概览统计 |
| 看板 | GET | `/dashboard/club-ranking` | 社团排行 |
| 看板 | GET | `/dashboard/checkin-heatmap` | 签到热力图 |
| 冲突 | GET | `/conflict/user-check` | 时间冲突检测 |
| 冲突 | GET | `/conflict/venue-check` | 场地冲突检测 |
| 冲突 | GET | `/conflict/suggest-time` | 时间建议 |
| WS | WS | `/ws/checkin/{event_id}` | 实时签到推送 |

## 启动完整项目（完整流程）

### 第一步：初始化数据库

```bash
# 确保 MySQL 已启动，然后执行
cd d:\PythonProject\Intelligent_Community

```

### 第二步：启动后端

```bash
cd d:\PythonProject\Intelligent_Community
python run.py
```

### 第三步：启动前端

```bash
cd d:\PythonProject\Intelligent_Community\frontend
npm run dev
```

### 访问地址

- 前端页面：**http://localhost:5173**
- API文档：**http://localhost:8000/docs**
- 健康检查：**http://localhost:8000/health**

### 测试账号

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| zhangwei | 123456 | student（社长） | 计算机协会社长 |
| liping | 123456 | teacher（成员） | 计算机协会成员 |
| wangqiang | 123456 | student（成员） | 计算机协会成员 |

## 功能模块

- [x] 用户认证（登录/注册/权限控制）
- [x] 社团管理（创建/列表/详情/编辑）
- [ ] 活动管理（创建/列表/签到码）
- [x] 签到管理（二维码/签到码/实时推送）
- [ ] 招新治理（申请/审核/缴费/学分/换届）
- [ ] 抽奖积分（每日签到/抽奖转盘/积分历史）
- [ ] 智能推荐（推荐活动/热门活动）
- [ ] 数据看板（概览统计/排行/热力图）
- [ ] 冲突检测（时间冲突/场地冲突/时间建议）

> ✅ 已完成 &nbsp; 🚧 开发中 &nbsp; ❌ 待开发
