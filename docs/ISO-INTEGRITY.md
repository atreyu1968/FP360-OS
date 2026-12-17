# Integridad ISO
python3 tools/verify-iso.py FP360.iso FP360.sha256 (usar nombres reales). Lee en bloques de 1 MiB, verifica nombre y SHA256, devuelve JSON y código 0 solo si coincide y no está vacío. Funciona con Python 3 estándar. No autentica al editor: obtener manifiesto por canal confiable; firma de publicación pendiente. No prueba arranque ni instalación. CI pendiente.
