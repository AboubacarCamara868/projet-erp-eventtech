import secrets

from odoo import api, fields, models, _


class EventRegistration(models.Model):
    """Ajoute à chaque inscription un jeton QR + la logique de contrôle d'accès."""
    _inherit = 'event.registration'

    eventtech_qr_token = fields.Char(
        string='Jeton QR Code', copy=False, readonly=True, index=True,
        default=lambda self: secrets.token_urlsafe(16))
    eventtech_qr_html = fields.Html(
        string='QR Code', compute='_compute_eventtech_qr_html', sanitize=False)
    eventtech_checkin_date = fields.Datetime(
        string="Date d'entrée", copy=False, readonly=True)

    @api.depends('eventtech_qr_token')
    def _compute_eventtech_qr_html(self):
        for reg in self:
            token = reg._eventtech_ensure_token()
            reg.eventtech_qr_html = (
                '<img style="width:180px;height:180px" '
                'src="/report/barcode/?barcode_type=QR&amp;value=%s&amp;width=300&amp;height=300"/>'
                % token) if token else False

    def _eventtech_ensure_token(self):
        """Les inscriptions créées avant l'installation du module n'ont pas de jeton."""
        self.ensure_one()
        if not self.eventtech_qr_token and self.id:
            self.sudo().eventtech_qr_token = secrets.token_urlsafe(16)
        return self.eventtech_qr_token

    # ------------------------------------------------------------------
    # Contrôle d'accès – appelable depuis l'interface, XML-RPC ou n8n
    # ------------------------------------------------------------------
    @api.model
    def eventtech_check_in(self, token, event_id=False, stand_id=False):
        """Valide un QR Code scanné.

        :param token: valeur lue dans le QR Code (jeton eventtech, ou code-barre natif Odoo)
        :param event_id: (optionnel) id de l'événement contrôlé
        :param stand_id: (optionnel) id du stand -> simple enregistrement de visite
        :return: dict {'result': granted|duplicate|denied, 'message': str, 'attendee': str, ...}
        """
        token = (token or '').strip()
        domain = [('eventtech_qr_token', '=', token)]
        # jeton d'Aminata (qr_token), code-barre natif d'Odoo (barcode) si présents
        for fname in ('qr_token', 'barcode'):
            if fname in self._fields:
                domain = ['|', (fname, '=', token)] + domain
        reg = self.sudo().search(domain, limit=1) if token else self.browse()

        stand = self.env['eventtech.stand'].browse(stand_id) if stand_id else self.env['eventtech.stand']
        scan_point = 'stand' if stand else 'entrance'

        if not reg:
            return self._eventtech_log(reg, event_id, stand, scan_point, 'denied',
                                       _("QR Code inconnu ou invalide."))
        if event_id and reg.event_id.id != event_id:
            return self._eventtech_log(reg, event_id, stand, scan_point, 'denied',
                                       _("Cette inscription concerne un autre événement : %s.",
                                         reg.event_id.name))
        if reg.state in ('cancel', 'draft'):
            return self._eventtech_log(reg, event_id, stand, scan_point, 'denied',
                                       _("Inscription annulée ou non confirmée."))

        if stand:  # contrôle à un stand : le participant doit être entré dans l'événement
            if reg.state != 'done':
                return self._eventtech_log(reg, event_id, stand, scan_point, 'denied',
                                           _("Le participant n'a pas encore passé l'entrée."))
            return self._eventtech_log(reg, event_id, stand, scan_point, 'granted',
                                       _("Visite enregistrée au stand %s.", stand.name))

        if reg.state == 'done':
            return self._eventtech_log(
                reg, event_id, stand, scan_point, 'duplicate',
                _("Déjà enregistré à l'entrée (%s).",
                  fields.Datetime.to_string(reg.eventtech_checkin_date) if reg.eventtech_checkin_date else '—'))

        reg.write({'state': 'done', 'eventtech_checkin_date': fields.Datetime.now()})
        return self._eventtech_log(reg, event_id, stand, scan_point, 'granted',
                                   _("Bienvenue ! Accès autorisé."))

    @api.model
    def _eventtech_log(self, reg, event_id, stand, scan_point, result, message):
        self.env['eventtech.access.log'].sudo().create({
            'registration_id': reg.id or False,
            'attendee_name': reg.name if reg else False,
            'event_id': reg.event_id.id if reg else (event_id or False),
            'stand_id': stand.id or False,
            'scan_point': scan_point,
            'result': result,
            'message': message,
            'user_id': self.env.user.id,
        })
        return {
            'result': result,
            'message': message,
            'attendee': reg.name if reg else False,
            'event': reg.event_id.name if reg else False,
            'ticket': reg.event_ticket_id.name if reg and reg.event_ticket_id else False,
        }
