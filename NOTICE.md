# 致谢 / Attribution

本仓库是 [whale-onebot](https://github.com/18477514055/whale-onebot) 手机端的**非官方自用改版**。

## 上游来源

| 项目 | 作用 | 许可 |
|---|---|---|
| [18477514055/whale-onebot](https://github.com/18477514055/whale-onebot) | 协议端（`qq-protocol/*.mjs`）、机器人核心、Android 外壳；本改版基底为其手机端 `1.2.45` | AGPL-3.0 |
| [MuFengDR/AstrBot-Bubble-Android-App](https://github.com/MuFengDR/AstrBot-Bubble-Android-App) | 把 AstrBot 打成安卓 App 的方案，手机内回环对接 AstrBot 这条路的起点 | 见其仓库 |
| [AstrBotDevs/AstrBot](https://github.com/AstrBotDevs/AstrBot) / `aiocqhttp` | 反向 WebSocket 服务端契约：`/ws`、`X-Client-Role`、`Bearer` 校验 | AGPL-3.0 |

## 本仓库的部分

仅以下内容是本改版新增的：

- `patches/*.py` — 对官方 `assets/container-bot.mjs` 与 `assets/qq-protocol/transport/server.mjs` 的字符串级补丁
- `docs/*` — 使用教程与排障文档
- `README.md` / `RELEASE_NOTES.md`

## 边界

- 不是官方发行版，维护者不为此负责，问题不要提到上游仓库。
- 未包含任何腾讯二进制；`wrapper.node` 仍由使用者从腾讯官方渠道获取（由官方 App 的一键下载器完成）。
- 设备名派生、反向 WS、配置台等均为在官方明文 JS 上的二次修改，不是逆向外壳。
