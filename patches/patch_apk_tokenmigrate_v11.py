import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

# 老版本把 AstrBot 示例 token 写进了配置文件，这里静默迁移成空，免得还要手点一次
sub("""  try { return { ...base, ...JSON.parse(fs.readFileSync(file, 'utf8')) }; }""",
"""  try {
    const stored = JSON.parse(fs.readFileSync(file, 'utf8'));
    const merged = { ...base, ...stored };
    const legacy = 'kasdkfljsadhlskdjhasdlkfshdlafksjdhf';
    if (String(merged.token || '') === legacy) {
      merged.token = '';
      try { fs.writeFileSync(file, JSON.stringify(merged, null, 2) + '\\n', { mode: 0o600 }); } catch {}
      log('ASTRBOT_DIAG 旧版内置 Token 已迁移为空');
    }
    return merged;
  }""", 'legacy token migrate')

f.write_text(t)
