from odoo import fields, models, _


class EventtechCheckinWizard(models.TransientModel):
    """Écran de scan : une douchette USB (ou la saisie manuelle) écrit le jeton puis Entrée."""
    _name = 'eventtech.checkin.wizard'
    _description = "Scanner de QR Code"

    event_id = fields.Many2one('event.event', string='Événement', required=True)
    stand_id = fields.Many2one(
        'eventtech.stand', string='Stand (laisser vide = entrée)',
        domain="[('event_id', '=', event_id)]")
    token = fields.Char(string='QR Code scanné')
    last_result = fields.Selection([
        ('granted', 'Accès autorisé'),
        ('duplicate', 'Déjà enregistré'),
        ('denied', 'Refusé'),
    ], string='Dernier résultat', readonly=True)
    last_message = fields.Char(string='Message', readonly=True)

    def action_scan(self):
        self.ensure_one()
        res = self.env['event.registration'].eventtech_check_in(
            self.token, event_id=self.event_id.id, stand_id=self.stand_id.id)
        message = res['message']
        if res.get('attendee'):
            message = '%s — %s' % (res['attendee'], message)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Scanner de QR Code'),
            'res_model': self._name,
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_event_id': self.event_id.id,
                'default_stand_id': self.stand_id.id,
                'default_last_result': res['result'],
                'default_last_message': message,
            },
        }
