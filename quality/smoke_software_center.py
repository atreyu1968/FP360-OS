import importlib.util
import os
from pathlib import Path
from gi.repository import GLib
s=importlib.util.spec_from_file_location("center",Path(os.environ.get("FP360_SOFTWARE_SCRIPT",str(Path(__file__).resolve().parents[1]/"tools/software-center.py"))))
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
assert m.simulation_args("gimp")==["/usr/bin/apt-get","-s","--no-remove","install","gimp"]
try:
    m.simulation_args("--allow-unauthenticated")
except ValueError: pass
else: raise AssertionError("invalid package accepted")
w=m.Center()
w.show_all()
w.refresh()
loop=GLib.MainLoop()
def poll():
    if w.proc is None:
        loop.quit()
        return False
    return True
GLib.timeout_add(200,poll)
GLib.timeout_add_seconds(100,lambda:(loop.quit(),False)[1])
loop.run()
assert len(w.store)==len(m.catalog.CATALOG),w.status.get_text()
w.search.set_text("gimp")
w.filtered.refilter()
assert len(w.filtered)==1
assert w.filtered[0][0]=="gimp"
w.search.set_text("no-such-fp360-application")
w.filtered.refilter()
assert len(w.filtered)==0
w.search.set_text("")
w.filtered.refilter()
assert len(w.filtered)==len(w.store)
w.destroy()
