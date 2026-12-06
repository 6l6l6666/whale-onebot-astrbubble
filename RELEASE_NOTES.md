## v1.0.0-astrbubble · 基于官方手机端 1.2.45

首次发布。能给官方 whale-onebot 手机端直接接上 AstrBot，并免去每次改配置都要重打包。

### 新增
- **AstrBot 反向 WebSocket**：主动连 `ws://127.0.0.1:6199/ws`，`X-Client-Role: Universal`，断线自动重连（退避上限 30s，最多 200 次）
- **6198 配置台**：`GET /`、`/status`、`POST /save`、`POST /quicklogin`、`GET /logins`、`GET|POST /seed`
  - 页面 2 秒自动刷新，显示连接状态与最近 12 条状态变化
  - 改地址/Token 后即时重连，**不必重装 APK**
- **开机免扫码快登**：启动时探测内核票据，命中即 `quickLoginWithUin` 上线，失败自动回落到原扫码流程
- **设备身份唯一**：`device-seed` 派生设备名，同机重启不变、跨机不重名；`/seed` 可导出导入，重装后保住身份
- **反连失败自诊**：断开时做 TCP 预检，日志直接给结论
  - `ECONNREFUSED` → AstrBot 没启动 / 端口错
  - `ETIMEDOUT` → 地址不通
  - `端口连通，但 WebSocket 握手没成` → Token 或路径 `/ws` 不对

### 修复
- 配置口改为**进程启动即监听**，待扫码阶段也能打开（原实现要等 QQ 登录后才起）
- 重复 `listen` 导致的 `EADDRINUSE 127.0.0.1:6198` 已消除
- Token 长度限制 `16 → 1`，与 AstrBot 侧「任意非空字符串」对齐；两边都留空则不校验

### 已知限制
- 无原生 UI 入口，6198 只能浏览器访问；App 卡片上仅有一处文字提示
- 快登依赖 `login.db` 票据，登录后需让进程正常收尾（别立刻强杀）
- 首次登录后 12 小时风控黄灯限速，官方策略，未改
- 仅 arm64

### 安装
**先卸载原版 whale**（debug 签名，与原版不兼容），装本包；之后升级可覆盖安装，勿卸载。

### 附件
- `whale-onebot-1.2.45.bubble.apk` — sha256 `18042684a4080024fcf2902fedcf961d12c93e2678b5dfb625559b78a3c3cab7`
