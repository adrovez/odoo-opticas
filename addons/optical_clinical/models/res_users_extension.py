from odoo import models, fields


class ResUsersExtension(models.Model):
    _inherit = 'res.users'

    sucursal_ids = fields.Many2many(
        'stock.warehouse',
        'res_users_warehouse_rel',
        'user_id',
        'warehouse_id',
        string='Sucursales Asignadas',
    )
    sucursal_default_id = fields.Many2one(
        'stock.warehouse',
        string='Sucursal Principal',
        domain="[('id', 'in', sucursal_ids)]",
    )
