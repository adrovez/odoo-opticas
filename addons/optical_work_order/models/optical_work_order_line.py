from odoo import models, fields, api


class OpticalWorkOrderLine(models.Model):
    _name = 'optical.work.order.line'
    _description = 'Línea de Orden de Trabajo'
    _order = 'sequence, id'

    ot_id       = fields.Many2one('optical.work.order', string='OT',
                                  required=True, ondelete='cascade', index=True)
    sequence    = fields.Integer(string='Seq.', default=10)
    product_id  = fields.Many2one('product.product', string='Producto/Servicio',
                                  required=True, index=True)
    descripcion = fields.Char(string='Descripción')
    cantidad    = fields.Float(string='Cantidad', default=1.0, digits=(12, 2))
    precio_unit = fields.Float(string='Precio Unit.', digits=(12, 0))
    subtotal    = fields.Float(string='Subtotal', compute='_compute_subtotal',
                               store=True, digits=(12, 0))

    @api.depends('cantidad', 'precio_unit')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.cantidad * line.precio_unit

    @api.onchange('product_id')
    def _onchange_product(self):
        if self.product_id:
            self.descripcion = self.product_id.name
            self.precio_unit = self.product_id.lst_price
