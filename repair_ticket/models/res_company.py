# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    repair_ticket_terms = fields.Html(
        string="Conditions de dépôt",
        help="Texte imprimé au bas du reçu de dépôt de la fiche de réparation. "
             "Laisser vide pour n'imprimer aucune condition.")
