from odoo import models, fields


class OpticalWorkOrderStage(models.Model):
    _name = 'optical.work.order.stage'
    _description = 'Estado de Orden de Trabajo'
    _order = 'sequence, id'

    name     = fields.Char(string='Estado', required=True, translate=True)
    sequence = fields.Integer(string='Secuencia', default=10)
    is_final = fields.Boolean(string='Estado Final', default=False,
                              help='Marcar como final (ej: Entregada)')
    fold     = fields.Boolean(string='Plegado en Kanban', default=False)
    color    = fields.Integer(string='Color')
