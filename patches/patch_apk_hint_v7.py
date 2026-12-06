import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

# 1) 离线/待登录文案带上配置台地址（App 状态区会显示这段文字）
sub("""  const reasonMsg = String(classified?.message || 'QQ 当前未在线，请选择上线方式重新登录');""",
"""  const reasonMsg = (() => {
    const base = String(classified?.message || 'QQ 当前未在线，请选择上线方式重新登录');
    return base.includes('6198') ? base : base + '　｜　配置台 http://127.0.0.1:6198';
  })();""", 'offline message hint')

# 2) 启动日志里写死地址（App 日志页可见）
sub("""try { startAstrbotCtlServer(null, Number(process.env.WHALE_QQ_UIN) || 0); } catch (e) { log('ctl early start failed: ' + (e?.message || e)); }""",
"""try {
  startAstrbotCtlServer(null, Number(process.env.WHALE_QQ_UIN) || 0);
  log('ASTRBOT 配置台 http://127.0.0.1:6198/ —— 改 AstrBot 地址/Token、免扫码快登、导出设备种子');
} catch (e) { log('ctl early start failed: ' + (e?.message || e)); }""", 'startup log hint')

# 3) 配置台页面加使用说明，方便直接抄给群友
sub("""<form method="post" action="/quicklogin" style="margin-top:10px"><button>免扫码快登（用本机已存票据）</button></form>""",
"""<form method="post" action="/quicklogin" style="margin-top:10px"><button>免扫码快登（用本机已存票据）</button></form>
<label>怎么用（手机浏览器，本机回环地址）</label>
<pre>1. AstrBot 侧：新增 aiocqhttp 适配器 → 反向 Websocket 主机 127.0.0.1，端口 6199，Token 随意（本页填一致即可）
2. 本页「地址」填 ws://127.0.0.1:6199/ws，「Token」填 AstrBot 里那串 → 保存并重连
3. 登录态丢失时：点「免扫码快登」；仍不行就回 App 扫码
4. 换新版前先 GET /seed 存下种子，装完 POST /seed 贴回，设备身份不丢
接口：GET /status、GET /logins、GET /seed、POST /seed、POST /quicklogin、POST /save</pre>""", 'page usage block')

# 4) 页面标题更明确
sub("<title>AstrBot 反向 WS 配置</title>", "<title>Whale 配置台 · AstrBot 反向 WS / 快登 / 设备身份</title>", 'page title')

f.write_text(t)
