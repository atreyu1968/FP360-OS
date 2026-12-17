# Repositorio APT FP360

Infraestructura experimental, sin publicación pública. El constructor recibe paquetes .deb, un destino nuevo y la huella de una clave GPG existente. Genera índices Packages, Release, InRelease, Release.gpg y clave pública. CI genera una clave efímera exclusiva de pruebas, comprueba instalación mediante APT y rechazo sin clave de confianza. No se publica esa clave ni se usa en producción.

Para producción: custodiar clave fuera del repositorio, verificar huella por canal independiente, publicar por HTTPS, configurar Signed-By específico, definir caducidad de metadatos y rotación de claves, política de versiones y rollback. No usar trusted=yes ni desactivar verificación de firmas. La firma de metadatos protege integridad y procedencia bajo la clave confiada; no certifica seguridad de las aplicaciones. No hay URL APT operativa todavía.

El constructor no sobrescribe destinos existentes. Solo admite amd64 y all. No se ha implementado publicación atómica, actualización de índices incrementales ni firma de producción.
