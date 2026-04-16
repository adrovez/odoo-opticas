from odoo import models, fields


class OpticalPrescription(models.Model):
    _name = 'optical.prescription'
    _description = 'Receta Óptica'
    _order = 'fecha desc'

    paciente_id = fields.Many2one(
        'res.partner', string='Paciente', required=True,
        domain=[('es_paciente', '=', True)], ondelete='restrict',
    )
    fecha = fields.Date(string='Fecha', required=True, default=fields.Date.today)
    responsable_id = fields.Many2one(
        'res.users', string='Responsable', default=lambda self: self.env.user,
    )

    # ── Flags generales ───────────────────────────────────────────────────────
    laboratorio_externo = fields.Boolean(string='Cristales de Laboratorio')
    urgente             = fields.Boolean(string='Urgente')

    # ── Secciones activas ─────────────────────────────────────────────────────
    incluir_lejos = fields.Boolean(string='Incluir Cristales Lejos', default=False)
    incluir_cerca = fields.Boolean(string='Incluir Cristales Cerca', default=False)

    # ── ADD (Adición) — calcula automáticamente los campos Cerca ──────────────
    add_esfera = fields.Float(string='ADD', digits=(4, 2), default=0.0)

    # ── OJO DERECHO — LEJOS ───────────────────────────────────────────────────
    od_lejos_esferico  = fields.Float(string='Esférico',   digits=(4, 2))
    od_lejos_cilindro  = fields.Float(string='Cilíndrico', digits=(4, 2))
    od_lejos_eje       = fields.Integer(string='Eje')
    od_lejos_obs       = fields.Char(string='Observación', size=100)

    # ── OJO IZQUIERDO — LEJOS ─────────────────────────────────────────────────
    oi_lejos_esferico  = fields.Float(string='Esférico',   digits=(4, 2))
    oi_lejos_cilindro  = fields.Float(string='Cilíndrico', digits=(4, 2))
    oi_lejos_eje       = fields.Integer(string='Eje')
    oi_lejos_obs       = fields.Char(string='Observación', size=100)

    # ── DP LEJOS ──────────────────────────────────────────────────────────────
    dp_lejos     = fields.Float(string='DP Lejos (mm)', digits=(4, 1))
    dp_lejos_obs = fields.Char(string='Observación DP Lejos', size=100)

    # ── OJO DERECHO — CERCA ───────────────────────────────────────────────────
    od_cerca_esferico  = fields.Float(string='Esférico',   digits=(4, 2))
    od_cerca_cilindro  = fields.Float(string='Cilíndrico', digits=(4, 2))
    od_cerca_eje       = fields.Integer(string='Eje')
    od_cerca_obs       = fields.Char(string='Observación', size=100)

    # ── OJO IZQUIERDO — CERCA ─────────────────────────────────────────────────
    oi_cerca_esferico  = fields.Float(string='Esférico',   digits=(4, 2))
    oi_cerca_cilindro  = fields.Float(string='Cilíndrico', digits=(4, 2))
    oi_cerca_eje       = fields.Integer(string='Eje')
    oi_cerca_obs       = fields.Char(string='Observación', size=100)

    # ── DP CERCA ──────────────────────────────────────────────────────────────
    dp_cerca     = fields.Float(string='DP Cerca (mm)', digits=(4, 1))
    dp_cerca_obs = fields.Char(string='Observación DP Cerca', size=100)

    # ── Observaciones generales ───────────────────────────────────────────────
    observaciones = fields.Text(string='Observaciones Generales')
