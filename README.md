# Whale OneBot · AstrBot Bubble 版（Android 手机端）

**把 [whale-onebot](https://github.com/18477514055/whale-onebot) 的手机端，改成能直接接 AstrBot 的版本。**

自用改版，基于官方手机端 `whale-onebot 1.2.45`（协议端 QQ `3.2.32`）。不拆壳、不改 dex、不动 XML —— 只改 APK 里那批**明文 JS**（`assets/container-bot.mjs`、`assets/qq-protocol/*.mjs`），等价于改源码，然后重签名。

---

## 改了什么

| # | 改动 | 解决的问题 |
|---|---|---|
| 1 | 设备名由 `device-seed` 派生（`sha256('whale-host-v2:'+seed)` → 机型池） | 官方在 Android 上取 `os.hostname()`，恒为 `localhost`，所有手机设备名相同；现在每台唯一、重启不变 |
| 2 | 新增 AstrBot 反向 WebSocket 客户端 | 官方只有 OneBot 服务端（13800/13801），而 AstrBot 的 `aiocqhttp` **只做反向 WS 服务端**，必须由 whale 主动连过去 |
| 3 | 新增 `6198` 配置台（页面 + 7 个接口） | 官方没有任何改地址/换 Token 的入口，每次都要重打包 |
| 4 | 配置口改为**进程启动即监听** | 早期实现要等 QQ 登录成功才起，待扫码阶段打不开 |
| 5 | 开机自动免扫码快登（一次，失败回落扫码） | 官方 `componentPlan().autoLogin` 恒为 `false`，任何一档都不自动发起登录 |
| 6 | 反连失败时做 TCP 预检并输出中文结论 | 官方只有 `state=disconnected`，看不出是端口没开还是 Token 不对 |
| 7 | Token 长度限制 `16 → 1` | 官方 transport 层强制 ≥16 字符，而 AstrBot 侧任意字符串都接受，两边不对称 |

完整改动清单与函数级定位见 [`docs/使用教程.md`](docs/使用教程.md) 第十节。

---

## 现在能做什么

- 装完自动部署容器 → **冷启动不扫码**，票据在就直接上线（日志 `AUTO_QUICK probe ... hit=true` → `quick-login accepted`）
- QQ 在线后自动连 AstrBot（`astrbot reverse state=connected attempts=1`）
- 浏览器打开 `http://127.0.0.1:6198/` 改地址 / Token / 触发快登 / 导出设备种子，**改完即时重连，不用重打包**
- 连不上时日志直接给结论：`ECONNREFUSED` 是端口没开，`端口连通但握手没成` 是 Token 或路径不对

---

## 安装

1. **卸载原版 whale**（本包用 debug key 重签，签名不同装不上）。这一步会清数据，需要重新扫码一次。
2. 安装 `whale-onebot-1.2.45.bubble.apk`（到 Releases 下载）。
3. 打开 App，等容器 `运行中`，扫码或一键拉起 QQ 登录。
4. AstrBot 侧新增 `aiocqhttp` 适配器：反向 WS 主机 `127.0.0.1`、端口 `6199`、Token 留空或随意。
5. 手机浏览器打开 `http://127.0.0.1:6198/`，地址填 `ws://127.0.0.1:6199/ws`，保存并重连。

之后**覆盖安装新版本即可**，不要卸载 —— 数据（含免扫码票据、设备种子、配置）都在应用数据里。

---

## 6198 接口

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/` | 配置页（2 秒自动刷新，含状态历史） |
| GET | `/status` | 连接状态 + 最近 12 条状态变化（Token 打码） |
| POST | `/save` | 改 `url` / `token` / `enabled`，写完立即重连 |
| POST | `/quicklogin` | 用本机已存票据做一次免扫码快登 |
| GET | `/logins` | 原样 dump 内核登录列表（排查 `canQuick=false`） |
| GET / POST | `/seed` | 导出 / 恢复设备种子（重装前后用来保住设备身份） |

---

## 自己构建

需要：官方原版 APK（`whale-onebot-1.2.45.apk`）、Python 3、JDK 11+、[uber-apk-signer](https://github.com/patrickfav/uber-apk-signer)。

```bash
unzip -q whale-onebot-1.2.45.apk -d work
for p in patches/*.py; do python3 "$p" work; done
node --check work/assets/container-bot.mjs
cp whale-onebot-1.2.45.apk out.apk
(cd work && zip -q -X ../out.apk assets/container-bot.mjs assets/qq-protocol/transport/server.mjs)
java -jar uber-apk-signer.jar --apks out.apk --out .
```

产物 `out-aligned-debugSigned.apk` 即可安装（也可直接 `./build.sh 原版.apk uber-apk-signer.jar`）。补丁脚本按文件名里的 `_vN` 顺序执行，都是基于官方原文的字符串替换，可重复执行（已打过会自动跳过）。

> 由于每个补丁都基于官方 APK 里的明文 JS 做字符串替换，**打完全部补丁后的源码可由上面这条命令完整重建**，无需另外分发大文件；需要肉眼对照时直接把 `work/assets/container-bot.mjs` 拿出来看。

---

## 致谢

这个改版没有原创协议实现，全是站在别人肩上的：

- **[18477514055/whale-onebot](https://github.com/18477514055/whale-onebot)** —— 协议端、机器人核心、Android 外壳全部来自这里。没有它把 QQ 编译成 `wrapper.node` 并做 `dlsym` 级容错，这个改版连一行都写不出来。本改版基于其手机端 `1.2.45`。
- **[MuFengDR/AstrBot-Bubble-Android-App](https://github.com/MuFengDR/AstrBot-Bubble-Android-App)** —— AstrBot 打包成安卓 App 的方案，也是本次「手机内回环对接 AstrBot」这条路的出发点。
- **[AstrBotDevs/AstrBot](https://github.com/AstrBotDevs/AstrBot)** 及其依赖 `aiocqhttp` —— 反向 WebSocket 服务端的契约来源（`/ws`、`X-Client-Role`、`Bearer` 校验规则均按它的实现对齐）。

---

## 许可证

上游是 **AGPL-3.0**，本改版沿用同一协议。修改后的 JS 源码可通过 `patch` + 官方 APK 完整重建（见上）。

## 声明

- 与上述两个仓库的维护者**无关**，不是官方发行版，问题不要提到上游。
- debug 签名，仅供自用与小范围测试；**不要把机器人主号挂上来**。
- 受 QQ 版本与风控策略影响，任何时刻都可能失效，不保证长期可用。
