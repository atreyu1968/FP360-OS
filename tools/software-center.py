#!/usr/bin/env python3
"""GTK catalog and non-privileged APT simulation."""
import importlib.util
import json
from pathlib import Path
import sys
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk,Gio,GLib,Gdk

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

spec=importlib.util.spec_from_file_location("catalog",Path(__file__).with_name("software-catalog.py"))
catalog=importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

def simulation_args(package):
    if package not in {p for p,_,_ in catalog.CATALOG}:
        raise ValueError("Paquete fuera del catálogo")
    return ["/usr/bin/apt-get","-s","--no-remove","install",package]

def plan_args(package):
    simulation_args(package)
    return [sys.executable,str(Path(__file__).with_name("store-install-plan.py")),package]

class Center(Gtk.Window):
    def __init__(self):
        super().__init__(title="FP360 Store")
        self.set_default_size(850,600)
        self.brand_loaded=load_brand()
        self.proc=None
        self.entries={}
        self.generation=0
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8)
        box.set_border_width(12)
        self.add(box)
        header=Gtk.Label(label='FP360 Store · Centro de aplicaciones')
        header.get_style_context().add_class('fp360-header')
        box.pack_start(header,False,False,0)
        self.status=Gtk.Label(label="Catálogo local. No instala ni elimina paquetes.")
        box.pack_start(self.status,False,False,0)
        self.store=Gtk.ListStore(str,str,str,str,str)
        filters=Gtk.Box(spacing=8)
        box.pack_start(filters,False,False,0)
        self.search=Gtk.SearchEntry()
        self.search.set_placeholder_text("Buscar aplicaciones o paquetes")
        filters.pack_start(self.search,True,True,0)
        self.category=Gtk.ComboBoxText()
        for value in ["Todas"]+sorted({c for _,_,c in catalog.CATALOG}):
            self.category.append_text(value)
        self.category.set_active(0)
        filters.pack_start(self.category,False,False,0)
        self.availability=Gtk.ComboBoxText()
        for value in ["Todas","Instaladas","Disponibles","Sin candidato"]:
            self.availability.append_text(value)
        self.availability.set_active(0)
        filters.pack_start(self.availability,False,False,0)
        self.filtered=self.store.filter_new()
        self.filtered.set_visible_func(self.visible)
        for widget,signal in [(self.search,"search-changed"),(self.category,"changed"),(self.availability,"changed")]:
            widget.connect(signal,lambda *_:self.filtered.refilter())
        self.tree=Gtk.TreeView(model=self.filtered)
        for i,label in enumerate(("Paquete","Aplicación","Categoría","Instalada","Candidata")):
            self.tree.append_column(Gtk.TreeViewColumn(label,Gtk.CellRendererText(),text=i))
        scroll=Gtk.ScrolledWindow()
        scroll.add(self.tree)
        self.tree.get_selection().connect("changed",self.show_details)
        box.pack_start(scroll,True,True,0)
        buttons=Gtk.Box(spacing=8)
        box.pack_start(buttons,False,False,0)
        refresh=Gtk.Button(label="Consultar catálogo")
        refresh.get_style_context().add_class("fp360-primary")
        refresh.connect("clicked",lambda *_:self.refresh())
        buttons.pack_start(refresh,False,False,0)
        simulate=Gtk.Button(label="Simular instalación")
        simulate.connect("clicked",self.simulate)
        buttons.pack_start(simulate,False,False,0)
        self.preview_button=Gtk.Button(label="Revisar instalación")
        self.preview_button.connect("clicked",self.preview)
        buttons.pack_start(self.preview_button,False,False,0)
        self.authorization=Gtk.Button(label="Consultar permisos")
        self.authorization.connect("clicked",lambda *_:self.start([sys.executable,str(Path(__file__).with_name("store-authorization.py"))],"authorization"))
        buttons.pack_start(self.authorization,False,False,0)
        self.preflight_button=Gtk.Button(label="Comprobación integral")
        self.preflight_button.connect("clicked",self.preflight)
        box.pack_start(self.preflight_button,False,False,0)
        self.output=Gtk.TextView(editable=False,monospace=True,wrap_mode=Gtk.WrapMode.WORD_CHAR)
        scroll2=Gtk.ScrolledWindow()
        scroll2.set_min_content_height(150)
        scroll2.add(self.output)
        box.pack_start(scroll2,True,True,0)
        self.connect("destroy",self.close_center)
    def show_details(self,selection):
        model,it=selection.get_selected()
        if it is None: return
        entry=self.entries.get(model[it][0],{})
        fields=entry.get("details",{}).get("metadata",{})
        lines=[entry.get("name",model[it][0]),"Paquete: "+model[it][0],"Instalada: "+model[it][3],"Candidata: "+model[it][4]]
        for key,label in [("Description","Descripción"),("Description-en","Descripción (inglés)"),("Architecture","Arquitectura"),("Installed-Size","Tamaño instalado (KiB, sin dependencias)"),("Size","Descarga (bytes, sin dependencias)"),("Homepage","Web declarada"),("Section","Sección")]:
            if key in fields: lines.append(label+": "+fields[key])
        lines.extend(["Fuente: índice APT local; origen de confianza no verificado aquí.","Licencia y requisitos de hardware: pendientes de verificación."])
        if model[it][0]=="google-chrome-stable":
            lines.extend(["Navegador preferente. Software propietario.","Requiere repositorio oficial verificado y autorización administrativa.","La tienda todavía no instala ni configura el repositorio."])
        self.output.get_buffer().set_text("\n".join(lines))
    def visible(self,model,it,*args):
        p,n,c,installed,candidate=model[it]
        term=self.search.get_text().strip().casefold()
        category=self.category.get_active_text()
        availability=self.availability.get_active_text()
        return (not term or term in (p+" "+n+" "+c).casefold()) and (category=="Todas" or category==c) and (availability=="Todas" or availability=="Instaladas" and installed!="—" or availability=="Disponibles" and candidate!="—" and installed=="—" or availability=="Sin candidato" and candidate=="—" and installed=="—")
    def refresh(self):
        self.start([sys.executable,str(Path(__file__).with_name("software-catalog.py"))],"catalog")
    def simulate(self,*args):
        model,it=self.tree.get_selection().get_selected()
        if it is None:
            self.status.set_text("Seleccione un paquete.")
            return
        self.start(plan_args(model[it][0]),"plan")
    def preview(self,*args):
        model,it=self.tree.get_selection().get_selected()
        if it is None:
            self.status.set_text("Seleccione un paquete.")
            return
        package=model[it][0]
        simulation_args(package)
        self.start([sys.executable,str(Path(__file__).with_name("store-transaction-preview.py")),package],"preview")
    def preflight(self,*args):
        model,it=self.tree.get_selection().get_selected()
        if it is None:
            self.status.set_text("Seleccione un paquete.")
            return
        policy=Path("/etc/fp360/store-policy.json")
        script=Path(__file__).with_name("store-preflight.py")
        if not policy.is_file() or not script.is_file():
            self.status.set_text("Comprobación no disponible: falta política administrativa o componente.")
            return
        package=model[it][0]
        simulation_args(package)
        self.start([sys.executable,str(script),package],"preflight")
    def start(self,args,kind):
        self.generation+=1
        g=self.generation
        if self.proc is not None:
            self.proc.force_exit()
        self.status.set_text("Consultando…")
        try:
            self.proc=Gio.Subprocess.new(args,Gio.SubprocessFlags.STDOUT_PIPE|Gio.SubprocessFlags.STDERR_PIPE)
            self.proc.communicate_utf8_async(None,None,self.finished,(g,kind))
            GLib.timeout_add_seconds(90,self.timeout,g)
        except GLib.Error as exc:
            self.proc=None
            self.status.set_text(str(exc))
    def timeout(self,g):
        if g==self.generation and self.proc is not None:
            self.proc.force_exit()
        return False
    def finished(self,proc,result,context):
        g,kind=context
        if g!=self.generation:return
        self.proc=None
        try:
            ok,out,err=proc.communicate_utf8_finish(result)
            if kind=="catalog" and ok and proc.get_successful():
                data=json.loads(out)
                self.entries={e["package"]:e for e in data["entries"]}
                self.store.clear()
                for e in data["entries"]:
                    self.store.append([e["package"],e["name"],e["category"],e["installed_version"] or "—",e["candidate_version"] or "—"])
                self.status.set_text("Catálogo local consultado.")
            elif kind=="preflight":
                data=json.loads(out)
                if data.get("schema")!="fp360.preflight.v1" or data.get("applied") is not False or data.get("installation_enabled") is not False:
                    raise ValueError("Informe integral inválido")
                passed=proc.get_successful() and data.get("preflight_passed") is True
                self.output.get_buffer().set_text(json.dumps(data,ensure_ascii=False,indent=2))
                self.status.set_text(("Revisión favorable" if passed else "Revisión rechazada")+". Instalación real no habilitada.")
            elif kind=="preview":
                data=json.loads(out)
                if data.get("schema")!="fp360.transaction-preview.v1" or data.get("applied") is not False or data.get("installation_enabled") is not False:
                    raise ValueError("Vista previa inválida")
                viable=proc.get_successful() and data.get("viable") is True
                lines=["Revisión de instalación: "+data["package"],"Viable" if viable else "No viable","Huella del plan: "+data["plan_digest"]]
                lines.extend(c["action"]+" "+c["package"]+" "+c["detail"] for c in data["changes"])
                lines.append("No se ha instalado ningún paquete. Instalación real no habilitada.")
                self.output.get_buffer().set_text("\n".join(lines))
                self.status.set_text("Vista previa consultada. Instalación real no habilitada.")
            elif kind=="authorization":
                data=json.loads(out)
                if not ok or not proc.get_successful() or data.get("schema")!="fp360.store-authorization.v1" or data.get("applied") is not False or data.get("installation_enabled") is not False:
                    raise ValueError("Informe de autorización inválido")
                labels={"authorized":"Autorización previa detectada","denied":"Acceso denegado","authentication-required":"Se requiere autenticación administrativa","unavailable":"Servicio no disponible"}
                self.output.get_buffer().set_text(labels[data["state"]]+"\nConsulta informativa. No autoriza ninguna transacción ni instala software.")
                self.status.set_text("Permisos consultados. Instalación real no habilitada.")
            elif kind=="plan" and out:
                data=json.loads(out)
                if data.get("schema")!="fp360.install-plan.v1" or data.get("applied") is not False:
                    raise ValueError("Informe de simulación inválido")
                lines=["Plan de instalación: "+data["package"],"Resultado: "+("Viable en simulación" if data["simulation_ok"] and proc.get_successful() else "No viable"),"No se ha instalado ningún paquete.","Operaciones previstas:"]
                lines.extend(c["action"]+" "+c["package"]+" "+c["detail"] for c in data["changes"])
                lines.extend(["","Salida APT:",data["output"],data["errors"]])
                self.output.get_buffer().set_text("\n".join(lines))
                self.status.set_text("Plan consultado. Instalación real no habilitada.")
            else:
                self.output.get_buffer().set_text((out or "")+"\n"+(err or ""))
                self.status.set_text("Simulación completada; no garantiza instalación." if ok and proc.get_successful() else "Consulta fallida o interrumpida.")
        except (GLib.Error,ValueError,KeyError) as exc:
            self.status.set_text(str(exc))
    def close_center(self,*args):
        self.generation+=1
        if self.proc is not None:
            self.proc.force_exit()
            self.proc=None
if __name__=="__main__":
    w=Center()
    w.connect("destroy",Gtk.main_quit)
    w.show_all()
    w.refresh()
    Gtk.main()
