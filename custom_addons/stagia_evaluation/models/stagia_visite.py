from odoo import models, fields


class StagiaVisite(models.Model):
    _name = 'stagia.visite'
    _description = 'Visite de suivi'
    _order = 'date_visite desc'

    convention_id = fields.Many2one(
        'stagia.convention', string='Convention',
        required=True, ondelete='cascade')
    stagiaire = fields.Many2one(
        related='convention_id.candidature_id',
        string='Stagiaire', readonly=True)
    entreprise_id = fields.Many2one(
        related='convention_id.entreprise_id',
        string='Entreprise', readonly=True)
    date_visite = fields.Date(
        string='Date de visite', required=True,
        default=fields.Date.context_today)
    tuteur_academique_id = fields.Many2one(
        'hr.employee', string='Tuteur académique')
    type_visite = fields.Selection([
        ('presentiel', 'Présentiel'),
        ('en_ligne', 'En ligne'),
        ('telephone', 'Téléphone'),
    ], string='Type de visite')
    compte_rendu = fields.Text(string='Compte rendu')