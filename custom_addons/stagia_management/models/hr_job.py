from odoo import models, fields


class HrJob(models.Model):
    _inherit = 'hr.job'

    entreprise_id = fields.Many2one('stagia.entreprise', string='Entreprise partenaire')
    type_stage = fields.Selection([
        ('initiation', "Stage d'initiation"),
        ('ete', "Stage d'été"),
        ('pfe', 'PFE'),
    ], string='Type de stage')
    duree = fields.Char(string='Durée')
    competence_ids = fields.Many2many('stagia.competence', string='Compétences recherchées')