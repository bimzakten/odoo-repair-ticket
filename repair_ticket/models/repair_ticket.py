# -*- coding: utf-8 -*-
import re
from urllib.parse import quote

from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError
from odoo.tools.misc import formatLang


class RepairTicket(models.Model):
    _name = 'repair.ticket'
    _description = "Fiche de réparation"
    _order = 'date_received desc, id desc'
    _rec_name = 'name'

    name = fields.Char(
        string="Référence", default='/', copy=False, readonly=True, index=True,
        help="Numéro du ticket, attribué automatiquement à la création.")
    partner_id = fields.Many2one(
        'res.partner', string="Client", required=True, index=True,
        help="Client qui dépose l'appareil.")
    partner_phone = fields.Char(
        string="Téléphone", related='partner_id.phone', readonly=False,
        help="Numéro utilisé pour le message WhatsApp.")
    device_brand = fields.Char(string="Marque", required=True)
    device_model = fields.Char(string="Modèle")
    serial_number = fields.Char(
        string="IMEI / N° de série",
        help="IMEI du téléphone ou numéro de série de l'appareil.")
    reported_fault = fields.Text(string="Panne signalée", required=True)
    accessories = fields.Text(
        string="Accessoires reçus",
        help="Exemple : chargeur, coque, carte SIM, carte mémoire.")
    state = fields.Selection(
        selection=[
            ('received', "Reçu"),
            ('in_repair', "En réparation"),
            ('ready', "Prêt"),
            ('delivered', "Livré"),
        ],
        string="État", default='received', required=True, index=True, copy=False)
    date_received = fields.Date(
        string="Date de réception", default=fields.Date.context_today, required=True)
    date_promised = fields.Date(string="Date promise")
    date_delivered = fields.Date(string="Date de livraison", readonly=True, copy=False)
    price_quoted = fields.Monetary(
        string="Prix annoncé", currency_field='currency_id',
        help="Montant annoncé au client pour la réparation.")
    deposit_amount = fields.Monetary(
        string="Acompte reçu", currency_field='currency_id',
        help="Somme versée au dépôt, déduite du prix final.")
    amount_due = fields.Monetary(
        string="Reste à payer", currency_field='currency_id',
        compute='_compute_amount_due',
        help="Prix annoncé moins l'acompte reçu.")
    currency_id = fields.Many2one(
        'res.currency', string="Devise", required=True,
        default=lambda self: self.env.company.currency_id)
    company_id = fields.Many2one(
        'res.company', string="Société", required=True, index=True,
        default=lambda self: self.env.company)
    user_id = fields.Many2one(
        'res.users', string="Technicien", default=lambda self: self.env.user,
        help="Personne qui suit la réparation.")
    invoice_id = fields.Many2one(
        'account.move', string="Facture", readonly=True, copy=False, index='btree_not_null',
        check_company=True)
    invoice_state = fields.Selection(
        related='invoice_id.state', string="État de la facture")
    is_late = fields.Boolean(
        string="En retard", compute='_compute_is_late',
        help="La date promise est dépassée et l'appareil n'est pas livré.")
    note = fields.Text(string="Notes internes")

    @api.depends('price_quoted', 'deposit_amount')
    def _compute_amount_due(self):
        for ticket in self:
            ticket.amount_due = ticket.price_quoted - ticket.deposit_amount

    @api.depends('date_promised', 'state')
    def _compute_is_late(self):
        today = fields.Date.context_today(self)
        for ticket in self:
            ticket.is_late = bool(
                ticket.date_promised
                and ticket.state != 'delivered'
                and ticket.date_promised < today
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('repair.ticket') or '/'
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('state') == 'delivered':
            vals = dict(vals)
            vals.setdefault('date_delivered', fields.Date.context_today(self))
        return super().write(vals)

    def _invoice_line_label(self):
        self.ensure_one()
        device = ' '.join(part for part in (self.device_brand, self.device_model) if part)
        fault = (self.reported_fault or '').strip().splitlines()
        fault = fault[0] if fault else ''
        if len(fault) > 80:
            fault = fault[:77] + '...'
        label = "Réparation %s" % (device or self.name,)
        if self.serial_number:
            label += " - %s" % self.serial_number
        if fault:
            label += " (%s)" % fault
        return label

    def _format_amount(self, amount):
        self.ensure_one()
        return formatLang(self.env, amount, currency_obj=self.currency_id)

    def _ready_message(self):
        self.ensure_one()
        device = ' '.join(part for part in (self.device_brand, self.device_model) if part)
        message = "Bonjour %s, votre %s est prêt à être retiré." % (
            self.partner_id.name or '', device or 'appareil')
        message += " Ticket %s." % self.name
        if self.price_quoted and self.amount_due <= 0:
            message += " La réparation est déjà réglée."
        elif self.deposit_amount:
            message += " Solde à régler : %s, acompte de %s déjà versé." % (
                self._format_amount(self.amount_due), self._format_amount(self.deposit_amount))
        elif self.price_quoted:
            message += " Montant à régler : %s." % self._format_amount(self.price_quoted)
        if self.accessories:
            message += " Pensez à reprendre les accessoires déposés avec l'appareil."
        company = self.company_id or self.env.company
        message += " %s" % company.name
        if company.phone:
            message += " - %s" % company.phone
        return message

    def _whatsapp_number(self):
        """Return the customer phone number in international format, digits only."""
        self.ensure_one()
        raw = (self.partner_phone or self.partner_id.phone or '').strip()
        digits = re.sub(r'\D', '', raw)
        if not digits:
            return ''
        if digits.startswith('00'):
            digits = digits[2:]
        elif digits.startswith('0'):
            country = self.partner_id.country_id or self.company_id.country_id
            code = country.phone_code if country else 0
            if not code:
                return ''
            digits = '%s%s' % (code, digits[1:])
        if digits.startswith('0'):
            return ''
        return digits

    def action_print_receipt(self):
        self.ensure_one()
        return self.env.ref('repair_ticket.action_report_repair_ticket_receipt').report_action(self)

    def action_notify_ready(self):
        """Open WhatsApp with a pre-filled 'your device is ready' message."""
        self.ensure_one()
        number = self._whatsapp_number()
        if not number:
            raise UserError(
                "Aucun numéro de téléphone exploitable pour ce client.\n"
                "Renseignez son téléphone au format international (par exemple +212 6 12 34 56 78) "
                "et vérifiez son pays, puis réessayez.")
        return {
            'type': 'ir.actions.act_url',
            'url': 'https://wa.me/%s?text=%s' % (number, quote(self._ready_message())),
            'target': 'new',
        }

    def action_create_invoice(self):
        """Create (or reuse) the invoice and register the deposit already received."""
        self.ensure_one()
        if self.invoice_id:
            return self.action_view_invoice()
        if not self.price_quoted:
            raise UserError(
                "Renseignez d'abord le prix annoncé : la facture se crée à partir de ce montant.")
        if self.deposit_amount > self.price_quoted:
            raise UserError(
                "L'acompte reçu dépasse le prix annoncé.\n"
                "Corrigez l'un des deux montants avant de créer la facture.")
        try:
            self.env['account.move'].check_access('create')
        except AccessError:
            raise UserError(
                "Vous n'avez pas les droits de facturation.\n"
                "Activez le groupe Facturation pour cet utilisateur, puis réessayez.")
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner_id.id,
            'invoice_date': fields.Date.context_today(self),
            'ref': self.name,
            'invoice_line_ids': [(0, 0, {
                'name': self._invoice_line_label(),
                'quantity': 1.0,
                'price_unit': self.price_quoted,
            })],
        })
        self.invoice_id = invoice.id
        invoice.action_post()
        if self.deposit_amount:
            self._register_deposit_payment(invoice)
        return self.action_view_invoice()

    def _register_deposit_payment(self, invoice):
        """Register the deposit already received as a payment on the invoice."""
        self.ensure_one()
        wizard = self.env['account.payment.register'].with_context(
            active_model='account.move',
            active_ids=invoice.ids,
        ).create({
            'amount': self.deposit_amount,
            'payment_date': fields.Date.context_today(self),
            'communication': "Acompte %s" % self.name,
        })
        wizard._create_payments()

    def action_view_invoice(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('account.action_move_out_invoice_type')
        action.update({
            'res_id': self.invoice_id.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
        })
        return action
