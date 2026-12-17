import importlib.util
import os
import tempfile
import json
from pathlib import Path
from gi.repository import GLib
spec=importlib.util.spec_from_file_location("center",Path(os.environ.get("FP360_CENTER_SCRIPT", str(Path(__file__).resolve().parents[1]/"tools/system-center.py"))))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
w=m.Center()
w.show_all()
w.profile.set_active_id('education')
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
    try:
        assert w.report['selected_profile']=='education'
        if w.tool_name in ('Escritorio','Memoria'):
            assert w.report['result']['profile']=='education'
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'report.json'
            w.save_report(path)
            assert json.loads(path.read_text())==w.report
            try:
                w.save_report(path)
            except FileExistsError:
                pass
            else:
                raise AssertionError('overwrite allowed')
    except Exception as exc:
        errors.append(repr(exc))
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
