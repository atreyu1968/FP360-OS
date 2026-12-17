# Protocolo de rendimiento FP360
Monitor experimental de solo lectura: CPU agregada (iowait contado como inactividad), RAM MemTotal-MemAvailable y swap utilizado. No identifica procesos ni mide GPU, latencia o velocidad de arranque. No requiere root.

En un equipo dedicado, esperar 120 segundos tras iniciar sesión, cerrar aplicaciones y mantener alimentación, resolución y carga constantes. Ejecutar tres series por condición, 60 muestras de un segundo, con nombres distintos:
```sh
python3 tools/performance-monitor.py --count 60 --label baseline --output baseline-1.json
python3 tools/optimizer.py apply --profile lite --backup compositor.json
python3 tools/performance-monitor.py --count 60 --label optimized --output optimized-1.json
python3 tools/optimizer.py restore --backup compositor.json
python3 tools/performance-monitor.py --count 60 --label restored --output restored-1.json
```
Repetir las mediciones tras estabilizar cada condición. Comparar medianas de medias de las series; registrar artefactos gráficos y percepción de fluidez. No atribuir causalidad a una única serie. Los resultados CI son del runner, no de FP360 OS. El monitor no está incluido aún en el paquete ni ISO.
