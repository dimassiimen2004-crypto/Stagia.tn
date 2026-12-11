from odoo import models, fields, api
from odoo.exceptions import ValidationError


class StagiaEvaluation(models.Model):
    _name = 'stagia.evaluation'
    _description = 'Évaluation finale du stagiaire'

    _convention_unique = models.Constraint(
        'UNIQUE(convention_id)',
        'Une seule évaluation est autorisée par convention.',
    )

    convention_id = fields.Many2one(
        'stagia.convention', string='Convention',
        required=True, ondelete='cascade')
    stagiaire = fields.Many2one(
        related='convention_id.candidature_id',
        string='Stagiaire', readonly=True)
    date_evaluation = fields.Date(
        string="Date d'évaluation", default=fields.Date.context_today)

    note_technique = fields.Float(string='Note technique (/20)')
    note_autonomie = fields.Float(string='Note autonomie (/20)')
    note_communication = fields.Float(string='Note communication (/20)')
    note_comportement = fields.Float(string='Note comportement (/20)')

    note_finale = fields.Float(
        string='Note finale (/20)', compute='_compute_note_finale', store=True)
    mention = fields.Selection([
        ('insuffisant', 'Insuffisant'),
        ('passable', 'Passable'),
        ('assez_bien', 'Assez bien'),
        ('bien', 'Bien'),
        ('tres_bien', 'Très bien'),
    ], string='Mention', compute='_compute_mention', store=True)

    appreciation = fields.Text(string='Appréciation du tuteur')
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('validee', 'Validée'),
    ], string='État', default='brouillon')

    @api.depends('note_technique', 'note_autonomie',
                 'note_communication', 'note_comportement')
    def _compute_note_finale(self):
        for rec in self:
            rec.note_finale = (
                rec.note_technique + rec.note_autonomie
                + rec.note_communication + rec.note_comportement
            ) / 4.0

    @api.depends('note_finale')
    def _compute_mention(self):
        for rec in self:
            n = rec.note_finale
            if n < 10:
                rec.mention = 'insuffisant'
            elif n < 12:
                rec.mention = 'passable'
            elif n < 14:
                rec.mention = 'assez_bien'
            elif n < 16:
                rec.mention = 'bien'
            else:
                rec.mention = 'tres_bien'

    @api.constrains('note_technique', 'note_autonomie',
                    'note_communication', 'note_comportement')
    def _check_notes(self):
        for rec in self:
            for note in (rec.note_technique, rec.note_autonomie,
                         rec.note_communication, rec.note_comportement):
                if note < 0 or note > 20:
                    raise ValidationError("Chaque note doit être comprise entre 0 et 20.")

    def action_valider(self):
        for rec in self:
            rec.state = 'validee'
            rec.convention_id.action_terminer()