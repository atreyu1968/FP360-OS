# Paquetes nativos FP360 OS

Primer paquete experimental: fp360-tools 0.1.0~alpha1. Incluye diagnóstico y bienvenida, lanzadores y entrada de menú. No contiene Craft ni ERP360. No instala servicios, no modifica ajustes del usuario ni habilita inicio automático.

Construcción: bash packaging/build-tools.sh
Instalación en Debian 13: sudo apt install ./packages/fp360-tools_0.1.0~alpha1_all.deb
Desinstalación: sudo apt remove fp360-tools

CI construye el paquete, instala dependencias en un contenedor Debian 13, valida el informe JSON, la entrada de menú y la creación de ventana GTK, y comprueba la retirada de lanzadores. Pendiente de resultado y prueba sobre escritorio real. El SHA256 verifica integridad, no autenticidad. No existe todavía repositorio APT firmado; no distribuir como versión estable.

## Alpha 2
Incluye System Center y siete herramientas. Prueba de instalación Debian 13, ejecución de diagnósticos, recorrido GTK desde archivos instalados y retirada de lanzadores. La ISO usa esta versión. Pendiente confirmar CI.
