"""python3 check_view.py FILE.ods...: opens each file in LibreOffice (own profile, no window) and says which rows/columns stay fixed.
Exit code 1 if one does not have 1 row and 2 columns fixed (user's wish, 2026-12-16)."""
import os, subprocess, sys, tempfile, time
import uno
from com.sun.star.beans import PropertyValue
files = sys.argv[1:]
if not files or any(f.startswith('-') for f in files): sys.exit(__doc__)
prof = tempfile.TemporaryDirectory(); pipe = 'view%d' % os.getpid()
p = subprocess.Popen(['soffice', '--headless', '--norestore', '-env:UserInstallation=file://' + prof.name, '--accept=pipe,name=%s;urp;' % pipe],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
bad = 0
try:
    ctx = uno.getComponentContext(); res = ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', ctx)
    for _ in range(60):
        try: c = res.resolve('uno:pipe,name=%s;urp;StarOffice.ComponentContext' % pipe); break
        except Exception: time.sleep(0.5)
    else: sys.exit('LibreOffice did not start')
    desk = c.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', c)
    for f in files:
        d = desk.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath(f)), '_blank', 0, (PropertyValue('ReadOnly', 0, True, 0),))
        v = d.CurrentController
        ok = v.hasFrozenPanes() and (v.SplitRow, v.SplitColumn) == (1, 2); bad += not ok
        print('%-34s sheet %-10s fixed: %s, rows %d, columns %d  %s' % (os.path.basename(f), v.ActiveSheet.Name, v.hasFrozenPanes(), v.SplitRow, v.SplitColumn, 'ok' if ok else 'NOT AS WANTED'))
        d.close(True)
    try: desk.terminate()
    except Exception: pass
finally:
    try: p.wait(15)
    except subprocess.TimeoutExpired: p.terminate()
sys.exit(bool(bad))
