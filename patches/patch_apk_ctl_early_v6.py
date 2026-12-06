import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

sub("let astrbotReverseConn = null;",
    "let astrbotReverseConn = null;\nlet astrbotCtlStarted = false;", 'ctl started flag')

# 配置口：只建一次；每次调用只更新 core/selfId
sub("""function startAstrbotCtlServer(onebot, selfId) {
  astrbotCoreRef = onebot?.core || null;
  astrbotSelfId = Number(selfId) || 0;""",
"""function startAstrbotCtlServer(onebot, selfId) {
  if (onebot?.core) astrbotCoreRef = onebot.core;
  if (Number(selfId)) astrbotSelfId = Number(selfId);
  if (astrbotCtlStarted) return;""", 'ctl idempotent')

# 登录成功后挂 core 并建立反向连接
sub("""async function shutdown() {""",
"""async function attachAstrbotCore(onebotInst, selfId) {
  astrbotCoreRef = onebotInst?.core || null;
  if (Number(selfId)) astrbotSelfId = Number(selfId);
  startAstrbotCtlServer(onebotInst, Number(selfId) || 0);
  return applyAstrbotReverse();
}

async function shutdown() {""", 'attachAstrbotCore')

sub("""  startAstrbotCtlServer(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);
  await applyAstrbotReverse();""",
"""  await attachAstrbotCore(onebot, Number(state.uin) || Number(process.env.WHALE_QQ_UIN) || 0);""", 'call site -> attach')

# 进程启动即开配置口（此时还没有 QQ 会话，core 为空，仅提供 /status /logins /seed /quicklogin）
sub("startLocalControlServer();",
"""startLocalControlServer();
try { startAstrbotCtlServer(null, Number(process.env.WHALE_QQ_UIN) || 0); } catch (e) { log('ctl early start failed: ' + (e?.message || e)); }""", 'early ctl start')

f.write_text(t)
