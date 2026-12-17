import importlib.util
import os
from pathlib import Path
from gi.repository import GLib
spec=importlib.util.spec_from_file_location("center",Path(os.environ.get("FP360_CENTER_SCRIPT", str(Path(__file__).resolve().parents[1]/"tools/system-center.py"))))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
w=m.Center()
w.show_all()
names=iter(m.TOOLS)
loop=GLib.MainLoop()
errors=[]
def next_tool():
    try: w.run_tool(next(names))
    except StopIteration:
        loop.quit()
        return False
    return True
def poll():
    if w.process is not None: return True
    if not w.status.get_text().startswith("Diagnóstico completado"):
        errors.append(w.status.get_text())
        loop.quit()
        return False
    return next_tool()
def timeout():
    errors.append("timeout")
    loop.quit()
    return False
next_tool()
GLib.timeout_add(200,poll)
GLib.timeout_add_seconds(60,timeout)
loop.run()
w.destroy()
assert not errors,errors
