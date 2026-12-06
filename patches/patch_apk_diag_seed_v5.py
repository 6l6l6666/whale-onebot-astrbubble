import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

# 1) 页面顶部显示设备身份，便于跨重装比对
sub("""<h2>AstrBot 反向 WS</h2>""",
"""<h2>AstrBot 反向 WS</h2>
<label>设备身份（devName / machineId / seed）</label>
<pre id="id">${CLIENT_HOST_NAME} / ${MACHINE_ID} / ${(() => { try { return fs.readFileSync(path.join(DEVICE_DIR, 'device-seed'), 'utf8').trim(); } catch { return '(none)'; } })()}</pre>
<form method="post" action="/seed"><label>恢复设备种子（留空=不改；改后重启 whale 生效）</label><input name="seed" value=""></form>""", 'page identity')

# 2) GET /logins 原样 dump 快登探测（看清 isQuickLogin 到底是什么）
sub("""      if (req.method === 'POST' && urlObj.pathname === '/quicklogin') {""",
"""      if (req.method === 'GET' && urlObj.pathname === '/logins') {
        try {
          const raw = typeof login?.getLoginList === 'function' ? await login.getLoginList() : null;
          const probe = await probeQuickLoginAvailable();
          res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: true, expectedUin: String(BOT_UIN || state.uin || ''), probe, raw }, null, 2));
        } catch (e) {
          res.writeHead(500, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: String(e?.message || e) }));
        }
        return;
      }
      if (req.method === 'GET' && urlObj.pathname === '/seed') {
        let seed = '';
        try { seed = fs.readFileSync(path.join(DEVICE_DIR, 'device-seed'), 'utf8').trim(); } catch {}
        res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, host: CLIENT_HOST_NAME, machineId: MACHINE_ID, seed }));
        return;
      }
      if (req.method === 'POST' && urlObj.pathname === '/seed') {
        let raw = '';
        for await (const chunk of req) { raw += chunk; if (raw.length > 4096) break; }
        let seed = '';
        if ((req.headers['content-type'] || '').includes('json')) { try { seed = String(JSON.parse(raw || '{}').seed || ''); } catch {} }
        else { const sp = new URLSearchParams(raw); seed = String(sp.get('seed') || ''); }
        seed = seed.trim();
        if (!/^[0-9a-f]{16,128}$/i.test(seed)) {
          res.writeHead(400, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'seed 必须是 16~128 位十六进制' }));
          return;
        }
        try {
          fs.mkdirSync(DEVICE_DIR, { recursive: true });
          fs.writeFileSync(path.join(DEVICE_DIR, 'device-seed'), seed + '\\n', { mode: 0o600 });
          res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: true, saved: true, note: '重启 whale 后生效' }));
        } catch (e) {
          res.writeHead(500, { 'content-type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: String(e?.message || e) }));
        }
        return;
      }
      if (req.method === 'POST' && urlObj.pathname === '/quicklogin') {""", 'ctl /logins + /seed')

f.write_text(t)
