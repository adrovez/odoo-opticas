{
    'name': 'Optical Clinical',
    'version': '17.0.1.0.0',
    'summary': 'Módulo clínico para ópticas — Anamnesis, Receta y Consulta',
    'author': 'Enfocados',
    'category': 'Healthcare',
    'depends': [
        'base',
        'contacts',
        'stock',
        'l10n_cl',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/optical_clinical_views.xml',
        'views/optical_clinical_menus.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}