#!/usr/bin/env python3
"""Standalone preview of the shared GTK3 stylesheet; no system changes."""
from pathlib import Path
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk, Gdk

def build():
    provider=Gtk.CssProvider()
    provider.load_from_path(str(Path(__file__).with_name("fp360.css")))
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    window=Gtk.Window(title="FP360 OS — Vista previa corporativa")
    window.set_default_size(620,360)
    box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
    box.set_border_width(16)
    window.add(box)
    header=Gtk.Label(label="FP360 OS · Centro de aplicaciones")
    header.get_style_context().add_class("fp360-header")
    box.pack_start(header,False,False,0)
    box.pack_start(Gtk.Label(label="Vista previa de la identidad corporativa"),False,False,0)
    entry=Gtk.SearchEntry()
    entry.set_placeholder_text("Buscar aplicaciones")
    box.pack_start(entry,False,False,0)
    button=Gtk.Button(label="Cerrar vista previa")
    button.get_style_context().add_class("fp360-primary")
    button.connect("clicked",lambda *_: window.destroy())
    box.pack_end(button,False,False,0)
    return window

if __name__=="__main__":
    w=build()
    w.connect("destroy",Gtk.main_quit)
    w.show_all()
    Gtk.main()
