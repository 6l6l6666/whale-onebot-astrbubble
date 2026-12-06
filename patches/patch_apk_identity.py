#!/usr/bin/env python3
"""给 whale APK 里明文 JS 打「设备名每装唯一」补丁。

问题：Android 上 os.hostname() 恒为 "localhost"，CLIENT_HOST_NAME 直接取它，
于是所有手机上报给 QQ 的 devName 都是 "localhost"（同一设备指纹）。
改法：保留环境变量优先级，其余情况用持久化的 device-seed 派生一个型号名，
首次运行随机生成，之后只读。等价于改源码里那一行。
"""
import sys
from pathlib import Path

HELPER = '''
// [astrbubble] Android 上 os.hostname() 恒为 localhost，会让所有设备的 devName 完全一样。
// 这里改成「首次运行随机生成、之后只读」的 device-seed，按装包唯一。
function ensureClientHostName() {
  let raw = '';
  try { raw = String(os.hostname() || '').trim(); } catch { raw = ''; }
  if (raw && raw !== 'localhost') return raw;
  const seedFile = path.join(DEVICE_DIR, 'device-seed');
  let seed = '';
  try { seed = fs.readFileSync(seedFile, 'utf8').trim(); } catch {}
  if (!seed) {
    seed = randomBytes(16).toString('hex');
    try {
      fs.mkdirSync(DEVICE_DIR, { recursive: true });
      fs.writeFileSync(seedFile, seed + '\\n', { mode: 0o600 });
    } catch {}
  }
  const pool = ['thinkpad-x1', 'ubuntu-workstation', 'dell-optiplex', 'debian-desktop',
    'matebook-pro', 'rog-desktop', 'hp-elitebook', 'lenovo-yoga'];
  const h = createHash('sha256').update('whale-host-v2:' + seed).digest('hex');
  return pool[parseInt(h.slice(0, 2), 16) % pool.length] + '-' + h.slice(2, 6);
}
'''

EDITS = [
    (
        "const CLIENT_HOST_NAME = (process.env.WHALE_FAKE_HOSTNAME && String(process.env.WHALE_FAKE_HOSTNAME).trim()) || os.hostname();",
        HELPER.strip() + "\n\n"
        "const CLIENT_HOST_NAME = (process.env.WHALE_FAKE_HOSTNAME && String(process.env.WHALE_FAKE_HOSTNAME).trim()) || ensureClientHostName();",
    ),
]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    target = Path(sys.argv[1]) / "assets" / "container-bot.mjs"
    text = target.read_text(encoding="utf-8")
    for old, new in EDITS:
        if "ensureClientHostName" in text:
            print("  [=] 已打过补丁")
            return 0
        if old not in text:
            print("  [skip] 目标行未找到（上游已改结构）")
            return 1
        text = text.replace(old, new, 1)
    target.write_text(text, encoding="utf-8")
    print("  [ok] container-bot.mjs: devName 改为 device-seed 派生")
    return 0


if __name__ == "__main__":
    sys.exit(main())
