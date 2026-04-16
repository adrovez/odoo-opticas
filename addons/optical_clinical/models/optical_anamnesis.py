from odoo import models, fields


class OpticalAnamnesis(models.Model):
    _name = 'optical.anamnesis'
    _description = 'Anamnesis del Paciente'
    _rec_name = 'paciente_id'
    _order = 'fecha_ingreso desc'

    paciente_id = fields.Many2one(
        'res.partner',
        string='Paciente',
        required=True,
        domain=[('es_paciente', '=', True)],
        ondelete='restrict',
    )
    fecha_ingreso = fields.Datetime(
        string='Fecha de Ingreso',
        required=True,
        default=fields.Datetime.now,
    )
    responsable_id = fields.Many2one(
        'res.users',
        string='Responsable',
        required=True,
        default=lambda self: self.env.user,
    )
    sucursal_id = fields.Many2one(
        'stock.warehouse',
        string='Sucursal',
        required=True,
    )

    # Preguntas de salud
    hipertension = fields.Boolean(string='Hipertensión')
    diabetes = fields.Boolean(string='Diabetes')
    alergias = fields.Boolean(string='Alergias')
    usa_lentes = fields.Boolean(string='Usa Lentes Actualmente')
    observacion = fields.Text(string='Observaciones', size=500)

