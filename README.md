
# Migración x_bonds.orders → sid_bonds_orders

Este paquete añade un `post_init_hook` para migrar los registros existentes
creados con Studio (`x_bonds.orders`) al nuevo modelo `sid_bonds_orders`.

## Qué migra
- Campos simples (cliente, banco, moneda, importe, fechas, tipo, estado)
- Relaciones many2many con contratos/pedidos
- PDF binario (crea nuevo attachment compatible con cloud_base)
- Chatter: mensajes y seguidores

## Uso
1. Copia `hooks.py` y registra `post_init_hook` en el `__manifest__.py` del módulo nuevo.
2. Asegura que `sid_bonds_orders` tenga el campo `old_x_id`.
3. Ajusta `STATE_MAP` y `TYPE_MAP` si es necesario.
4. Instala el módulo.
