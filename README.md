# FP360 OS — Education Linux

**0.1 Alpha — experimental, no apto aún para producción.**

Distribución educativa derivada de Debian 13 (Trixie), amd64, XFCE, orientada a reutilización de equipos de bajos recursos y a la integración gradual de Craft y FP360.

## Construcción

En una VM Debian 13 amd64 dedicada, con acceso a Internet, al menos 40 GB libres y 4 GB RAM (8 GB recomendados):

```sh
sudo apt update
sudo apt install live-build debootstrap xorriso squashfs-tools
sudo bash build.sh lite
```

Perfiles previstos: `lite`, `education`, `studio`. Salida: `dist/`. No ejecutar en un sistema de producción: live-build utiliza chroot y montajes privilegiados.

## Estado

La configuración es una base de desarrollo. No se afirma que exista una ISO funcional hasta que finalice la construcción y se verifique el arranque BIOS/UEFI, la instalación y las aplicaciones. Craft y FP360 se añadirán tras revisar binarios Linux, dependencias, licencias y rendimiento.

## Principios

- Escritorio familiar en castellano, teclado español, zona horaria Atlantic/Canary.
- Seguridad Debian sin desactivar controles ni distribuir secretos.
- Paquetes nativos, perfiles ligeros y software bajo demanda.
- No recopilar datos del alumnado por defecto.
- No confundir el modo examen con una garantía absoluta contra fraude.

Consulte `docs/VALIDACION.md` antes de desplegar.
