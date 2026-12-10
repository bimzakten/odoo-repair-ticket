# Fiche de réparation (Odoo)

Module Odoo pour les ateliers et magasins qui réparent des appareils électroniques :
téléphones, ordinateurs, consoles, petit électroménager.

Le module ajoute une fiche de réparation par appareil déposé, avec le suivi complet
depuis la réception jusqu'à la facture.

## Fonctionnalités

- **Fiche de réception** : client, marque, modèle, IMEI ou numéro de série, panne signalée,
  accessoires reçus, notes internes.
- **Suivi par état** : reçu, en réparation, prêt, livré, avec date promise et alerte
  automatique sur les fiches en retard.
- **Montants** : prix annoncé, acompte reçu, reste à payer calculé.
- **Reçu de dépôt PDF** : reçu imprimable avec les conditions de dépôt et les zones de signature.
- **Notification WhatsApp** : un bouton ouvre WhatsApp avec un message pré-rempli
  (« votre appareil est prêt ») adressé au numéro du client.
- **Facturation** : un bouton crée la facture client à partir du prix annoncé,
  en réutilisant le module Facturation d'Odoo, puis ouvre la facture.
- **Vues liste, formulaire et recherche** : filtres par état, fiches en retard,
  fiches du jour, regroupement par état, client, marque ou technicien.
- **Droits d'accès prêts à l'emploi** : tous les utilisateurs internes peuvent créer et
  suivre les fiches ; seul l'administrateur peut les supprimer. Aucune configuration.

## Versions

| Branche | Série Odoo |
|---------|------------|
| `20.0`  | Odoo 20.0  |
| `19.0`  | Odoo 19.0  |

Dépendances : `base`, `web`, `account`. Licence : LGPL-3.

## Installation

1. Copier le dossier `repair_ticket` dans votre dossier d'addons.
2. Mettre à jour la liste des modules (mode développeur, Applications > Mettre à jour la liste).
3. Installer « Fiche de réparation ».

Le module s'installe sur une base Odoo standard, y compris une base sans comptabilité
configurée : le bouton de facturation demande simplement le groupe Facturation.

## Point important : Odoo Online

Une base **Odoo Online** (l'offre hébergée par Odoo, `*.odoo.com`) n'accepte pas les
modules qui contiennent du code Python. La documentation Odoo l'indique explicitement :
« Odoo Online is incompatible with custom modules or modules from the Odoo Apps Store »
(https://www.odoo.com/documentation/20.0/administration/odoo_online.html).

Ce module contient du Python (création de facture, message WhatsApp, calculs) : il
s'installe donc sur Odoo.sh, sur un serveur Odoo classique, ou en local, mais pas sur
Odoo Online.

## Utilisation

1. Réparations > Fiches de réparation > Créer.
2. Choisir le client (créé à la volée si besoin), saisir l'appareil et la panne.
3. Imprimer le reçu de dépôt et le remettre au client.
4. Faire avancer l'état au fil de la réparation.
5. Quand l'appareil est prêt, cliquer sur « Prévenir par WhatsApp » : le message part
   depuis votre propre WhatsApp, vous gardez la main sur l'envoi.
6. « Créer la facture » génère la facture client à partir du prix annoncé.

## Auteur

Bimz Akten - https://github.com/bimzakten
