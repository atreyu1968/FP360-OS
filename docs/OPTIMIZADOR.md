# FP360 Optimizer — fase experimental

Primer ajuste: compositor XFCE. Lite lo desactiva; Education y Studio lo activan. El usuario puede previsualizar sin modificar nada. No se ejecuta automáticamente, no requiere sudo y no cambia servicios, seguridad, swap, red ni parámetros del núcleo.

Ejemplos en sesión XFCE:
```sh
python3 tools/optimizer.py plan --profile lite
python3 tools/optimizer.py apply --profile lite --backup "$HOME/fp360-compositor.json"
python3 tools/optimizer.py restore --backup "$HOME/fp360-compositor.json"
```

La propiedad debe existir; si no existe se rechaza el cambio. La copia no se sobrescribe y se conserva tras restaurar. Ante fallo se intenta restaurar; si también falla se conserva la copia para recuperación manual. Desactivar composición puede causar tearing o reducir efectos visuales; no garantiza mayor rendimiento. Las pruebas unitarias simulan xfconf; falta prueba real XFCE y medición comparativa. No incluido en ISO ni paquete todavía.
