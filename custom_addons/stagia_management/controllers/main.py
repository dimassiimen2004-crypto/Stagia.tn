from datetime import timedelta

from odoo import fields, http
from odoo.http import request
from odoo.tools import html2plaintext


class StagiaApi(http.Controller):

    def _token_valide(self):
        """Vérifie l'en-tête Authorization: Bearer <jeton>."""
        jeton = request.env['ir.config_parameter'].sudo().get_param('stagia.api_token')
        entete = request.httprequest.headers.get('Authorization', '')
        return bool(jeton) and entete == f'Bearer {jeton}'

    # 1) n8n lit la candidature, l'offre et le CV
    @http.route('/stagia/api/candidature/<int:candidature_id>', type='http',
                auth='public', methods=['GET'], csrf=False)
    def lire_candidature(self, candidature_id, **kw):
        if not self._token_valide():
            return request.make_json_response({'error': 'Non autorisé'}, status=401)

        candidature = request.env['hr.applicant'].sudo().browse(candidature_id)
        if not candidature.exists():
            return request.make_json_response({'error': 'Candidature introuvable'}, status=404)

        cv = request.env['ir.attachment'].sudo().search([
            ('res_model', '=', 'hr.applicant'),
            ('res_id', '=', candidature.id),
            ('mimetype', '=', 'application/pdf'),
        ], order='id desc', limit=1)

        offre = candidature.job_id
        return request.make_json_response({
            'id': candidature.id,
            'nom': candidature.partner_name or '',
            'email': candidature.email_from or '',
            'offre': offre.name or '',
            'type_stage': offre.type_stage or '',
            'duree': offre.duree or '',
            'competences_offre': offre.competence_ids.mapped('name'),
            'description_offre': html2plaintext(offre.description or ''),
            'cv_nom': cv.name or '',
            'cv_base64': cv.datas.decode() if cv else '',
        })

    # 2) n8n écrit le score calculé par Gemini
    @http.route('/stagia/api/candidature/<int:candidature_id>/score', type='http',
                auth='public', methods=['POST'], csrf=False)
    def ecrire_score(self, candidature_id, **kw):
        if not self._token_valide():
            return request.make_json_response({'error': 'Non autorisé'}, status=401)

        candidature = request.env['hr.applicant'].with_user(request.env.ref('base.user_admin')).browse(candidature_id)
        if not candidature.exists():
            return request.make_json_response({'error': 'Candidature introuvable'}, status=404)

        donnees = request.get_json_data() or {}
        try:
            score = max(0, min(100, int(donnees.get('score', 0))))
        except (TypeError, ValueError):
            return request.make_json_response({'error': 'Score invalide'}, status=400)

        candidature.write({
            'score_compatibilite': score,
            'justification_ia': donnees.get('justification', ''),
        })
        return request.make_json_response({'ok': True, 'id': candidature.id, 'score': score})
        # 3) n8n lit les statistiques pour le rapport hebdomadaire
    @http.route('/stagia/api/statistiques', type='http', auth='public',
                methods=['GET'], csrf=False)
    def statistiques(self, jours=7, **kw):
        if not self._token_valide():
            return request.make_json_response({'error': 'Non autorisé'}, status=401)
        try:
            jours = max(1, int(jours))
        except (TypeError, ValueError):
            jours = 7

        env = request.env
        aujourdhui = fields.Date.today()
        debut = fields.Datetime.now() - timedelta(days=jours)

        # Candidatures de la période
        nouvelles = env['hr.applicant'].sudo().search([('create_date', '>=', debut)])
        notees = nouvelles.filtered(lambda c: c.score_compatibilite)
        scores = notees.mapped('score_compatibilite')

        par_offre = {}
        for c in nouvelles:
            nom = c.job_id.name or 'Sans offre'
            par_offre[nom] = par_offre.get(nom, 0) + 1

        meilleurs = sorted(notees, key=lambda c: c.score_compatibilite, reverse=True)[:3]

        # Conventions
        Convention = env['stagia.convention'].sudo()
        etats = dict(Convention._fields['state'].selection)
        conventions_par_etat = {
            libelle: Convention.search_count([('state', '=', code)])
            for code, libelle in etats.items()
        }
        en_attente = Convention.search([('state', '=', 'envoyee')])

        return request.make_json_response({
            'date_rapport': fields.Date.to_string(aujourdhui),
            'periode_jours': jours,
            'offres_publiees': env['hr.job'].sudo().search_count([('is_published', '=', True)]),
            'nouvelles_candidatures': len(nouvelles),
            'score_moyen': round(sum(scores) / len(scores), 1) if scores else None,
            'candidatures_recommandees': len([s for s in scores if s > 70]),
            'candidatures_par_offre': par_offre,
            'meilleurs_candidats': [{
                'nom': c.partner_name or c.display_name,
                'offre': c.job_id.name or '',
                'score': c.score_compatibilite,
            } for c in meilleurs],
            'conventions_par_etat': conventions_par_etat,
            'conventions_en_attente': [{
                'reference': c.name,
                'entreprise': c.entreprise_id.name or '',
                'stagiaire': c.candidature_id.partner_name or c.candidature_id.display_name,
                'envoyee_le': fields.Date.to_string(c.date_envoi) if c.date_envoi else '',
                'jours_attente': (aujourdhui - c.date_envoi).days if c.date_envoi else None,
            } for c in en_attente],
        })