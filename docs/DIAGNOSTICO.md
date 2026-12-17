# Diagnóstico de hardware FP360 OS

Herramienta experimental independiente, todavía no incluida en la ISO. Funciona sin root, sin red y sin instalar dependencias (Python 3 en Linux).

```sh
python3 tools/hardware-report.py
python3 tools/hardware-report.py --sample 5 --output diagnostico.json
```

El informe registra arquitectura, CPU lógica disponible, RAM total/disponible, swap, capacidad ZRAM, uso CPU durante el muestreo, modo de arranque, número de dispositivos de bloque por indicador de rotación y espacio libre de la raíz. No contiene nombres de usuario, identificadores de hardware, MAC ni hostname. No modifica la configuración ni transmite el informe.

Recomendaciones preliminares:
- Menos de 1800 MiB: fuera del mínimo experimental.
- Desde 1800 MiB: Lite.
- Desde 7500 MiB y 4 CPU lógicas: Education.
- Desde 15000 MiB y 4 CPU lógicas: Studio.
- Arquitectura distinta de x86_64: no soportada por la ISO actual.

Los límites permiten memoria reservada por firmware; los perfiles no certifican GPU ni aplicaciones. No se debe instalar ni cambiar ajustes automáticamente. La CPU lógica no equivale a rendimiento de CPU, y el espacio raíz en Live puede pertenecer a un overlay. Medir tres veces con el escritorio inactivo y documentar las condiciones. La prueba CI comprueba el informe en el runner, no mide FP360 OS.

Próximas fases: integrar en la bienvenida XFCE tras validar ISO, contrastar en hardware físico y añadir pruebas de aplicaciones.
