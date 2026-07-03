# OdooExtinguersher

Repositorio oficial del módulo `extinguisher_nfc_traceability` (ExtinTrack) para Odoo 19.

## ¿Para qué sirve?

Este módulo añade trazabilidad integral de extintores por serie/lote usando NFC/QR, con control de estados, auditoría de eventos y endpoints XML-RPC para integración con aplicaciones móviles.

## Funcionalidades que añade

- Gestión de unidades de extintor con estados de ciclo de vida.
- Identificadores únicos NFC (`nfc_uid`) y QR (`qr_code`).
- Historial de eventos inmutable por unidad.
- Reglas de transición de estados validadas en backend.
- Integración XML-RPC (`rpc_register_nfc`, `rpc_trace_by_nfc`, `rpc_trace_by_qr`, `rpc_receive_extinguisher`, `rpc_get_trace`).
- Seguridad por grupos, ACL y regla multi-compañía.
- Traducción al castellano (`es_ES`) incluida.

## Estructura

- `addons/extinguisher_nfc_traceability/`
  - Módulo principal de Odoo
  - README técnico del módulo
  - Documentación de arquitectura, contrato API, runbook y security gate

## Instalación

1. Copiar `addons/extinguisher_nfc_traceability` en el `addons_path` de tu instancia Odoo.
2. Actualizar lista de aplicaciones.
3. Instalar módulo técnico `extinguisher_nfc_traceability`.

Instalación por CLI:

```bash
odoo-bin -c /ruta/odoo.conf -d <database> -i extinguisher_nfc_traceability --stop-after-init
```

Actualización por CLI:

```bash
odoo-bin -c /ruta/odoo.conf -d <database> -u extinguisher_nfc_traceability --stop-after-init
```

## Idioma castellano

El módulo incluye catálogo de traducciones en:

- `addons/extinguisher_nfc_traceability/i18n/es_ES.po`

## Licencia y restricción de uso

Copyright (c) Iván Rosario Dev. All rights reserved.

Este software es propietario. No se permite la distribución, uso, copia, modificación o explotación (total o parcial) sin autorización previa, expresa y por escrito de Iván Rosario Dev.

Ver términos completos en:

- `addons/extinguisher_nfc_traceability/LICENSE`
