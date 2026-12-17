#!/usr/bin/env python3
"""Native GTK3 read-only system center."""
import json
from pathlib import Path
import subprocess
import sys
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk, Gio, GLib

TOOLS={
"Hardware":("hardware-report.py","--sample","1"),
"Escritorio":("optimizer.py","plan","--profile","lite"),
"Rendimiento":("performance-monitor.py","--count","5"),
"Memoria":("memory-plan.py","--profile","lite"),
"Almacenamiento":("storage-plan.py",),
"Inicio":("startup-plan.py",),
"Energía":("power-plan.py",),
}

class Center(Gtk.Window):
    def __init__(self):
        super().__init__(title="FP360 System Center")
        self.set_default_size(850,540)
        self.process=None
        self.generation=0
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
        outer.set_border_width(12)
        self.add(outer)
        outer.pack_start(Gtk.Label(label="FP360 System Center — Diagnóstico del sistema"),False,False,0)
        body=Gtk.Box(spacing=12)
        outer.pack_start(body,True,True,0)
        nav=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6)
        body.pack_start(nav,False,False,0)
        for name in TOOLS:
            button=Gtk.Button(label=name)
            button.connect("clicked",lambda b,n=name:self.run_tool(n))
            nav.pack_start(button,False,False,0)
        right=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
        body.pack_start(right,True,True,0)
        self.status=Gtk.Label(label="Seleccione una herramienta. No se modificarán ajustes.")
        self.status.set_line_wrap(True)
        right.pack_start(self.status,False,False,0)
        self.view=Gtk.TextView(editable=False,monospace=True,wrap_mode=Gtk.WrapMode.WORD_CHAR)
        scroll=Gtk.ScrolledWindow()
        scroll.add(self.view)
        right.pack_start(scroll,True,True,0)
        self.connect("destroy",self.close_center)

    def run_tool(self,name):
        if self.process is not None:
            self.process.force_exit()
        self.generation+=1
        generation=self.generation
        self.status.set_text("Analizando: "+name)
        self.view.get_buffer().set_text("")
        script,*args=TOOLS[name]
        try:
            self.process=Gio.Subprocess.new([sys.executable,str(Path(__file__).resolve().parent/script),*args],Gio.SubprocessFlags.STDOUT_PIPE|Gio.SubprocessFlags.STDERR_PIPE)
            self.process.communicate_utf8_async(None,None,self.finished,generation)
            GLib.timeout_add_seconds(30,self.timeout,generation)
        except GLib.Error as exc:
            self.process=None
            self.status.set_text(str(exc))

    def timeout(self,generation):
        if generation==self.generation and self.process is not None:
            self.process.force_exit()
        return False

    def finished(self,process,result,generation):
        if generation!=self.generation:
            return
        self.process=None
        try:
            ok,out,err=process.communicate_utf8_finish(result)
            if not ok or not process.get_successful():
                raise RuntimeError(err or "Proceso interrumpido")
            data=json.loads(out)
            self.view.get_buffer().set_text(json.dumps(data,ensure_ascii=False,indent=2))
            self.status.set_text("Diagnóstico completado. Sin cambios en el sistema.")
        except (GLib.Error,ValueError,RuntimeError) as exc:
            self.status.set_text("Error: "+str(exc))

    def close_center(self,*args):
        self.generation+=1
        if self.process is not None:
            self.process.force_exit()
            self.process=None

if __name__=="__main__":
    window=Center()
    window.connect("destroy",Gtk.main_quit)
    window.show_all()
    Gtk.main()
