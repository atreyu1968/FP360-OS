#!/usr/bin/env python3
"""Untrusted request format. Validation does not authorize installation."""
import json
import re
def validate(data):
    if not isinstance(data,dict) or set(data)!={"schema","package","plan_digest"}:
        raise ValueError("Campos de solicitud inválidos")
    if data["schema"]!="fp360.install-request.v1":
        raise ValueError("Versión de solicitud inválida")
    if not isinstance(data["package"],str) or not re.fullmatch(r"[a-z0-9][a-z0-9+.-]{1,127}",data["package"]):
        raise ValueError("Nombre de paquete inválido")
    if not isinstance(data["plan_digest"],str) or not re.fullmatch(r"[0-9a-f]{64}",data["plan_digest"]):
        raise ValueError("Huella inválida")
    return dict(data)
def from_preflight(report):
    if report.get("schema")!="fp360.preflight.v1" or report.get("preflight_passed") is not True or report.get("applied") is not False or report.get("installation_enabled") is not False:
        raise ValueError("Revisión no favorable")
    preview=report["checks"]["preview"]
    if preview.get("package")!=report.get("package") or preview.get("viable") is not True:
        raise ValueError("Vista previa incoherente")
    return validate({"schema":"fp360.install-request.v1","package":report["package"],"plan_digest":preview["plan_digest"]})
