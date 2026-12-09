from odoo import http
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

        candidature = request.env['hr.applicant'].sudo().browse(candidature_id)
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