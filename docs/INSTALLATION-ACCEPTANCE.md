# Protocolo de instalación Alpha 10 (pendiente)
Prerequisito: Alpha 9 con arranque gráfico BIOS y UEFI acreditado.
Se conserva Debian Installer live, ya configurado en build.sh. No se incorpora Calamares todavía.
Laboratorio: QEMU, disco QCOW2 nuevo de 32 GiB, 4096 MiB RAM, 2 vCPU, sin discos físicos ni carpetas compartidas. Crear un disco independiente por firmware. No reutilizar imágenes existentes.
1. Verificar SHA256 de ISO.
2. Arrancar instalador gráfico desde menú.
3. Elegir español, teclado español, zona Atlantic/Canary.
4. Seleccionar exclusivamente disco virtual vacío, particionado guiado.
5. Crear usuario de prueba con contraseña exclusiva y no publicada.
6. Finalizar, apagar y retirar ISO.
7. Arrancar desde disco, comprobar login XFCE, ausencia de autologin Live, versión de fp360-tools, persistencia de fichero de prueba tras reinicio.
8. Registrar errores, firmware, particiones, tiempo y evidencias sin contraseñas.
Repetir BIOS y UEFI. No confundir disco virtual con SSD/HDD físico ni TCG con rendimiento real.
No se automatiza particionado ni se autoriza borrado de discos físicos. Estado: pendiente.
Referencia: https://live-team.pages.debian.net/live-manual/html/live-manual.en.html capítulo 12.
