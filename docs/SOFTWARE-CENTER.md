# Catálogo de software
Primera capa de datos, solo lectura. Lista curada de paquetes Debian y fp360-tools. Consulta dpkg-query y apt-cache policy sin shell ni actualización de índices. Candidato local no garantiza descarga, firma válida, dependencias resolubles ni compatibilidad. Índices pueden estar obsoletos. No incluye Craft ni otras aplicaciones FP360 sin paquetes verificados. No instala ni elimina software. Pendiente interfaz GTK, simulación de transacciones y autorización administrativa. No integrado en DEB ni ISO.

## Interfaz GTK
Catálogo asíncrono y simulación apt-get -s --no-remove install con lista cerrada de paquetes. Sin sudo ni instalación real. Muestra salida original APT; no calcula espacio de forma independiente ni verifica firmas de descarga. Prueba gráfica consulta catálogo y verifica argumentos; ejecución de simulación real y empaquetado pendientes.

## Paquete Alpha 4
Incluye catálogo, interfaz GTK, lanzadores y acceso desde Welcome. CI Debian 13 consulta catálogo instalado, prueba GTK y ejecuta simulación de Writer comparando inventario dpkg antes y después. Pendiente resultado CI; no habilita instalación real.
