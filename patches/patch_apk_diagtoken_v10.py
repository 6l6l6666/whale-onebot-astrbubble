import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

# 1) 默认 token 留空
sub("""  return { url: 'ws://127.0.0.1:6199/ws', token: 'kasdkfljsadhlskdjhasdlkfshdlafksjdhf', enabled: true };""",
"""  return { url: 'ws://127.0.0.1:6199/ws', token: '', enabled: true };""", 'default token empty')

# 2) 空 token 走占位串（transport 要求 >=16 字符），并说明
sub("""      token: String(cfg.token || onebotToken || ''),""",
"""      token: (() => {
        const t = String(cfg.token ?? '').trim();
        if (t.length >= 16) return t;
        if (t) log('ASTRBOT_DIAG Token 少于 16 字符，transport 不接受，改用占位串；若 AstrBot 侧设了 Token 会连不上');
        else log('ASTRBOT_DIAG Token 为空 → 发送占位串（AstrBot 侧 Token 也须留空，留空即不校验）');
        return 'astrbot-token-empty-placeholder';
      })(),""", 'empty token placeholder')

# 3) 反连诊断：断线时做一次 TCP 预检，给出中文原因
sub("""let astrbotCtlStarted = false;""",
"""let astrbotCtlStarted = false;
let astrbotDiagAt = 0;
async function diagnoseAstrbotReverse(cfg, stateName) {
  const now = Date.now();
  if (now - astrbotDiagAt < 15000) return;
  astrbotDiagAt = now;
  let host = '', port = 0;
  try {
    const u = new URL(cfg.url);
    host = u.hostname.replace(/^\\[|\\]$/g, '');
    port = Number(u.port || (u.protocol === 'wss:' ? 443 : 80));
    const net = await import('node:net');
    const r = await new Promise((resolve) => {
      const sock = net.connect({ host, port });
      let done = false;
      const finish = (o) => { if (done) return; done = true; try { sock.destroy(); } catch {} resolve(o); };
      sock.setTimeout(4000);
      sock.once('connect', () => finish({ ok: true }));
      sock.once('timeout', () => finish({ ok: false, code: 'ETIMEDOUT' }));
      sock.once('error', (e) => finish({ ok: false, code: String((e && e.code) || (e && e.message) || e) }));
    });
    if (r.ok) {
      log('ASTRBOT_DIAG ' + host + ':' + port + ' 端口连通，但 WebSocket 握手没成（' + stateName + '）→ 检查 Token 是否与 AstrBot 一致、路径是否为 /ws');
    } else if (r.code === 'ECONNREFUSED') {
      log('ASTRBOT_DIAG ' + host + ':' + port + ' 拒绝连接 ECONNREFUSED → AstrBot 没启动、端口写错，或不在同一设备/网络');
    } else if (r.code === 'ETIMEDOUT') {
      log('ASTRBOT_DIAG ' + host + ':' + port + ' 连接超时 → 地址不通，核对 IP 与端口');
    } else if (/ENOTFOUND|EAI_AGAIN/.test(r.code)) {
      log('ASTRBOT_DIAG 域名解析失败 ' + r.code + ' → 地址写错了');
    } else {
      log('ASTRBOT_DIAG 连接失败 ' + r.code + ' → 检查地址 ' + cfg.url);
    }
  } catch (e) { log('ASTRBOT_DIAG 自检异常 ' + (e && e.message ? e.message : e)); }
}""", 'diagnose helper')

sub("""        log('astrbot reverse state=' + s.state + ' attempts=' + s.attempts);""",
"""        log('astrbot reverse state=' + s.state + ' attempts=' + s.attempts);
        if (s.state === 'disconnected' || s.state === 'exhausted') void diagnoseAstrbotReverse(cfg, s.state);""", 'diagnose hook')

# 4) 页面提示 token 可留空
sub("""<label>Token（与 AstrBot 该适配器里的 Token 一致；AstrBot 留空则不校验）</label>""",
"""<label>Token（与 AstrBot 该适配器里的 Token 一致；两边都留空即可不校验。留空时内部发占位串）</label>""", 'page token note')

f.write_text(t)
