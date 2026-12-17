# Integración de aplicaciones

No se incluyen binarios externos en 0.1. Para cada aplicación Craft o FP360:
1. Identificar repositorio oficial, versión y licencia de redistribución.
2. Obtener o compilar paquete amd64 Linux verificable, preferiblemente DEB.
3. Probar dependencias, apertura de archivos, guardado, exportación, consumo y actualizaciones.
4. Incorporar al catálogo solo tras superar validación; mantener alternativa si existe.
5. Conservar SQLite local donde proceda, sin compartir el fichero por SMB como base multiusuario.

Prioridad: WordCraft, GridCraft, DeckCraft, PdfCraft; CONTA FP360, ERP360, Verifactu360, Motor Editorial FP360, Biblioteca y Orienta360. Los nombres Craft son candidatos, no afirmaciones de disponibilidad.

IA: servidor local autenticado o API autorizada; secretos fuera de la ISO. Modo examen y gestión de aula requieren diseño y auditoría posteriores.
