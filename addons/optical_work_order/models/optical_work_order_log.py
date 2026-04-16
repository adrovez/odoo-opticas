from odoo import models, fields


class OpticalWorkOrderLog(models.Model):
    _name = 'optical.work.order.log'
    _description = 'Historial de Orden de Trabajo'
    _order = 'fecha desc'

    ot_id         = fields.Many2one('optical.work.order', string='OT',
                                    required=True, ondelete='cascade', index=True)
    stage_id      = fields.Many2one('optical.work.order.stage', string='Estado')
    fecha         = fields.Datetime(string='Fecha', default=fields.Datetime.now)
    responsable_id = fields.Many2one('res.users', string='Responsable',
                                     default=lambda self: self.env.user)
    observacion   = fields.Char(string='Observación')
