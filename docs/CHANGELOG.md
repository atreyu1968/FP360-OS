# Historial de desarrollo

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
