# Plan de Pendientes del Proyecto WMS

## Tareas a Implementar

### 1. Workflow Automático (orders/views.py)
- [ ] **Auto-crear Packing al completar Picking**: Modificar `PickingCompleteView` para crear automáticamente un Packing cuando se completa
- [ ] **Auto-crear Shipping al completar Packing**: Modificar `PackingCompleteView` para crear automáticamente un Shipping cuando se completa
- [ ] **Actualizar estados de SalesOrder automáticamente**: Cambiar el estado de la orden según el proceso (picking → packing → shipped → delivered)

### 2. Validación de Transiciones de Estado
- [ ] **Validar transiciones Picking**: Solo permitir pending → in_progress → completed
- [ ] **Validar transiciones Packing**: Solo permitir pending → in_progress → completed  
- [ ] **Validar transiciones Shipping**: Solo permitir pending → in_transit → delivered

### 3. Prevención de Overselling (Prevenir sobre-venta)
- [ ] **Validar stock en SalesOrderConfirmView**: Verificar disponibilidad de stock antes de confirmar orden
- [ ] **Reservar stock al confirmar**: Crear reserva de stock cuando se confirma la orden
- [ ] **Liberar reserva al cancelar**: Liberar stock reservado si se cancela la orden

### 4. Badge de Notificaciones Real (templates/base.html)
- [ ] **Obtener conteo real de notificaciones no leídas**
- [ ] **Mostrar badge con número real en el navbar**

### 5. Documentación API (Swagger/OpenAPI)
- [ ] **Instalar drf-spectacular**
- [ ] **Configurar en settings.py**
- [ ] **Generar esquema OpenAPI**
- [ ] **Agregar URLs de swagger**

---

## Información Recopilada

### Modelos analizados:
- **SalesOrder**: Estados - draft, confirmed, processing, picking, packing, shipped, delivered, cancelled
- **Picking**: Estados - pending, in_progress, completed, cancelled
- **Packing**: Estados - pending, in_progress, completed, cancelled
- **Shipping**: Estados - pending, in_transit, delivered, returned, cancelled
- **Notification**: Tiene `is_read` y métodos para marcar como leída

### Vistas críticas:
- `SalesOrderConfirmView` - Donde se crea el Picking
- `PickingCompleteView` - Donde debe crearse el Packing automáticamente
- `PackingCompleteView` - Donde debe crearse el Shipping automáticamente

---

## Archivos a modificar:
1. `orders/views.py` - Workflow automático y validaciones
2. `templates/base.html` - Badge de notificaciones
3. `SYSTEM_WMS/settings.py` - Configuración Swagger
4. `SYSTEM_WMS/urls.py` - URLs de documentación API

