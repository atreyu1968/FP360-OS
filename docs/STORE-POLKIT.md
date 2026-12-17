# Ensayo de autorización
Comprueba la política real de Debian para org.freedesktop.packagekit.package-install con un usuario ordinario sin agente gráfico. Exige código 1 de pkcheck (no autorizado), no acepta errores de infraestructura como éxito. No modifica políticas ni instala paquetes durante la comprobación. No prueba sesión gráfica activa, autenticación positiva ni restricciones específicas del catálogo; pendientes en VM. La prueba anterior de transacciones root superó CI 50149062877. ISO Alpha 7 compilada pero prueba de arranque fallida, run 50145970855.

## Corrección 0.8.1
CI 50159567968 mostró auth_admin para any/inactive y auth_admin_keep para active, y el mensaje Authorization requires authentication and -u wasn't passed. Se acepta código 1 (denegación) o código 2 únicamente acompañado del mensaje de autenticación requerida, nunca éxito ni error genérico. Pendiente reejecución. No acredita autorización positiva ni sesión gráfica.
