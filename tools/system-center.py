#!/usr/bin/env python3
"""Native GTK3 read-only system center."""
import json
from pathlib import Path
import subprocess
import sys
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk, Gio, GLib, Gdk

def load_brand():
    for path in (Path(__file__).resolve().parents[1]/'branding/fp360.css',Path('/usr/share/fp360/branding/fp360.css')):
        if path.is_file():
            try:
                provider=Gtk.CssProvider()
                provider.load_from_path(str(path))
                Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
                return True
            except GLib.Error:
                return False
    return False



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
        self.brand_loaded=load_brand()
        self.process=None
        self.generation=0
        self.report=None
        self.tool_name=None
        self.report_profile=None
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
        outer.set_border_width(12)
        self.add(outer)
        header=Gtk.Label(label="FP360 System Center — Diagnóstico del sistema")
        header.get_style_context().add_class("fp360-header")
        outer.pack_start(header,False,False,0)
        body=Gtk.Box(spacing=12)
        outer.pack_start(body,True,True,0)
        nav=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6)
        body.pack_start(nav,False,False,0)
        self.profile=Gtk.ComboBoxText()
        for profile in ('lite','education','studio'):
            self.profile.append(profile,profile.capitalize())
        self.profile.set_active_id('lite')
        nav.pack_start(Gtk.Label(label='Perfil de diagnóstico'),False,False,0)
        nav.pack_start(self.profile,False,False,0)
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
        self.export=Gtk.Button(label='Exportar diagnóstico JSON')
        self.export.get_style_context().add_class('fp360-primary')
        self.export.set_sensitive(False)
        self.export.connect('clicked',self.export_report)
        right.pack_start(self.export,False,False,0)
        self.connect("destroy",self.close_center)

    def run_tool(self,name):
        if self.process is not None:
            self.process.force_exit()
        self.generation+=1
        generation=self.generation
        self.report=None
        self.export.set_sensitive(False)
        self.tool_name=name
        self.report_profile=self.profile.get_active_id()
        self.status.set_text("Analizando: "+name)
        self.view.get_buffer().set_text("")
        script,*args=TOOLS[name]
        if '--profile' in args:
            args[args.index('--profile')+1]=self.report_profile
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
            self.report={'schema':'fp360.center-report.v1','tool':self.tool_name,'selected_profile':self.report_profile,'result':data}
            self.export.set_sensitive(True)
            self.view.get_buffer().set_text(json.dumps(data,ensure_ascii=False,indent=2))
            self.status.set_text("Diagnóstico completado. Sin cambios en el sistema.")
        except (GLib.Error,ValueError,RuntimeError) as exc:
            self.status.set_text("Error: "+str(exc))

    def save_report(self,path):
        if self.report is None:
            raise ValueError("No hay diagnóstico disponible")
        with Path(path).open("x",encoding="utf-8") as f:
            json.dump(self.report,f,ensure_ascii=False,indent=2)
            f.write("\n")

    def export_report(self,*args):
        dialog=Gtk.FileChooserDialog(title="Exportar diagnóstico (revise los datos antes de compartir)",parent=self,action=Gtk.FileChooserAction.SAVE)
        dialog.add_buttons("Cancelar",Gtk.ResponseType.CANCEL,"Guardar",Gtk.ResponseType.OK)
        dialog.set_current_name("fp360-diagnostico.json")
        try:
            if dialog.run()==Gtk.ResponseType.OK:
                self.save_report(dialog.get_filename())
                self.status.set_text("Diagnóstico exportado.")
        except (OSError,ValueError) as exc:
            self.status.set_text("No se pudo exportar: "+str(exc))
        finally:
            dialog.destroy()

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
