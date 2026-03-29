# =====================================================
# CONSTANTES DE COULEURS
# =====================================================
COLORS = {
    'primary': '#4F46E5',
    'primary_light': '#818CF8',
    'secondary': '#10B981',
    'accent': '#F59E0B',
    'danger': '#EF4444',
    'success': '#10B981',
    'warning': '#F59E0B',
    'info': '#3B82F6',
    'dark': '#1F2937',
    'light': '#F9FAFB',
    'white': '#FFFFFF',
    'sidebar_bg': '#1E40AF',
    'sidebar_hover': '#3B82F6',
}


# =====================================================
# DONNÉES FALLBACK (si la BD n'est pas disponible)
# =====================================================
PATIENTS_FALLBACK = [
    {'id': 1, 'nom': 'DUPONT', 'prenom': 'Jean', 'age': 58, 'sexe': 'M', 'cin': 'AB123456', 'telephone': '0612345678'},
    {'id': 2, 'nom': 'MARTIN', 'prenom': 'Sophie', 'age': 45, 'sexe': 'F', 'cin': 'CD789012', 'telephone': '0698765432'},
    {'id': 3, 'nom': 'BERNARD', 'prenom': 'Pierre', 'age': 62, 'sexe': 'M', 'cin': 'EF345678', 'telephone': '0654321098'},
]

SCANNERS_FALLBACK = [
    {'id': 1, 'patient': 'DUPONT Jean', 'type': 'Scanner thoracique', 'date': '2026-01-29', 'status': 'À analyser'},
    {'id': 2, 'patient': 'MARTIN Sophie', 'type': 'IRM cérébrale', 'date': '2026-01-28', 'status': 'Analysé'},
    {'id': 3, 'patient': 'BERNARD Pierre', 'type': 'Radiographie', 'date': '2026-01-29', 'status': 'En cours'},
]


# =====================================================
# FONCTIONS POUR RÉCUPÉRER LES DONNÉES
# =====================================================
def get_patients_data():
    """Récupère les patients depuis la BD, avec fallback sur données simulées."""
    try:
        from conxBD import get_all_patients
        patients = get_all_patients()
        if patients:
            return patients
    except Exception:
        pass
    return PATIENTS_FALLBACK


def get_scanners_data():
    """Récupère les scanners depuis la BD, avec fallback sur données simulées."""
    try:
        from conxBD import get_all_scanners
        scanners = get_all_scanners()
        if scanners:
            return scanners
    except Exception:
        pass
    return SCANNERS_FALLBACK


def get_medecins_data():
    """Récupère les médecins depuis la BD."""
    try:
        from conxBD import get_all_medecins
        return get_all_medecins() or []
    except Exception:
        return []


def get_secretaires_data():
    """Récupère les secrétaires depuis la BD."""
    try:
        from conxBD import get_all_secretaires
        return get_all_secretaires() or []
    except Exception:
        return []


def get_ia_models_data():
    """Récupère les modèles IA depuis la BD."""
    try:
        from conxBD import get_all_ia_models
        return get_all_ia_models() or []
    except Exception:
        return []


# =====================================================
# ALIAS POUR COMPATIBILITÉ
# =====================================================
PATIENTS_DATA = PATIENTS_FALLBACK
EXAMENS_DATA = SCANNERS_FALLBACK

# Fonction alias (l'ancien nom)
def get_examens_data():
    return get_scanners_data()
