from odoo import models, fields


class EventTechSpeaker(models.Model):
    _name = 'eventtech.speaker'
    _description = 'Intervenant'

    name = fields.Char(string='Nom complet', required=True)
    photo = fields.Image(string='Photo', max_width=256, max_height=256)
    email = fields.Char(string='Email')
    company = fields.Char(string='Entreprise')
    bio = fields.Text(string='Biographie')
    talk_title = fields.Char(string='Titre de l\'intervention')
    event_id = fields.Many2one('event.event', string='Événement', required=True)