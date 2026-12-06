import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

# 1) 开机自动快登：一次机会，失败回落原「手动扫码」路径
sub("""  enterManualOffline({ code: 'manual_login_only', phase: 'waiting-manual-login',
    message: '登录通道已就绪，请手动选择免扫码登录或获取二维码。' });
}""",
"""  const manualOffline = () => enterManualOffline({ code: 'manual_login_only', phase: 'waiting-manual-login',
    message: '登录通道已就绪，请手动选择免扫码登录或获取二维码。' });
  if (process.env.WHALE_NO_AUTO_QUICK === '1') { manualOffline(); return; }
  // [astrbubble] 开机自动快登：只试一次，内核 login.db 里有票据就免扫码上线，没有就回落到原手动流程。
  void (async () => {
    try {
      const p = await probeQuickLoginAvailable();
      log('AUTO_QUICK probe count=' + p.count + ' hit=' + Boolean(p.hit) + ' uin=' + String(BOT_UIN || ''));
      if (finished || authenticated || initStarted || qrInFlight || quickLoginInFlight) return;
      if (!p.hit) { manualOffline(); return; }
      await submitManualQuickLogin({ id: randomUUID(), at: Date.now(), force: false });
    } catch (e) { log('AUTO_QUICK_ERR ' + (e?.message || e)); manualOffline(); }
  })();
}""", 'auto quick login on boot')

# 2) 配置口加 POST /quicklogin，手机上手动点一下免扫码
sub("""      res.writeHead(404); res.end('not found');""",
"""      if (req.method === 'POST' && urlObj.pathname === '/quicklogin') {
        try {
          const ok = await submitManualQuickLogin({ id: randomUUID(), at: Date.now(), force: false });
          res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: ok === true }));
        } catch (e) {
          res.writeHead(500, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: String(e?.message || e) }));
        }
        return;
      }
      res.writeHead(404); res.end('not found');""", 'ctl /quicklogin route')

# 3) 页面加快登按钮
sub("""<button>保存并重连</button></form>""",
"""<button>保存并重连</button></form>
<form method="post" action="/quicklogin" style="margin-top:10px"><button>免扫码快登（用本机已存票据）</button></form>""", 'page quicklogin button')

f.write_text(t)
