# Resolución PackageKit 0.13
Cliente experimental mediante libpackagekit-glib introspectada, que utiliza D-Bus. Resolve de solo lectura y coincidencia exacta con versión y arquitectura solicitadas. Prueba Debian con candidato APT real e inventario antes/después. Pendiente comprobar firma API y resultado en CI. No instala ni verifica confianza del origen. No empaquetado todavía.

CI 50162783508 falló por argumento 4 no nullable en resolve. Se proporciona callback de progreso sin efectos y se imprime firma introspectada en CI. Pendiente nueva ejecución.
