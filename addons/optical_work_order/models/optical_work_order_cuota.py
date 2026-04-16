from odoo import models, fields


class OpticalWorkOrderCuota(models.Model):
    _name = 'optical.work.order.cuota'
    _description = 'Cuota de Orden de Trabajo'
    _order = 'numero asc'

    ot_id             = fields.Many2one('optical.work.order', string='OT',
                                        required=True, ondelete='cascade', index=True)
    numero            = fields.Integer(string='N° Cuota')
    fecha_vencimiento = fields.Date(string='Fecha de Vencimiento')
    monto             = fields.Float(string='Monto', digits=(12, 0))
    pagado            = fields.Boolean(string='Pagada', default=False)
    fecha_pago        = fields.Date(string='Fecha de Pago')
    forma_pago_id     = fields.Many2one('account.journal', string='Forma de Pago')
    observacion       = fields.Char(string='Observación')
