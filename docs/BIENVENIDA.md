# Centro de Bienvenida FP360

Prototipo GTK 3 independiente, aún no incluido en la ISO. En Debian con escritorio gráfico:
```sh
sudo apt install python3-gi gir1.2-gtk-3.0
python3 tools/welcome.py
```
Abre aplicaciones existentes mediante rutas detectadas, sin shell, y deshabilita las que faltan. Ejecuta el diagnóstico local sin bloquear la interfaz. No instala software, no modifica ajustes y no transmite datos. Craft y FP360 no están integrados.

Pendiente: prueba gráfica, accesibilidad, traducciones, adaptación a pantallas pequeñas, empaquetado e integración en XFCE después de validar el arranque.

## Integración System Center
Botón de acceso directo al centro GTK local, deshabilitado si falta el archivo. Prueba gráfica comprueba el comando de lanzamiento mediante mock; no certifica el arranque completo del escritorio. Paquete Alpha 3 incorpora el enlace.
