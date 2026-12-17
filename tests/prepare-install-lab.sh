#!/bin/bash
set -euo pipefail
if [ "$#" -ne 1 ]; then echo "Usage: $0 NEW_DIRECTORY" >&2; exit 2; fi
command -v qemu-img >/dev/null
umask 077
mkdir -- "$1"
for firmware in bios uefi; do
  qemu-img create -f qcow2 "$1/$firmware.qcow2" 32G
  qemu-img info --output=json "$1/$firmware.qcow2" > "$1/$firmware.json"
done
echo "Empty virtual disks prepared. No installation performed."
