"""
Custom template filters for Nordigen app
"""

from django import template

register = template.Library()

@register.filter
def get_institution_name(institution_id):
    """Get user-friendly name for institution ID"""
    institution_names = {
        'ALIOR_ALBPPLPW': 'Alior Bank',
        'MBANK_RETAIL_BREXPLPW': 'mBank',
        'REVOLUT_REVOLT21': 'Revolut',
        'PKO_BREXPLPW': 'PKO Bank Polski',
        'CITI_HANDLOWY_BREXPLPW': 'Citi Handlowy',
        'INGDSLPL2': 'ING Bank Śląski',
        'PEKAO_PLBREXPLPW': 'Bank Pekao',
        'SANPLPP1': 'Santander Bank Polska'
    }
    return institution_names.get(institution_id, institution_id)