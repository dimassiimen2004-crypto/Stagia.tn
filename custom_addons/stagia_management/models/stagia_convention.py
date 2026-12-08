from odoo import models, fields


class StagiaConvention(models.Model):
    _name = 'stagia.convention'
    _description = 'Convention de stage'

    name = fields.Char(string='Référence', required=True, default='Nouvelle convention')
    candidature_id = fields.Many2one('hr.applicant', string='Étudiant (candidature)', required=True)
    job_id = fields.Many2one('hr.job', string='Offre de stage', required=True)
    entreprise_id = fields.Many2one(related='job_id.entreprise_id', string='Entreprise', store=True)
    date_debut = fields.Date(string='Date de début')
    date_fin = fields.Date(string='Date de fin')
    tuteur_entreprise = fields.Char(string='Tuteur entreprise')
    tuteur_academique_id = fields.Many2one('hr.employee', string='Tuteur académique')
    date_envoi = fields.Date(string="Date d'envoi")
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('envoyee', 'Envoyée'),
        ('signee', 'Signée'),
        ('terminee', 'Terminée'),
    ], string='État', default='brouillon')

    def action_envoyer(self):
        self.write({'state': 'envoyee', 'date_envoi': fields.Date.today()})

    def action_signer(self):
        self.write({'state': 'signee'})

    def action_terminer(self):
        self.write({'state': 'terminee'})

    def action_brouillon(self):
        self.write({'state': 'brouillon'})