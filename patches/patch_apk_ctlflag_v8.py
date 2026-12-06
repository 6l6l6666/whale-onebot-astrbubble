import sys, pathlib
root = pathlib.Path(sys.argv[1]); f = root/'assets'/'container-bot.mjs'; t = f.read_text()
def sub(old,new,tag):
    global t
    if new in t: print('  [skip] already', tag); return
    if old not in t: print('  [MISS]', tag); return
    t = t.replace(old,new,1); print('  [ok]',tag)

sub("""  server.on('error', (e) => log('astrbot ctl server error: ' + (e?.message || e)));
  server.listen(port, '127.0.0.1', () => log('ASTRBOT_CTL_READY http://127.0.0.1:' + port + '/'));""",
"""  astrbotCtlStarted = true;
  server.on('error', (e) => {
    if (e && e.code === 'EADDRINUSE') {
      astrbotCtlStarted = true;
      log('astrbot ctl port ' + port + ' already bound by this process, reuse');
      return;
    }
    astrbotCtlStarted = false;
    log('astrbot ctl server error: ' + (e?.message || e));
  });
  server.listen(port, '127.0.0.1', () => log('ASTRBOT_CTL_READY http://127.0.0.1:' + port + '/'));""", 'ctl flag set on listen')

f.write_text(t)
