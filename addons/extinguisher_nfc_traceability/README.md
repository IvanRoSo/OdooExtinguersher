# ExtinTrack - Trazabilidad NFC/QR para Extintores (Odoo 19)

## Descripción

ExtinTrack es un módulo profesional para Odoo 19 que implementa trazabilidad completa del ciclo de vida de extintores serializados, combinando identificadores NFC/QR con auditoría de eventos por unidad.

Su objetivo es dar visibilidad operativa y control de cumplimiento sobre cada movimiento de un extintor: recepción, almacén, demo, vehículo comercial, venta, entrega, reparación y retorno.

## Funcionalidades principales

- Gestión de unidades de extintor sobre `stock.lot`.
- Identificación unívoca por `nfc_uid` y `qr_code`.
- Flujo de estados con validación de transiciones en backend.
- Historial de eventos inmutable por unidad (`extinguisher.trace.event`).
- Integración XML-RPC para apps móviles (canal oficial `extintrack_mobile`).
- Seguridad por grupos, ACL y regla multi-compañía.
- Arquitectura SOLID con servicio de dominio dedicado.

## Qué añade en Odoo

- Marca de producto: `Is Fire Extinguisher` en `product.template`.
- Nuevos campos de trazabilidad en `stock.lot`.
- Menú funcional `ExtinTrack` con:
  - `Extinguisher Units`
  - `Lifecycle Events`
- Vistas de búsqueda con filtros por estado y tokens NFC/QR.

## Instalación

### Requisitos

- Odoo 19
- Módulos base: `base`, `mail`, `stock`

### Pasos

1. Copiar el módulo en la ruta de addons del entorno.
2. Verificar que la ruta esté en `addons_path`.
3. Actualizar lista de aplicaciones.
4. Instalar módulo técnico `extinguisher_nfc_traceability`.

### Instalación por CLI

```bash
odoo-bin -c /ruta/odoo.conf -d <database> -i extinguisher_nfc_traceability --stop-after-init
```

### Upgrade por CLI

```bash
odoo-bin -c /ruta/odoo.conf -d <database> -u extinguisher_nfc_traceability --stop-after-init
```

## Integración móvil (XML-RPC)

Métodos públicos disponibles en modelo `stock.lot`:

- `rpc_register_nfc`
- `rpc_trace_by_nfc`
- `rpc_trace_by_qr`
- `rpc_receive_extinguisher`
- `rpc_get_trace`

Ver contrato completo en `docs/XMLRPC_CONTRACT.md`.

## Documentación técnica

- Arquitectura: `docs/ARCHITECTURE.md`
- Contrato XML-RPC: `docs/XMLRPC_CONTRACT.md`
- Runbook operativo: `docs/OPERATIONS_RUNBOOK.md`
- Security gate: `docs/SECURITY_GATE.md`

## Idioma castellano

El módulo incluye catálogo de traducciones en castellano (`i18n/es_ES.po`) para textos funcionales clave de interfaz y seguridad.

## Licencia y uso

Este módulo es software propietario de Iván Rosario Dev.

No se permite la distribución, cesión, sublicencia, uso ni explotación total o parcial sin autorización previa y expresa por escrito de Iván Rosario Dev.

Ver términos en `LICENSE`.
