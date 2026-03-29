from nicegui import ui
from conxBD import get_rendez_vous_today
from datetime import datetime


def show_dashboard():
    """Affiche le tableau de bord du médecin."""
    
    with ui.column().classes('flex-1 p-6 gap-6'):
        ui.label('Tableau de Bord').classes('text-3xl font-bold text-gray-800 mb-4')
        
        # Debug
        ui.label('Dashboard loaded').classes('text-red-500')
        
        # Rendez-vous du jour
        ui.label('Rendez-vous du Jour').classes('text-2xl font-semibold text-gray-700 mb-2')
        
        rendez_vous = get_rendez_vous_today() or []
        print(f"Rendez-vous du jour: {rendez_vous}")
        
        if not rendez_vous:
            ui.label('Aucun rendez-vous prévu pour aujourd\'hui.').classes('text-gray-500 italic')
        else:
            with ui.grid(columns=3).classes('gap-4'):
                for rdv in rendez_vous:
                    with ui.card().classes('p-4 shadow-md rounded-lg'):
                        ui.label(f"{rdv['nom']} {rdv['prenom']}").classes('text-lg font-semibold text-blue-600')
                        ui.label(f"Heure: {rdv['heure_rdv']}").classes('text-sm text-gray-600')
                        ui.label(f"Motif: {rdv.get('motif', 'N/A')}").classes('text-sm text-gray-600')
