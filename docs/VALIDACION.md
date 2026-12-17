# Validación y criterios de aceptación

La fase 0.1 es experimental. No instalar en equipos con datos sin copia de seguridad.

| Prueba | Criterio | Estado inicial |
|---|---|---|
| Construcción | ISO no vacía, SHA256 correcto, registro de compilación | Pendiente |
| BIOS y UEFI | Arranque en VM y sesión XFCE | Pendiente |
| Instalador | Instalación en disco virtual vacío, reinicio sin ISO | Pendiente |
| Escritorio | Panel inferior, menú Inicio, castellano y fondo | Pendiente |
| Hardware | Wi-Fi, Ethernet, audio, vídeo, suspensión, impresión | Pendiente |
| Rendimiento | Medir RAM disponible y PSS, arranque y lanzamiento de aplicaciones | Pendiente |
| Seguridad | Actualizaciones, permisos y ausencia de secretos | Pendiente |
| Craft/FP360 | Binario nativo, licencia, dependencias, pruebas funcionales | Pendiente |

Matriz: 2, 4 y 8 GB RAM; disco HDD y SSD; BIOS/UEFI. Medir tres ejecuciones, registrar mediana, versión y hardware. Objetivo Lite en reposo: <=650 MiB de RAM usada (MemTotal-MemAvailable), no garantía. Medir también ofimática con documento real y navegador con tres pestañas. No certificar equipos con 2 GB sin evidencia.

La construcción usa paquetes actuales de Trixie: es repetible como proceso, no necesariamente reproducible bit a bit. Para una publicación estable se fijarán versiones o snapshot, se generará SBOM, se revisarán licencias y se firmará el manifiesto.
