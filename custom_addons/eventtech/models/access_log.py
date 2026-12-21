from odoo import fields, models


class EventtechAccessLog(models.Model):
    """Journal de tous les scans de QR Code (entrée de l'événement ou stand)."""
    _name = 'eventtech.access.log'
    _description = "Journal des accès EventTech"
    _order = 'scan_datetime desc, id desc'

    scan_datetime = fields.Datetime(
        string='Date du scan', default=fields.Datetime.now, required=True)
    registration_id = fields.Many2one(
        'event.registration', string='Inscription', ondelete='set null')
    attendee_name = fields.Char(string='Participant')
    event_id = fields.Many2one('event.event', string='Événement', ondelete='cascade')
    stand_id = fields.Many2one('eventtech.stand', string='Stand', ondelete='set null')
    scan_point = fields.Selection([
        ('entrance', "Entrée de l'événement"),
        ('stand', 'Stand'),
    ], string='Point de scan', default='entrance', required=True)
    result = fields.Selection([
        ('granted', 'Accès autorisé'),
        ('duplicate', 'Déjà enregistré'),
        ('denied', 'Refusé'),
    ], string='Résultat', required=True)
    message = fields.Char(string='Détail')
    user_id = fields.Many2one(
        'res.users', string='Agent', default=lambda self: self.env.user)
