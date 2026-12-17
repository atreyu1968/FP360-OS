#!/usr/bin/env python3
"""FP360 welcome prototype, read-only and offline."""
import json
from pathlib import Path
import subprocess
import sys
import shutil
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk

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



class Welcome(Gtk.Window):
    def __init__(self):
        super().__init__(title="Centro de Bienvenida FP360")
        self.set_default_size(700, 500)
        self.brand_loaded=load_brand()
        self.set_border_width(24)
        self.connect("destroy", self.close_window)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.add(box)
        title = Gtk.Label()
        title.set_markup("<span size='xx-large' weight='bold'>Bienvenido a FP360 OS</span>")
        title.set_xalign(0)
        title.get_style_context().add_class('fp360-header')
        box.pack_start(title, False, False, 0)
        intro = Gtk.Label(label="Tu entorno educativo, sencillo y ligero.")
        intro.set_xalign(0)
        box.pack_start(intro, False, False, 0)
        self.status = Gtk.Label(label="Pulsa Diagnosticar para conocer los recursos del equipo.")
        self.status.set_xalign(0)
        self.status.set_line_wrap(True)
        box.pack_start(self.status, False, False, 0)
        self.diagnostic = Gtk.Button(label="Diagnosticar este equipo")
        self.diagnostic.get_style_context().add_class("fp360-primary")
        self.diagnostic.connect("clicked", self.diagnose)
        box.pack_start(self.diagnostic, False, False, 0)
        self.center_button = Gtk.Button(label="Centro de administración y rendimiento")
        self.center_button.connect("clicked", self.open_center)
        self.center_button.set_sensitive(Path(__file__).with_name("system-center.py").is_file())
        box.pack_start(self.center_button, False, False, 0)
        software=Gtk.Button(label="FP360 Store · Centro de aplicaciones")
        software.set_sensitive(Path(__file__).with_name("software-center.py").is_file())
        software.connect("clicked",self.open_software)
        box.pack_start(software,False,False,0)
        for label, command in [("Explorador de archivos", "thunar"), ("Configuración del escritorio", "xfce4-settings-manager"), ("Navegador web", "firefox-esr"), ("Procesador de textos", "lowriter"), ("Hoja de cálculo", "localc")]:
            button = Gtk.Button(label=label)
            executable = shutil.which(command)
            button.set_sensitive(bool(executable))
            if executable:
                button.connect("clicked", self.launch, executable)
            else:
                button.set_tooltip_text("Aplicación no instalada")
            box.pack_start(button, False, False, 0)
        note = Gtk.Label(label="Craft y aplicaciones FP360: integración pendiente. No se modifican ajustes automáticamente.")
        note.set_line_wrap(True)
        note.set_xalign(0)
        box.pack_start(note, False, False, 0)

    def close_window(self,*args):
        process=getattr(self,"process",None)
        if process is not None and process.poll() is None:
            process.terminate()
        if Gtk.main_level():
            Gtk.main_quit()

    def open_software(self,button):
        try:
            subprocess.Popen([sys.executable,str(Path(__file__).with_name("software-center.py"))],start_new_session=True)
        except OSError as exc:
            self.status.set_text("No se pudo abrir FP360 Store: "+str(exc))

    def open_center(self,button):
        try:
            subprocess.Popen([sys.executable,str(Path(__file__).with_name("system-center.py"))],start_new_session=True)
        except OSError as exc:
            self.status.set_text("No se pudo abrir el centro de administración: "+str(exc))

    def launch(self, button, executable):
        try:
            subprocess.Popen([executable], start_new_session=True)
        except OSError as exc:
            self.status.set_text("No se pudo abrir la aplicación: " + str(exc))

    def diagnose(self, button):
        script = Path(__file__).with_name("hardware-report.py")
        try:
            self.process = subprocess.Popen([sys.executable, str(script), "--sample", "1"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        except OSError as exc:
            self.status.set_text(str(exc))
            return
        self.diagnostic.set_sensitive(False)
        self.status.set_text("Analizando recursos…")
        GLib.timeout_add(200, self.poll)

    def poll(self):
        if self.process.poll() is None:
            return True
        out, err = self.process.communicate()
        try:
            if self.process.returncode:
                raise ValueError(err.strip() or "Error de diagnóstico")
            report = json.loads(out)
            profiles = {"lite":"Lite","education":"Education","studio":"Studio","unsupported":"Arquitectura no compatible","unknown":"Sin datos suficientes","below-experimental-minimum":"Por debajo del mínimo experimental"}
            self.status.set_text("RAM: {} MiB · CPU lógicas: {} · Perfil recomendado: {}. Recomendación orientativa.".format(report["ram_total_mib"], report["logical_cpus_available"], profiles.get(report["recommended_profile"],"Desconocido")))
        except (ValueError, KeyError) as exc:
            self.status.set_text("Diagnóstico no disponible: " + str(exc))
        self.diagnostic.set_sensitive(True)
        return False

if __name__ == "__main__":
    window = Welcome()
    window.show_all()
    Gtk.main()
