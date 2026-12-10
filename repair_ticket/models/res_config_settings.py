# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    repair_ticket_terms = fields.Html(
        related='company_id.repair_ticket_terms', readonly=False,
        string="Conditions de dépôt")
