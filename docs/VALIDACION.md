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

## Prueba automatizada QEMU (Alpha.3 y posteriores)

`python3 tests/boot-smoke.py dist/<imagen>.iso` ejecuta BIOS y UEFI en máquinas sin disco ni red, 2 vCPU y 3072 MiB. Requiere qemu-system-x86 y ovmf. Solo declara éxito si la sonda de la sesión Live detecta LightDM, xfce4-session, xfce4-panel y xfdesktop activos, con procesos XFCE de un usuario no root. La sonda no habilita login ni consola remota; solo emite un marcador por serie si el producto SMBIOS es FP360-CI. La prueba no acredita instalación, Secure Boot, persistencia, experiencia gráfica completa ni rendimiento en hardware real. Se guardan resultados y capturas si QMP está disponible. Las ISO subidas antes de esta prueba son candidatas, no versiones certificadas.

Alpha.4: evidencias en `boot-evidence/`, propiedad del usuario que ejecuta QEMU; no requieren sudo ni permisos globales de escritura. Alpha.3 abortó antes de iniciar una VM por permisos del directorio de salida.

Alpha.5: se envía Intro una vez por QMP al menú Live predeterminado tras 45 s en TCG o 15 s en KVM. Se conserva captura previa y final. La temporización puede requerir ajustes; el criterio de éxito sigue siendo el marcador de sesión gráfica, no la mera presencia del menú.
