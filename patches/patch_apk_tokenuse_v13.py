import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

sub("""      token: (() => {
        const t = String(cfg.token ?? '').trim();
        if (t.length >= 16) return t;
        if (t) log('ASTRBOT_DIAG Token 少于 16 字符，transport 不接受，改用占位串；若 AstrBot 侧设了 Token 会连不上');
        else log('ASTRBOT_DIAG Token 为空 → 发送占位串（AstrBot 侧 Token 也须留空，留空即不校验）');
        return 'astrbot-token-empty-placeholder';
      })(),""",
"""      token: (() => {
        const t = String(cfg.token ?? '').trim();
        if (t) return t;
        log('ASTRBOT_DIAG Token 为空 → 发送占位串（AstrBot 侧 Token 也须留空，留空即不校验）');
        return 'astrbot-token-empty-placeholder';
      })(),""", 'token used as-is')

sub("""<label>Token（与 AstrBot 该适配器里的 Token 一致；两边都留空即可不校验。留空时内部发占位串）</label>""",
"""<label>Token（与 AstrBot 该适配器里的 Token 一致，任意字符串都行；两边都留空则不校验）</label>""", 'page token note v2')

f.write_text(t)
