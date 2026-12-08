from odoo import models, fields


class StagiaEntreprise(models.Model):
    _name = 'stagia.entreprise'
    _description = 'Entreprise partenaire'

    name = fields.Char(string='Nom', required=True)
    secteur = fields.Selection([
        ('informatique', 'Informatique'),
        ('finance', 'Finance / Banque'),
        ('marketing', 'Marketing / Communication'),
        ('industrie', 'Industrie'),
        ('commerce', 'Commerce'),
        ('autre', 'Autre'),
    ], string="Secteur d'activité")
    contact = fields.Char(string='Personne de contact')
    email = fields.Char(string='Email')
    telephone = fields.Char(string='Téléphone')
    ville = fields.Char(string='Ville')
    convention_cadre = fields.Boolean(string='Convention-cadre signée')
    offre_ids = fields.One2many('hr.job', 'entreprise_id', string='Offres de stage')