from odoo import models, fields, api


class StagiaConvention(models.Model):
    _inherit = 'stagia.convention'

    visite_ids = fields.One2many(
        'stagia.visite', 'convention_id', string='Visites')
    evaluation_ids = fields.One2many(
        'stagia.evaluation', 'convention_id', string='Évaluation')
    note_finale = fields.Float(
        string='Note finale', compute='_compute_note_finale')

    @api.depends('evaluation_ids.note_finale')
    def _compute_note_finale(self):
        for rec in self:
            rec.note_finale = rec.evaluation_ids[:1].note_finale