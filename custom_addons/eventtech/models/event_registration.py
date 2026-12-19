from odoo import fields, models


class EventRegistration(models.Model):
    _inherit = 'event.registration'

    badge_sent = fields.Boolean(string="Badge envoyé", default=False, copy=False)
    qr_token = fields.Char(string="Jeton QR Code", copy=False)