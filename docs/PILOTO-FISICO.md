# Protocolo piloto físico FP360 OS
Usar Alpha 12 o posterior solo tras comprobar CI y SHA256 de la ISO extraída. Registrar versión, perfil, firmware, RAM, CPU, tipo de disco, sin números de serie. No instalar en discos con datos; usar VM o disco de laboratorio dedicado y copia verificada.
## Secuencia
1. Arrancar Live BIOS/UEFI según equipo; registrar errores, idioma, teclado, escritorio, menú y fondo.
2. Comprobar red, sonido, resolución, USB y suspensión sin modificar datos.
3. En disco dedicado, instalar y retirar medio; comprobar dos reinicios, usuario normal, locale y zona horaria. Verificar persistencia con tools/persistence-check.py según su ayuda; no confundir con Live.
4. Medir tres muestras de reposo de 60 s tras 120 s de estabilización; registrar RAM usada MemTotal-MemAvailable y CPU. Objetivos Lite 650 MiB y 3%, no certificados.
5. Cronometrar arranque desde encendido hasta escritorio usable, Thunar y Writer; tres repeticiones, mediana, indicar SSD/HDD. Objetivos SSD 25 s, HDD 60 s, Thunar 2 s, Writer 5 s.
6. Comprobar Store solo simulación; no habilitar servicio experimental ni instalar Chrome sin validación.
## Registro
Equipo | versión | perfil | RAM | disco | firmware | arranque | RAM reposo | CPU reposo | Thunar | Writer | red | sonido | persistencia | incidencias | resultado
Resultado: aprobado, fallido, no probado. No aprobar despliegue si falla arranque, persistencia, seguridad o hardware esencial.
Alpha 12: CI 50181249957; artefacto 17175971142 expira 2026-12-31. Digest ZIP no equivale a SHA256 ISO. Alpha 14 CI 50185904451 pendiente al redactar.
