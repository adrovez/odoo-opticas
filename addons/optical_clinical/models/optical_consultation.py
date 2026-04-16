from odoo import models, fields, api


class OpticalConsultation(models.Model):
    _name = 'optical.consultation'
    _description = 'Consulta / Atención Óptica'
    _order = 'fecha desc'

    name = fields.Char(
        string='Número', required=True, copy=False,
        readonly=True, default='Nuevo',
    )

    # ── Cabecera ──────────────────────────────────────────────────────────────
    paciente_id = fields.Many2one(
        'res.partner', string='Paciente', required=True,
        domain=[('es_paciente', '=', True)], ondelete='restrict',
    )
    cliente_empresa_id = fields.Many2one(
        'res.partner', string='ClienteEmpresa',
        domain=[('es_cliente_empresa', '=', True)],
        compute='_compute_cliente_empresa', store=True, readonly=False,
    )
    fecha = fields.Date(
        string='Fecha de Atención', required=True,
        default=fields.Date.today, readonly=True,
    )
    responsable_id = fields.Many2one(
        'res.users', string='Optometrista', required=True,
        default=lambda self: self.env.user, readonly=True,
    )
    sucursal_id = fields.Many2one(
        'stock.warehouse', string='Sucursal', required=True,
        default=lambda self: self._default_sucursal(),
    )

    # ── Registros vinculados (auto-creados al guardar) ────────────────────────
    anamnesis_id = fields.Many2one('optical.anamnesis',    string='Anamnesis', readonly=True)
    receta_id    = fields.Many2one('optical.prescription', string='Receta',    readonly=True)

    # ── Campos Anamnesis (Tab 1) ──────────────────────────────────────────────
    hipertension  = fields.Boolean(string='Hipertensión')
    diabetes      = fields.Boolean(string='Diabetes')
    alergias      = fields.Boolean(string='Alergias')
    usa_lentes    = fields.Boolean(string='Usa Lentes Actualmente')
    obs_anamnesis = fields.Text(string='Observaciones')

    # ── Flags Receta (Tab 2) ──────────────────────────────────────────────────
    laboratorio_externo = fields.Boolean(string='Cristales de Laboratorio')
    urgente             = fields.Boolean(string='Urgente')
    incluir_lejos       = fields.Boolean(string='Incluir Cristales Lejos')
    incluir_cerca       = fields.Boolean(string='Incluir Cristales Cerca')
    add_esfera          = fields.Float(string='ADD (Adición)', digits=(4, 2))

    # ── OD Lejos ──────────────────────────────────────────────────────────────
    od_lejos_esferico = fields.Float(string='Esférico',   digits=(4, 2))
    od_lejos_cilindro = fields.Float(string='Cilíndrico', digits=(4, 2))
    od_lejos_eje      = fields.Integer(string='Eje')
    od_lejos_obs      = fields.Char(string='Observación', size=100)

    # ── OI Lejos ──────────────────────────────────────────────────────────────
    oi_lejos_esferico = fields.Float(string='Esférico',   digits=(4, 2))
    oi_lejos_cilindro = fields.Float(string='Cilíndrico', digits=(4, 2))
    oi_lejos_eje      = fields.Integer(string='Eje')
    oi_lejos_obs      = fields.Char(string='Observación', size=100)

    # ── DP Lejos ──────────────────────────────────────────────────────────────
    dp_lejos     = fields.Float(string='DP', digits=(4, 1))
    dp_lejos_obs = fields.Char(string='Observación DP', size=100)

    # ── OD Cerca ──────────────────────────────────────────────────────────────
    od_cerca_esferico = fields.Float(string='Esférico',   digits=(4, 2))
    od_cerca_cilindro = fields.Float(string='Cilíndrico', digits=(4, 2))
    od_cerca_eje      = fields.Integer(string='Eje')
    od_cerca_obs      = fields.Char(string='Observación', size=100)

    # ── OI Cerca ──────────────────────────────────────────────────────────────
    oi_cerca_esferico = fields.Float(string='Esférico',   digits=(4, 2))
    oi_cerca_cilindro = fields.Float(string='Cilíndrico', digits=(4, 2))
    oi_cerca_eje      = fields.Integer(string='Eje')
    oi_cerca_obs      = fields.Char(string='Observación', size=100)

    # ── DP Cerca ──────────────────────────────────────────────────────────────
    dp_cerca     = fields.Float(string='DP', digits=(4, 1))
    dp_cerca_obs = fields.Char(string='Observación DP', size=100)

    # ── Observaciones generales ───────────────────────────────────────────────
    observaciones = fields.Text(string='Observaciones Generales')

    # ── Defaults ─────────────────────────────────────────────────────────────

    def _default_sucursal(self):
        user = self.env.user
        if user.sucursal_default_id:
            return user.sucursal_default_id
        if user.sucursal_ids:
            return user.sucursal_ids[0]
        return self.env['stock.warehouse'].search([], limit=1)

    # ── Computes ──────────────────────────────────────────────────────────────

    @api.depends('paciente_id')
    def _compute_cliente_empresa(self):
        for rec in self:
            rec.cliente_empresa_id = (
                rec.paciente_id.cliente_empresa_id
                if rec.paciente_id else False
            )

    # ── Onchange checkboxes ───────────────────────────────────────────────────

    @api.onchange('incluir_lejos')
    def _onchange_incluir_lejos(self):
        if not self.incluir_lejos:
            self.od_lejos_esferico = 0.0
            self.od_lejos_cilindro = 0.0
            self.od_lejos_eje      = 0
            self.od_lejos_obs      = False
            self.oi_lejos_esferico = 0.0
            self.oi_lejos_cilindro = 0.0
            self.oi_lejos_eje      = 0
            self.oi_lejos_obs      = False
            self.dp_lejos          = 0.0
            self.dp_lejos_obs      = False
            self.add_esfera        = 0.0
            # Si se desmarca Lejos, también se desmarca Cerca
            self.incluir_cerca     = False
            self._onchange_incluir_cerca()

    @api.onchange('incluir_cerca')
    def _onchange_incluir_cerca(self):
        if not self.incluir_cerca:
            self.od_cerca_esferico = 0.0
            self.od_cerca_cilindro = 0.0
            self.od_cerca_eje      = 0
            self.od_cerca_obs      = False
            self.oi_cerca_esferico = 0.0
            self.oi_cerca_cilindro = 0.0
            self.oi_cerca_eje      = 0
            self.oi_cerca_obs      = False
            self.dp_cerca          = 0.0
            self.dp_cerca_obs      = False

    # ── Onchange ADD — fórmula principal ─────────────────────────────────────

    @api.onchange('add_esfera',
                  'od_lejos_esferico', 'od_lejos_cilindro', 'od_lejos_eje',
                  'oi_lejos_esferico', 'oi_lejos_cilindro', 'oi_lejos_eje')
    def _onchange_add_recalcular_cerca(self):
        """
        Si ADD > 0:
          Cerca OD Esférico = Lejos OD Esférico + ADD
          Cerca OI Esférico = Lejos OI Esférico + ADD
          Cerca OD/OI Cilindro y Eje = igual que Lejos
        Si ADD = 0:
          Desmarca Incluir Cerca y limpia campos.
        """
        if self.add_esfera and self.add_esfera > 0:
            self.incluir_cerca      = True
            self.od_cerca_esferico  = round(self.od_lejos_esferico + self.add_esfera, 2)
            self.od_cerca_cilindro  = self.od_lejos_cilindro
            self.od_cerca_eje       = self.od_lejos_eje
            self.oi_cerca_esferico  = round(self.oi_lejos_esferico + self.add_esfera, 2)
            self.oi_cerca_cilindro  = self.oi_lejos_cilindro
            self.oi_cerca_eje       = self.oi_lejos_eje
        elif self.add_esfera == 0 and self.incluir_cerca:
            self.incluir_cerca = False
            self._onchange_incluir_cerca()

    # ── CRUD ─────────────────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('optical.consultation')
                    or 'Nuevo'
                )
        records = super().create(vals_list)
        for rec in records:
            rec._sincronizar_anamnesis()
            rec._sincronizar_receta()
        return records

    def write(self, vals):
        result = super().write(vals)
        campos_anamnesis = {
            'hipertension', 'diabetes', 'alergias', 'usa_lentes', 'obs_anamnesis',
        }
        campos_receta = {
            'laboratorio_externo', 'urgente', 'incluir_lejos', 'incluir_cerca',
            'add_esfera',
            'od_lejos_esferico', 'od_lejos_cilindro', 'od_lejos_eje', 'od_lejos_obs',
            'oi_lejos_esferico', 'oi_lejos_cilindro', 'oi_lejos_eje', 'oi_lejos_obs',
            'dp_lejos', 'dp_lejos_obs',
            'od_cerca_esferico', 'od_cerca_cilindro', 'od_cerca_eje', 'od_cerca_obs',
            'oi_cerca_esferico', 'oi_cerca_cilindro', 'oi_cerca_eje', 'oi_cerca_obs',
            'dp_cerca', 'dp_cerca_obs',
        }
        if campos_anamnesis & set(vals.keys()):
            for rec in self:
                rec._sincronizar_anamnesis()
        if campos_receta & set(vals.keys()):
            for rec in self:
                rec._sincronizar_receta()
        return result

    # ── Helpers ───────────────────────────────────────────────────────────────

    def action_crear_ot(self):
        """Abre el formulario de OT pre-cargado con los datos de esta Consulta."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Nueva Orden de Trabajo',
            'res_model': 'optical.work.order',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_paciente_id':       self.paciente_id.id,
                'default_cliente_empresa_id': self.cliente_empresa_id.id or False,
                'default_receta_id':         self.receta_id.id or False,
                'default_sucursal_id':       self.sucursal_id.id,
                'default_responsable_id':    self.responsable_id.id,
                'default_consulta_id':       self.id,
            },
        }

    def _sincronizar_anamnesis(self):
        vals = {
            'paciente_id':   self.paciente_id.id,
            'sucursal_id':   self.sucursal_id.id,
            'responsable_id': self.responsable_id.id,
            'hipertension':  self.hipertension,
            'diabetes':      self.diabetes,
            'alergias':      self.alergias,
            'usa_lentes':    self.usa_lentes,
            'observacion':   self.obs_anamnesis or '',
        }
        if self.anamnesis_id:
            self.anamnesis_id.write(vals)
        else:
            self.anamnesis_id = self.env['optical.anamnesis'].create(vals)

    def _sincronizar_receta(self):
        vals = {
            'paciente_id':        self.paciente_id.id,
            'responsable_id':     self.responsable_id.id,
            'laboratorio_externo': self.laboratorio_externo,
            'urgente':            self.urgente,
            'incluir_lejos':      self.incluir_lejos,
            'incluir_cerca':      self.incluir_cerca,
            'add_esfera':         self.add_esfera,
            'od_lejos_esferico':  self.od_lejos_esferico,
            'od_lejos_cilindro':  self.od_lejos_cilindro,
            'od_lejos_eje':       self.od_lejos_eje,
            'od_lejos_obs':       self.od_lejos_obs or '',
            'oi_lejos_esferico':  self.oi_lejos_esferico,
            'oi_lejos_cilindro':  self.oi_lejos_cilindro,
            'oi_lejos_eje':       self.oi_lejos_eje,
            'oi_lejos_obs':       self.oi_lejos_obs or '',
            'dp_lejos':           self.dp_lejos,
            'dp_lejos_obs':       self.dp_lejos_obs or '',
            'od_cerca_esferico':  self.od_cerca_esferico,
            'od_cerca_cilindro':  self.od_cerca_cilindro,
            'od_cerca_eje':       self.od_cerca_eje,
            'od_cerca_obs':       self.od_cerca_obs or '',
            'oi_cerca_esferico':  self.oi_cerca_esferico,
            'oi_cerca_cilindro':  self.oi_cerca_cilindro,
            'oi_cerca_eje':       self.oi_cerca_eje,
            'oi_cerca_obs':       self.oi_cerca_obs or '',
            'dp_cerca':           self.dp_cerca,
            'dp_cerca_obs':       self.dp_cerca_obs or '',
            'observaciones':      self.observaciones or '',
        }
        if self.receta_id:
            self.receta_id.write(vals)
        else:
            self.receta_id = self.env['optical.prescription'].create(vals)
