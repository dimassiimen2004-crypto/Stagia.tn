from odoo import models, fields


class HrApplicant(models.Model):
    _inherit = 'hr.applicant'

    score_compatibilite = fields.Integer(string='Score de compatibilité (/100)')
    justification_ia = fields.Text(string="Justification de l'IA")