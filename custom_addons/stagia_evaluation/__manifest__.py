{
    'name': 'Stagia - Suivi et évaluation',
    'version': '1.0',
    'summary': 'Suivi des stagiaires et évaluation finale',
    'depends': ['stagia_management'],
    'data': [
    'security/ir.model.access.csv',
    'views/visite_views.xml',
    'views/evaluation_views.xml',
    'report/attestation_report.xml',
    'views/convention_views.xml',
    ],
    
    'application': False,
    'license': 'LGPL-3',
}   