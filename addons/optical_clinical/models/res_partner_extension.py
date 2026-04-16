from odoo import models, fields, api


class ResPartnerExtension(models.Model):
    _inherit = 'res.partner'

    # Tipo de partner en el sistema óptico
    tipo_partner = fields.Selection([
        ('paciente',          'Paciente'),
        ('empresa_convenio',  'ClienteEmpresa'),
    ], string='Tipo en Óptica')

    es_paciente         = fields.Boolean(string='Es Paciente',        compute='_compute_tipos', store=True)
    es_cliente_empresa  = fields.Boolean(string='Es ClienteEmpresa',  compute='_compute_tipos', store=True)

    # Vinculación Paciente → ClienteEmpresa (sin usar parent_id nativo)
    cliente_empresa_id = fields.Many2one(
        'res.partner',
        string='Empresa Convenio',
        domain=[('es_cliente_empresa', '=', True)],
        ondelete='restrict',
    )

    # Datos clínicos del Paciente
    fecha_nacimiento  = fields.Date(string='Fecha de Nacimiento')
    tipo_prevision    = fields.Char(string='Previsión', size=50)

    # Historial clínico (computed)
    consulta_ids = fields.One2many(
        'optical.consultation',
        'paciente_id',
        string='Consultas',
    )
    receta_ids = fields.One2many(
        'optical.prescription',
        'paciente_id',
        string='Recetas',
    )
    anamnesis_ids = fields.One2many(
        'optical.anamnesis',
        'paciente_id',
        string='Anamnesis',
    )

    @api.onchange('company_type')
    def _onchange_company_type_optica(self):
        """Auto-asigna Tipo en Óptica al cambiar entre Persona y Compañía."""
        if self.company_type == 'company':
            self.tipo_partner = 'empresa_convenio'
        else:
            self.tipo_partner = 'paciente'

    @api.depends('tipo_partner')
    def _compute_tipos(self):
        for rec in self:
            rec.es_paciente        = rec.tipo_partner == 'paciente'
            rec.es_cliente_empresa = rec.tipo_partner == 'empresa_convenio'

    @api.model
    def _name_search(self, name='', domain=None, operator='ilike', limit=100, order=None):
        """Permite buscar Pacientes por nombre O por RUT (vat)."""
        domain = list(domain or [])
        if name:
            domain = ['|', ('name', operator, name), ('vat', 'ilike', name)] + domain
        return self._search(domain, limit=limit, order=order)
