
# -*- coding: utf-8 -*-
import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)

# AJUSTAR si los valores técnicos difieren
STATE_MAP = {
    # 'draft': 'draft',
    # 'vigente': 'active',
}

TYPE_MAP = {
    # 'prov': 'prov',
}

def post_init_hook(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})
    Old = env['x_bonds.orders'].sudo()
    New = env['sid_bonds_orders'].sudo()

    if 'old_x_id' not in New._fields:
        _logger.warning('Campo old_x_id no existe en sid_bonds_orders. Migración no idempotente.')

    olds = Old.search([])
    _logger.info('Migrando %s registros desde x_bonds.orders', len(olds))

    for old in olds:
        new = None
        if 'old_x_id' in New._fields:
            new = New.search([('old_x_id', '=', old.id)], limit=1)

        vals = {
            'old_x_id': old.id if 'old_x_id' in New._fields else None,
            'name': old.x_name or 'New',
            'reference': old.x_name or False,
            'partner_id': old.x_cliente.id if old.x_cliente else False,
            'journal_id': old.x_banco.id if old.x_banco else False,
            'currency_id': old.x_currency_id.id if old.x_currency_id else False,
            'amount': old.x_importe or 0.0,
            'issue_date': old.x_create or False,
            'due_date': old.x_date or False,
            'is_digital': bool(old.x_modo),
            'reviewed': bool(old.x_revisado),
            'state': STATE_MAP.get(old.x_estado, 'draft') if getattr(old, 'x_estado', False) else 'draft',
            'aval_type': TYPE_MAP.get(old.x_tipo, old.x_tipo) if getattr(old, 'x_tipo', False) else False,
            'variation_threshold_pct': 3.0 if 'variation_threshold_pct' in New._fields else None,
        }
        vals = {k: v for k, v in vals.items() if v is not None}

        if new:
            new.with_context(tracking_disable=True).write(vals)
        else:
            ctx = dict(env.context, mail_create_nosubscribe=True, mail_notrack=True)
            new = New.with_context(ctx).create(vals)

        if getattr(old, 'x_pedidos', False):
            new.write({'contract_ids': [(6, 0, old.x_pedidos.ids)]})

        if getattr(old, 'x_aval', False):
            new.write({'pdf_aval': old.x_aval})

        msgs = env['mail.message'].sudo().search([
            ('model', '=', 'x_bonds.orders'),
            ('res_id', '=', old.id),
        ])
        if msgs:
            msgs.write({'model': 'sid_bonds_orders', 'res_id': new.id})

        foll = env['mail.followers'].sudo().search([
            ('res_model', '=', 'x_bonds.orders'),
            ('res_id', '=', old.id),
        ])
        if foll:
            foll.write({'res_model': 'sid_bonds_orders', 'res_id': new.id})

    _logger.info('Migración finalizada.')
