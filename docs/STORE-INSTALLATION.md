# Instalación segura: fase 1
Plan estructurado APT sin privilegios, lista cerrada, --no-remove, rechazo de eliminaciones, timeout, salida JSON. No es autorización ni garantía de transacción futura. No ejecuta instalaciones. Fase 2: evaluar PackageKit con Polkit, identidad del paquete y origen, confirmación y revalidación; no permitir comandos arbitrarios ni desactivar firmas. Pruebas unitarias y simulación Debian 13 sin cambios en inventario dpkg. Integración gráfica y empaquetado pendientes.

## Fase 2: integración
La interfaz invoca el planificador sin privilegios y muestra las operaciones y salida APT. El paquete alpha5 incluye fp360-store-plan. No habilita instalaciones reales ni Polkit todavía.
