{
    'name': 'Stagia - Gestion des stages',
    'version': '1.0',
    'summary': 'Gestion des entreprises partenaires, compétences et conventions de stage',
    'description': """
        Module principal de la plateforme Stagia.tn :
        - Entreprises partenaires
        - Compétences
        - Conventions de stage
        - Score de compatibilité des candidatures
    """,
    'author': 'Groupe 3 - 3 LIG',
    'category': 'Human Resources',
        'depends': ['hr_recruitment', 'website_hr_recruitment', 'base_automation'],
    'data': [
        'security/ir.model.access.csv',
        'report/convention_report.xml',
        'views/stagia_views.xml',
        'views/hr_views.xml',
        'data/automation.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}