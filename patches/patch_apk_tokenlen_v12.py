import sys, pathlib
root = pathlib.Path(sys.argv[1])
f = root/'assets'/'qq-protocol'/'transport'/'server.mjs'
if not f.exists():
    print('  [MISS] qq-protocol/transport/server.mjs'); sys.exit(1)
t = f.read_text()
old = "if (typeof token !== 'string' || token.length < 16 || /[\\r\\n]/.test(token)) throw new Error('A token of at least 16 characters is required');"
new = "if (typeof token !== 'string' || token.length < 1 || /[\\r\\n]/.test(token)) throw new Error('A token of at least 1 character is required');"
if new in t:
    print('  [skip] already token len relaxed')
elif old in t:
    f.write_text(t.replace(old, new, 1))
    print('  [ok] token len 16 -> 1 (与 AstrBot 对齐)')
else:
    print('  [MISS] token len check')
