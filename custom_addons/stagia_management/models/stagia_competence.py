from odoo import models, fields


class StagiaCompetence(models.Model):
    _name = 'stagia.competence'
    _description = 'Compétence'

    name = fields.Char(string='Compétence', required=True)