# Historial de desarrollo

## 0.1.0-alpha.5
- Alpha.4: ISO construida; timeout de 480 segundos en ambos modos. La hipótesis de menú esperando interacción no fue verificada mediante inspección de capturas.
- El test envía Intro por QMP tras esperar al firmware y conserva captura previa a la selección.
- Se amplía el límite a 720 segundos por VM para emulación TCG.
- La selección temporizada es una hipótesis de corrección que debe verificarse; no certifica el arranque.
- Diagnóstico de hardware independiente: pruebas CI superadas (run 50052447102).

## 0.1.0-alpha.4 — 2026-12-17
- Alpha.2 (run 50046702933) y Alpha.3 (run 50047196620): ISO generadas y subidas correctamente.
- Alpha.3: el test QEMU abortó antes de iniciar la VM por PermissionError al crear dist/boot-tests, directorio padre creado por root dentro del contenedor.
- Se crea dist desde el runner antes del contenedor y las evidencias QEMU se guardan en boot-evidence, fuera de dist.
- Se valida la escritura de evidencias antes de ejecutar QEMU; retención de candidatas 14 días si la política del repositorio lo permite.
- No se ha confirmado todavía ningún arranque.

## 0.1.0-alpha.3 — 2026-12-17
- Añade pruebas automáticas de arranque real en QEMU con BIOS y UEFI.
- Sonda de sesión gráfica limitada a Live y a la máquina CI identificada por SMBIOS.
- Evidencias JSON, salida serie, registro QEMU y captura cuando esté disponible.
- No prueba todavía instalación, Secure Boot ni hardware físico.
- Estado: pendiente de ejecutar.

## 0.1.0-alpha.2 — 2026-12-17
- Ejecución 50027092941: validación estática correcta; fallo de APT por policykit-1-gnome retirado de Trixie.
- Sustitución por mate-polkit, sin desactivar Polkit.
- Comprobación previa de candidatos de los tres perfiles y simulación de dependencias del perfil elegido.
- Informe El Torito y comprobación de entradas BIOS/UEFI de la ISO; no sustituye pruebas de arranque.
- Checkout sin credenciales persistentes.
- Estado: pendiente de verificar nueva construcción.

## 0.1.0-alpha.1
- Debian 13, XFCE, perfiles Lite/Education/Studio y workflow inicial.

## 0.1.0-alpha.6
- Integración de fp360-tools mediante packages.chroot y dependencias explícitas.
- Comprobación del estado instalado en la base dpkg del chroot antes de publicar la ISO.
- La validación de Alpha.5 sigue pendiente; Alpha.6 no certifica instalación en disco ni arranque gráfico.

## 0.1.0-alpha.7
Verify FP360 Tools alpha4 directly inside ISO squashfs before publishing; avoid dependence on cleaned chroot. ISO builds triggered by explicit build/config/version changes or manual dispatch, not every tools-only commit. Profile-specific concurrency. Boot validation remains pending.

## 0.1.0-alpha.9
- Evidencia Alpha.8: LightDM y Xorg activos, greeter funcional, error `Can't login unknown user 'user'`.
- `user-setup` faltaba en la lista explícita de paquetes. Debian Live lo recomienda para autologin cuando se desactivan Recommends.
- Se añade `user-setup` y se comprueba su instalación real dentro de SquashFS junto con los paquetes de sesión.
- Se conserva el mecanismo estándar Debian Live; no se crean cuentas persistentes ni se modifican permisos PAM.
- Pendiente validar arranque BIOS y UEFI de Alpha.9.
