from odoo import models, fields


class EventTechSponsor(models.Model):
    _name = 'eventtech.sponsor'
    _description = 'Sponsor'

    name = fields.Char(string='Nom', required=True)
    logo = fields.Image(string='Logo', max_width=256, max_height=256)
    website = fields.Char(string='Site web')
    email = fields.Char(string='Email')
    level = fields.Selection([
        ('gold', 'Or'),
        ('silver', 'Argent'),
        ('bronze', 'Bronze'),
    ], string='Niveau', default='bronze', required=True)
    amount = fields.Float(string='Montant')
    event_id = fields.Many2one('event.event', string='Événement', required=True)