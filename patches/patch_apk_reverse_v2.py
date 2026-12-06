#!/usr/bin/env python3
"""给 whale APK 的 container-bot 补「AstrBot 反向 WS + 可改 token 的配置端口」。

v2 在 v1 基础上加：
- 一个只监听 127.0.0.1 的小配置页（默认 6198），改 url/token 后立刻重连，不用重打包；
- 反连改成可重启：配置变更先关旧连接再起新的；
- maxAttempts 放宽到 200 次/30s 退避，AstrBot 后启动也能连上。
配置持久化在 WHALE_HOME/onebot-reverse.json。
"""
import sys
from pathlib import Path

HELPER = '''
// [astrbubble] AstrBot 反向 WebSocket：AstrBot 只做服务端，必须由本进程主动连过去。
// 配置口只监听回环 127.0.0.1，可以在手机浏览器里改 url/token，改完即时重连，不必重打包。
const ASTRBOT_REVERSE_STATE = { url: '', connected: false, state: 'idle', attempts: 0, updatedAt: 0 };
let astrbotReverseConn = null;
let astrbotCoreRef = null;
let astrbotSelfId = 0;

function astrbotReverseConfigPath() {
  return path.join(WHALE_HOME || '/opt/whale', 'onebot-reverse.json');
}

function astrbotReverseDefaults() {
  return { url: 'ws://127.0.0.1:6199/ws', token: 'kasdkfljsadhlskdjhasdlkfshdlafksjdhf', enabled: true };
}

function readAstrbotReverseConfig() {
  const file = astrbotReverseConfigPath();
  const base = astrbotReverseDefaults();
  try { return { ...base, ...JSON.parse(fs.readFileSync(file, 'utf8')) }; }
  catch {
    try { fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, JSON.stringify(base, null, 2) + '\\n', { mode: 0o600 }); } catch {}
    return base;
  }
}

function writeAstrbotReverseConfig(cfg) {
  const file = astrbotReverseConfigPath();
  try {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, JSON.stringify(cfg, null, 2) + '\\n', { mode: 0o600 });
    return true;
  } catch (e) { log('astrbot reverse cfg write failed: ' + (e?.message || e)); return false; }
}

async function applyAstrbotReverse(cfgOverride) {
  const cfg = cfgOverride ? { ...readAstrbotReverseConfig(), ...cfgOverride } : readAstrbotReverseConfig();
  ASTRBOT_REVERSE_STATE.url = cfg.url || '';
  ASTRBOT_REVERSE_STATE.updatedAt = Date.now();
  try { if (astrbotReverseConn) { const old = astrbotReverseConn; astrbotReverseConn = null; await old.close(); } } catch {}
  if (!cfg.enabled || !cfg.url) { ASTRBOT_REVERSE_STATE.state = 'disabled'; ASTRBOT_REVERSE_STATE.connected = false; return false; }
  const core = astrbotCoreRef;
  if (!core || typeof core.dispatch !== 'function') { ASTRBOT_REVERSE_STATE.state = 'no-core'; return false; }
  try {
    const { prepareReverseWebSocket } = await import(pathToFileURL(path.join(PROJECT, 'src/transport/outbound.mjs')).href);
    astrbotReverseConn = prepareReverseWebSocket({
      url: cfg.url,
      token: String(cfg.token || onebotToken || ''),
      role: 'Universal',
      dispatch: core.dispatch,
      events: core,
      status: () => { try { return typeof core.status === 'function' ? core.status() : { online: false, good: false }; } catch { return { online: false, good: false }; } },
      selfId: Number(astrbotSelfId) || 0,
      closeWsOnUnknownOutcome: true,
      maxAttempts: 200,
      maxDelayMs: 30000,
      onState: (s) => {
        ASTRBOT_REVERSE_STATE.state = s.state;
        ASTRBOT_REVERSE_STATE.connected = s.state === 'connected';
        ASTRBOT_REVERSE_STATE.attempts = s.attempts;
        log('astrbot reverse state=' + s.state + ' attempts=' + s.attempts);
      }
    })();
    log('ASTROBOT_REVERSE_WS start ' + cfg.url);
    return true;
  } catch (e) {
    ASTRBOT_REVERSE_STATE.state = 'error';
    log('astrbot reverse ws failed: ' + (e?.stack || e?.message || e));
    return false;
  }
}

function startAstrbotCtlServer(onebot, selfId) {
  astrbotCoreRef = onebot?.core || null;
  astrbotSelfId = Number(selfId) || 0;
  const port = Number(process.env.WHALE_ASTRBOT_CTL_PORT || 6198);
  const page = (cfg) => `<!doctype html><html lang="zh-CN"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AstrBot 反向 WS 配置</title>
<style>body{font:15px/1.7 -apple-system,system-ui,sans-serif;background:#0f1720;color:#e6f1f4;padding:18px}
input{width:100%;padding:10px;border-radius:10px;border:1px solid #2c3e4a;background:#0b1116;color:#e6f1f4;font:14px ui-monospace,monospace}
label{display:block;margin:14px 0 6px;color:#9fb6be;font-size:13px}
button{margin-top:16px;width:100%;padding:12px;border-radius:12px;border:0;background:linear-gradient(135deg,#1e9e8f,#2f7fd6);color:#fff;font-weight:600}
pre{background:#0b1116;border:1px solid #22323c;border-radius:10px;padding:10px;font-size:12px;white-space:pre-wrap;word-break:break-all}
.ok{color:#4ade80}.bad{color:#f87171}</style>
<h2>AstrBot 反向 WS</h2>
<form method="post" action="/save">
<label>地址</label><input name="url" value="${cfg.url || ''}">
<label>Token（与 AstrBot 该适配器里的 Token 一致；AstrBot 留空则不校验）</label><input name="token" value="${cfg.token || ''}">
<label>启用</label><input name="enabled" value="${cfg.enabled ? '1' : '0'}">
<button>保存并重连</button></form>
<label>当前状态</label><pre>${JSON.stringify(ASTRBOT_REVERSE_STATE, null, 2)}</pre>
<p class="${ASTRBOT_REVERSE_STATE.connected ? 'ok' : 'bad'}">${ASTRBOT_REVERSE_STATE.connected ? '已连上 AstrBot' : '未连接：' + ASTRBOT_REVERSE_STATE.state}</p>
</html>`;

  const server = http.createServer(async (req, res) => {
    const urlObj = new URL(req.url, 'http://127.0.0.1');
    try {
      if (req.method === 'GET' && (urlObj.pathname === '/' || urlObj.pathname === '/index.html')) {
        res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
        res.end(page(readAstrbotReverseConfig()));
        return;
      }
      if (req.method === 'GET' && urlObj.pathname === '/status') {
        res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, state: ASTRBOT_REVERSE_STATE, config: { ...readAstrbotReverseConfig(), token: readAstrbotReverseConfig().token ? '***' : '' } }));
        return;
      }
      if (req.method === 'POST' && urlObj.pathname === '/save') {
        let raw = '';
        for await (const chunk of req) { raw += chunk; if (raw.length > 4096) break; }
        let body = {};
        if ((req.headers['content-type'] || '').includes('json')) body = JSON.parse(raw || '{}');
        else { const sp = new URLSearchParams(raw); body = { url: sp.get('url'), token: sp.get('token'), enabled: sp.get('enabled') }; }
        const cfg = readAstrbotReverseConfig();
        if (typeof body.url === 'string' && body.url.trim()) cfg.url = body.url.trim();
        if (typeof body.token === 'string') cfg.token = body.token.trim();
        if (body.enabled !== undefined && body.enabled !== null) cfg.enabled = !['0', 'false', 'off', ''].includes(String(body.enabled).toLowerCase());
        const saved = writeAstrbotReverseConfig(cfg);
        await applyAstrbotReverse(cfg);
        res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: saved, url: cfg.url, state: ASTRBOT_REVERSE_STATE }));
        return;
      }
      res.writeHead(404); res.end('not found');
    } catch (e) {
      res.writeHead(500, { 'content-type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ ok: false, error: String(e?.message || e) }));
    }
  });
  server.on('error', (e) => log('astrbot ctl server error: ' + (e?.message || e)));
  server.listen(port, '127.0.0.1', () => log('ASTRBOT_CTL_READY http://127.0.0.1:' + port + '/'));
}
'''

EDITS = [
    (
        "  log('ONEBOT_READY http=' + child.port + ' ws=' + child.wsPort);",
        "  log('ONEBOT_READY http=' + child.port + ' ws=' + child.wsPort);\n"
        "  await startAstrbotReverseWs(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);\n"
        "  startAstrbotCtlServer(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);",
    ),
]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    target = Path(sys.argv[1]) / "assets" / "container-bot.mjs"
    text = target.read_text(encoding="utf-8")
    if "startAstrbotCtlServer" in text:
        print("  [=] 配置口补丁已存在")
        return 0
    anchor = "let originalChat, onebot, onebotToken, agentProc, ctlServer;"
    if anchor not in text:
        print("  [skip] 未找到插入锚点")
        return 1

    # v1 的 startAstrbotReverseWs 若已存在，先整段替换成 v2 版本
    if "async function startAstrbotReverseWs" in text:
        start = text.index("// [astrbubble] 主动连 AstrBot")
        end = text.index("\n}\n", text.index("async function startAstrbotReverseWs")) + 3
        text = text[:start] + HELPER.strip() + "\n" + text[end:]
        text = text.replace(
            "  await startAstrbotReverseWs(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);",
            "  await applyAstrbotReverse();\n"
            "  startAstrbotCtlServer(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);", 1)
    else:
        text = text.replace(anchor, anchor + "\n" + HELPER.strip() + "\n", 1)
        text = text.replace(
            "  log('ONEBOT_READY http=' + child.port + ' ws=' + child.wsPort);",
            "  log('ONEBOT_READY http=' + child.port + ' ws=' + child.wsPort);\n"
            "  await applyAstrbotReverse();\n"
            "  startAstrbotCtlServer(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);", 1)

    target.write_text(text, encoding="utf-8")
    print("  [ok] container-bot.mjs: 反连 AstrBot + 6198 配置口")
    return 0


if __name__ == "__main__":
    sys.exit(main())
