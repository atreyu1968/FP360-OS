import importlib.util
import os
from pathlib import Path
from gi.repository import GLib
s=importlib.util.spec_from_file_location("center",Path(os.environ.get("FP360_SOFTWARE_SCRIPT",str(Path(__file__).resolve().parents[1]/"tools/software-center.py"))))
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
assert m.plan_args("gimp")[-2].endswith("store-install-plan.py")
assert m.plan_args("gimp")[-1]=="gimp"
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
w.tree.get_selection().select_path(0)
buf=w.output.get_buffer()
assert "Paquete: gimp" in buf.get_text(buf.get_start_iter(),buf.get_end_iter(),True)
w.search.set_text("no-such-fp360-application")
w.filtered.refilter()
assert len(w.filtered)==0
w.search.set_text("")
w.filtered.refilter()
assert len(w.filtered)==len(w.store)
assert Path(m.__file__).with_name("store-authorization.py").is_file()
w.authorization.emit("clicked")
loop=GLib.MainLoop()
GLib.timeout_add(100,poll)
GLib.timeout_add_seconds(25,lambda:(loop.quit(),False)[1])
loop.run()
assert w.proc is None
assert w.status.get_text()=="Permisos consultados. Instalación real no habilitada.",w.status.get_text()
assert "No autoriza ninguna transacción" in buf.get_text(buf.get_start_iter(),buf.get_end_iter(),True)
w.tree.get_selection().unselect_all()
w.preflight_button.emit("clicked")
assert w.status.get_text()=="Seleccione un paquete."
w.destroy()
