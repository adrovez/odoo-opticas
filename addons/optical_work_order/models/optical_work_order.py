from odoo import models, fields, api
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta


class OpticalWorkOrder(models.Model):
    _name = 'optical.work.order'
    _description = 'Orden de Trabajo Óptica'
    _order = 'name desc'
    _rec_name = 'name'

    # ── Identificación ────────────────────────────────────────────────────────
    name = fields.Char(
        string='Número OT',
        required=True, copy=False, readonly=True, default='Nuevo',
    )
    stage_id = fields.Many2one(
        'optical.work.order.stage',
        string='Estado',
        index=True,
        default=lambda self: self._default_stage(),
    )
    fecha = fields.Date(
        string='Fecha', required=True, default=fields.Date.today,
    )
    sucursal_id = fields.Many2one(
        'stock.warehouse', string='Sucursal', required=True, index=True,
        default=lambda self: self._default_sucursal(),
        domain=lambda self: (
            [('id', 'in', self.env.user.sucursal_ids.ids)]
            if self.env.user.sucursal_ids else []
        ),
    )
    responsable_id = fields.Many2one(
        'res.users', string='Responsable',
        default=lambda self: self.env.user,
    )

    # ── Paciente y Empresa ────────────────────────────────────────────────────
    paciente_id = fields.Many2one(
        'res.partner', string='Paciente', required=True, index=True,
        domain=[('es_paciente', '=', True)],
    )
    cliente_empresa_id = fields.Many2one(
        'res.partner', string='ClienteEmpresa', index=True,
        domain=[('es_cliente_empresa', '=', True)],
    )
    receta_id = fields.Many2one(
        'optical.prescription', string='Receta Óptica',
        domain="[('paciente_id', '=', paciente_id)]",
    )
    consulta_id = fields.Many2one(
        'optical.consultation', string='Consulta de Origen',
        domain="[('paciente_id', '=', paciente_id)]",
        ondelete='set null',
    )

    # ── Líneas de productos ───────────────────────────────────────────────────
    line_ids = fields.One2many(
        'optical.work.order.line', 'ot_id', string='Detalle',
    )

    # ── Totales ───────────────────────────────────────────────────────────────
    total = fields.Float(
        string='Total', compute='_compute_total', store=True, digits=(12, 0),
    )
    abono = fields.Float(
        string='Abono / Pago Inicial', digits=(12, 0), default=0.0,
    )
    saldo = fields.Float(
        string='Saldo', compute='_compute_saldo', store=True, digits=(12, 0),
    )

    # ── Pago ──────────────────────────────────────────────────────────────────
    forma_pago_id = fields.Many2one(
        'account.journal', string='Forma de Pago',
    )
    es_cuotas = fields.Boolean(
        string='Pago en Cuotas', default=False,
    )
    num_cuotas = fields.Integer(
        string='Número de Cuotas', default=1,
    )
    cuota_ids = fields.One2many(
        'optical.work.order.cuota', 'ot_id', string='Cuotas',
    )

    # ── Historial ─────────────────────────────────────────────────────────────
    log_ids = fields.One2many(
        'optical.work.order.log', 'ot_id', string='Historial',
    )

    # ── Observaciones ─────────────────────────────────────────────────────────
    observaciones = fields.Text(string='Observaciones')

    # ── Defaults y computes ───────────────────────────────────────────────────

    def _default_stage(self):
        return self.env['optical.work.order.stage'].search(
            [], order='sequence asc', limit=1
        )

    def _default_sucursal(self):
        user = self.env.user
        if hasattr(user, 'sucursal_default_id') and user.sucursal_default_id:
            return user.sucursal_default_id
        if hasattr(user, 'sucursal_ids') and user.sucursal_ids:
            return user.sucursal_ids[0]
        return self.env['stock.warehouse'].search([], limit=1)

    @api.depends('line_ids.subtotal')
    def _compute_total(self):
        for ot in self:
            ot.total = sum(ot.line_ids.mapped('subtotal'))

    @api.depends('total', 'abono')
    def _compute_saldo(self):
        for ot in self:
            ot.saldo = ot.total - ot.abono

    @api.onchange('paciente_id')
    def _onchange_paciente(self):
        """Auto-completa ClienteEmpresa y selecciona la última Receta del Paciente."""
        if not self.paciente_id:
            self.cliente_empresa_id = False
            self.receta_id = False
            self.consulta_id = False
            return

        # Auto-completar ClienteEmpresa
        if self.paciente_id.cliente_empresa_id:
            self.cliente_empresa_id = self.paciente_id.cliente_empresa_id

        # Auto-seleccionar la última Receta Óptica del Paciente
        ultima_receta = self.env['optical.prescription'].search(
            [('paciente_id', '=', self.paciente_id.id)],
            order='fecha desc', limit=1
        )
        if ultima_receta:
            self.receta_id = ultima_receta
        else:
            self.receta_id = False
            return {
                'warning': {
                    'title': 'Sin Receta Óptica',
                    'message': (
                        f'El paciente {self.paciente_id.name} no tiene '
                        f'Recetas Ópticas registradas.\n\n'
                        f'Debe crear una Consulta primero para generar una Receta '
                        f'antes de crear la Orden de Trabajo.'
                    ),
                }
            }

    # ── CRUD ──────────────────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'optical.work.order'
                ) or 'Nuevo'
        records = super().create(vals_list)
        for rec in records:
            rec._log_cambio_estado(rec.stage_id, 'OT creada')
        return records

    def write(self, vals):
        old_stages = {rec.id: rec.stage_id for rec in self}
        result = super().write(vals)
        if 'stage_id' in vals:
            for rec in self:
                if old_stages[rec.id] != rec.stage_id:
                    rec._log_cambio_estado(rec.stage_id)
        return result

    # ── Acciones ──────────────────────────────────────────────────────────────

    def action_generar_cuotas(self):
        """Genera o regenera el listado de cuotas."""
        self.ensure_one()
        if not self.es_cuotas or self.num_cuotas < 1:
            raise ValidationError(
                'Debe activar "Pago en Cuotas" e ingresar al menos 1 cuota.'
            )
        if self.saldo <= 0:
            raise ValidationError(
                'El saldo debe ser mayor a cero para generar cuotas.'
            )
        self._generar_cuotas()

    def _generar_cuotas(self):
        """Elimina cuotas existentes y recrea según saldo y num_cuotas."""
        self.cuota_ids.unlink()
        monto_cuota = round(self.saldo / self.num_cuotas, 0)
        fecha_base = self.fecha or fields.Date.today()
        cuotas = []
        for i in range(1, self.num_cuotas + 1):
            fecha_vcto = fecha_base + relativedelta(months=i)
            cuotas.append({
                'ot_id':             self.id,
                'numero':            i,
                'fecha_vencimiento': fecha_vcto,
                'monto':             monto_cuota,
            })
        self.env['optical.work.order.cuota'].create(cuotas)

    def _log_cambio_estado(self, stage, observacion=''):
        self.env['optical.work.order.log'].create({
            'ot_id':         self.id,
            'stage_id':      stage.id if stage else False,
            'responsable_id': self.env.user.id,
            'observacion':   observacion,
        })
