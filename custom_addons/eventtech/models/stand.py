from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EventtechStand(models.Model):
    """Stand d'exposition rattaché à un événement (partie Chérif)."""
    _name = 'eventtech.stand'
    _description = 'Stand EventTech'
    _inherit = ['mail.thread']
    _order = 'event_id, code'

    name = fields.Char(string='Nom du stand', required=True, tracking=True)
    code = fields.Char(string='Numéro / Code', required=True, copy=False, tracking=True)
    event_id = fields.Many2one(
        'event.event', string='Événement', required=True,
        ondelete='cascade', tracking=True)
    zone = fields.Selection([
        ('hall_a', 'Hall A'),
        ('hall_b', 'Hall B'),
        ('outdoor', 'Extérieur'),
        ('vip', 'Espace VIP'),
    ], string='Zone', default='hall_a')
    surface = fields.Float(string='Surface (m²)')
    price = fields.Monetary(string='Prix de location', currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    exhibitor_id = fields.Many2one(
        'res.partner', string='Exposant', tracking=True)
    contact_phone = fields.Char(related='exhibitor_id.phone', string='Téléphone')
    contact_email = fields.Char(related='exhibitor_id.email', string='Email')
    description = fields.Text(string='Description / équipements')
    state = fields.Selection([
        ('available', 'Disponible'),
        ('reserved', 'Réservé'),
        ('confirmed', 'Confirmé'),
        ('cancelled', 'Annulé'),
    ], string='Statut', default='available', required=True, tracking=True)
    access_log_ids = fields.One2many(
        'eventtech.access.log', 'stand_id', string='Visites')
    visit_count = fields.Integer(
        string='Visites', compute='_compute_visit_count')

    @api.depends('access_log_ids.result')
    def _compute_visit_count(self):
        data = self.env['eventtech.access.log']._read_group(
            [('stand_id', 'in', self.ids), ('result', '=', 'granted')],
            groupby=['stand_id'], aggregates=['__count'])
        counts = {stand.id: count for stand, count in data}
        for stand in self:
            stand.visit_count = counts.get(stand.id, 0)

    @api.constrains('code', 'event_id')
    def _check_code_unique(self):
        for stand in self:
            duplicate = self.search_count([
                ('id', '!=', stand.id),
                ('event_id', '=', stand.event_id.id),
                ('code', '=', stand.code),
            ])
            if duplicate:
                raise ValidationError(_(
                    "Le code de stand « %(code)s » existe déjà pour cet événement.",
                    code=stand.code))

    @api.constrains('surface', 'price')
    def _check_positive(self):
        for stand in self:
            if stand.surface < 0 or stand.price < 0:
                raise ValidationError(_("La surface et le prix doivent être positifs."))

    def action_reserve(self):
        for stand in self:
            if not stand.exhibitor_id:
                raise ValidationError(_("Choisissez un exposant avant de réserver le stand."))
        self.write({'state': 'reserved'})

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset(self):
        self.write({'state': 'available'})

    def action_view_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Visites du stand'),
            'res_model': 'eventtech.access.log',
            'view_mode': 'list,form',
            'domain': [('stand_id', '=', self.id)],
        }
