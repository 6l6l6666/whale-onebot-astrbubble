import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

# 卡片上「防风控：…(reason)」那段是回显 state.riskDefense.reason，把地址挂进去
sub("""  state.riskDefense = { ...riskDefenseState };""",
"""  state.riskDefense = {
    ...riskDefenseState,
    reason: riskDefenseState.reason.includes('6198')
      ? riskDefenseState.reason
      : riskDefenseState.reason + ' · 配置台 127.0.0.1:6198'
  };""", 'card risk reason hint')

f.write_text(t)
