# Auditoría inicial de aplicaciones FP360 — 2026-12-17

Inspección de README y manifiestos de main, no compilación ni certificación.
- ERP360: README identifica 0.11.0-beta.2, SQLite 112, candidato no comercial. Instrucciones Linux históricas Python/uvicorn: revalidar versión exacta, dependencias, migraciones y seguridad. Servidor local o LAN HTTPS; SQLite en disco local del servidor.
- Motor Editorial: package.json y src-tauri/tauri.conf.json 0.27.2, Tauri 2, targets nsis/msi, icon.ico. Candidato DEB: configuración Linux separada, iconos PNG, dependencias WebKitGTK 4.1, Rust/Node bloqueados, revisar APIs nativas, pruebas documentales y almacenamiento. No alterar Windows.
- VeriFactu360 EDU: README describe prototipo/index.html, sin motor criptográfico/tributario en prototipo. Mantener avisos educativos y aislamiento.
- Biblioteca: README 0.9.8 piloto PHP/SQLite Ubuntu 24.04/Proxmox; instalador autocontenido, árbol parcialmente sincronizado. Preferir cliente web; no ejecutar instalador Ubuntu en Debian sin revisión.
- Craft: búsqueda inicial sin coincidencias; URL original pendiente.

Referencias: https://v2.tauri.app/distribute/debian/ y https://v2.tauri.app/start/prerequisites/

Puertas de admisión: commit exacto, licencia y permiso de redistribución, dependencias bloqueadas, compilación, instalación/desinstalación, prueba funcional con datos ficticios, aislamiento y rendimiento medido. No añadir al catálogo instalable hasta superar puertas. No incluir servidores activos por defecto en Lite.
