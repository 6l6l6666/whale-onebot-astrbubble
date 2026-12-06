import sys, pathlib, re
root = pathlib.Path(sys.argv[1])
f = root / 'assets' / 'container-bot.mjs'
t = f.read_text()

def sub(old, new, tag):
    global t
    if new in t:
        print('  [skip] already', tag); return
    if old not in t:
        print('  [MISS]', tag); return
    t = t.replace(old, new, 1)
    print('  [ok]', tag)

# 1) 状态对象加 history
sub("const ASTRBOT_REVERSE_STATE = { url: '', connected: false, state: 'idle', attempts: 0, updatedAt: 0 };",
    "const ASTRBOT_REVERSE_STATE = { url: '', connected: false, state: 'idle', attempts: 0, updatedAt: 0, history: [] };",
    'state.history')

# 2) onState 记录历史
sub("""      onState: (s) => {
        ASTRBOT_REVERSE_STATE.state = s.state;
        ASTRBOT_REVERSE_STATE.connected = s.state === 'connected';
        ASTRBOT_REVERSE_STATE.attempts = s.attempts;
        log('astrbot reverse state=' + s.state + ' attempts=' + s.attempts);
      }""",
"""      onState: (s) => {
        ASTRBOT_REVERSE_STATE.state = s.state;
        ASTRBOT_REVERSE_STATE.connected = s.state === 'connected';
        ASTRBOT_REVERSE_STATE.attempts = s.attempts;
        ASTRBOT_REVERSE_STATE.updatedAt = Date.now();
        try {
          ASTRBOT_REVERSE_STATE.history.unshift({ t: new Date().toISOString().slice(11, 19), state: s.state, attempts: s.attempts });
          if (ASTRBOT_REVERSE_STATE.history.length > 12) ASTRBOT_REVERSE_STATE.history.length = 12;
        } catch {}
        log('astrbot reverse state=' + s.state + ' attempts=' + s.attempts);
      }""",
    'onState history')

# 3) 表单页改成自刷新
sub("""<label>当前状态</label><pre>${JSON.stringify(ASTRBOT_REVERSE_STATE, null, 2)}</pre>
<p class="${ASTRBOT_REVERSE_STATE.connected ? 'ok' : 'bad'}">${ASTRBOT_REVERSE_STATE.connected ? '已连上 AstrBot' : '未连接：' + ASTRBOT_REVERSE_STATE.state}</p>
</html>`;""",
"""<label>当前状态</label>
<p id="st" class="${ASTRBOT_REVERSE_STATE.connected ? 'ok' : 'bad'}">${ASTRBOT_REVERSE_STATE.connected ? '已连上 AstrBot' : '未连接：' + ASTRBOT_REVERSE_STATE.state}</p>
<pre id="raw">${JSON.stringify(ASTRBOT_REVERSE_STATE, null, 2)}</pre>
<label>状态记录（最近 12 条）</label>
<pre id="his">加载中…</pre>
<script>
async function refresh(){
  try{
    const r = await fetch('/status', {cache:'no-store'});
    const d = await r.json();
    const s = d.state || {};
    const el = document.getElementById('st');
    el.className = s.connected ? 'ok' : 'bad';
    el.textContent = s.connected
      ? '已连上 AstrBot（尝试 ' + s.attempts + ' 次，更新于 ' + new Date(s.updatedAt||Date.now()).toLocaleTimeString() + '）'
      : '未连接：' + (s.state||'unknown') + '（尝试 ' + (s.attempts||0) + ' 次，更新于 ' + new Date(s.updatedAt||Date.now()).toLocaleTimeString() + '）';
    document.getElementById('raw').textContent = JSON.stringify(s, null, 2);
    document.getElementById('his').textContent = (s.history||[]).map(h => h.t + '  ' + h.state + (h.attempts ? '  #' + h.attempts : '')).join('\\n') || '（暂无）';
  }catch(e){ document.getElementById('st').textContent = '读取状态失败: ' + e.message; document.getElementById('st').className='bad'; }
}
refresh(); setInterval(refresh, 2000);
</script>
</html>`;""",
    'page auto refresh')

# 4) 启动顺序：先建配置口（拿到 core），再发起反向连接
old_call = """  await applyAstrbotReverse();
  startAstrbotCtlServer(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);"""
new_call = """  startAstrbotCtlServer(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);
  await applyAstrbotReverse();"""
if old_call in t:
    t = t.replace(old_call, new_call, 1); print('  [ok] boot order: ctl server before reverse connect')
else:
    print('  [MISS] boot order')

# 5) 自愈：连接成功后若发现 core 为空不再误报，统一由 apply 兜底
sub("""  const core = astrbotCoreRef;
  if (!core || typeof core.dispatch !== 'function') { ASTRBOT_REVERSE_STATE.state = 'no-core'; return false; }""",
"""  const core = astrbotCoreRef || onebot?.core || null;
  if (!core || typeof core.dispatch !== 'function') {
    ASTRBOT_REVERSE_STATE.state = 'no-core'; ASTRBOT_REVERSE_STATE.connected = false; ASTRBOT_REVERSE_STATE.updatedAt = Date.now();
    log('astrbot reverse: core not ready');
    return false;
  }""",
    'core fallback')

f.write_text(t)
