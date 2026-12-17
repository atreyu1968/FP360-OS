# Comparación de inventarios
python3 tools/package-diff.py anterior.json nuevo.json. Requiere dpkg y Python 3. Compara nombre y arquitectura y utiliza la semántica Debian de versiones, incluyendo epoch y tilde. Solo lectura; no consulta repositorios ni instala paquetes. No determina vulnerabilidades ni seguridad de una actualización. Pruebas pendientes.
