# -*- coding: utf-8 -*-
{
    'name': "Fiche de réparation",
    'summary': "Tickets de réparation pour un atelier : réception, suivi, reçu d'acompte, notification WhatsApp et facturation.",
    'description': """
Fiche de réparation
===================

Gestion des tickets de réparation d'un atelier ou d'un magasin :

* fiche de réception avec client, appareil, IMEI ou numéro de série, panne déclarée, accessoires reçus ;
* suivi par état : reçu, en réparation, prêt, livré ;
* date promise, prix annoncé, acompte reçu et reste à payer ;
* reçu de dépôt imprimable (PDF) avec les conditions de dépôt réglées dans les paramètres ;
* bouton WhatsApp pour prévenir le client que l'appareil est prêt, avec le solde réellement dû ;
* création de la facture client à partir de la fiche, acompte déjà versé enregistré en paiement.

Interface en français. Dépendances : base, web, account.
    """,
    'author': "Bimz Akten",
    'website': "https://github.com/bimzakten/odoo-repair-ticket",
    'category': "Services/Field Service",
    'version': "19.0.1.1.0",
    'license': "LGPL-3",
    'images': ['static/description/cover.png'],
    'depends': ["base", "web", "account"],
    'data': [
        'security/repair_ticket_security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'report/repair_ticket_report.xml',
        'views/repair_ticket_views.xml',
        'views/repair_ticket_menus.xml',
        'views/res_config_settings_views.xml',
    ],
    'demo': [
        'demo/repair_ticket_demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
