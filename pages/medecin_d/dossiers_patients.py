from nicegui import ui
from conxBD import get_all_patients, get_patient_by_id, add_patient, update_patient, delete_patient
from datetime import datetime


def show_dossiers_patients():
    """Affiche et gère la liste des dossiers patients."""
    patients_table = None
    search_input = None
    
    def refresh_patients_table():
        """Rafraîchit le tableau des patients."""
        if patients_table:
            patients = get_all_patients() or []
            patients_table.rows = patients
            patients_table.update()
    
    def filter_patients():
        """Filtre les patients selon la recherche."""
        search_term = search_input.value.lower() if search_input.value else ''
        all_patients = get_all_patients() or []
        
        if search_term:
            filtered = [
                p for p in all_patients 
                if search_term in p.get('nom', '').lower() 
                or search_term in p.get('prenom', '').lower()
                or search_term in str(p.get('cin', '')).lower()
            ]
        else:
            filtered = all_patients
        
        if patients_table:
            patients_table.rows = filtered
            patients_table.update()
    
    def open_patient_detail(patient_id: int):
        """Ouvre les détails d'un patient."""
        patient = get_patient_by_id(patient_id)
        if not patient:
            ui.notify('Patient introuvable', type='negative')
            return
        
        with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
            ui.label('Détails Patient').classes('text-xl font-bold mb-4')
            
            with ui.column().classes('gap-3'):
                ui.label(f"ID: {patient.get('id_patient', 'N/A')}").classes('text-sm text-gray-600')
                ui.label(f"Nom: {patient.get('nom', 'N/A')}").classes('font-semibold')
                ui.label(f"Prénom: {patient.get('prenom', 'N/A')}").classes('font-semibold')
                ui.label(f"Âge: {patient.get('age', 'N/A')} ans").classes('text-sm')
                ui.label(f"Sexe: {patient.get('sexe', 'N/A')}").classes('text-sm')
                ui.label(f"CIN: {patient.get('cin', 'N/A')}").classes('text-sm text-gray-600')
                ui.label(f"Téléphone: {patient.get('téléphone', 'N/A') or patient.get('telephone', 'N/A')}").classes('text-sm text-gray-600')
            
            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Fermer', on_click=dialog.close).props('flat no-caps')
        
        dialog.open()
    
    # Section Dossiers patients
    with ui.column().classes('flex-1 p-6 gap-4'):
        ui.label('Dossiers Patients').classes('text-2xl font-bold text-gray-800 mb-2')
        
        # Barre de recherche
        with ui.row().classes('gap-2 mb-4 items-center w-full'):
            search_input = ui.input(
                placeholder='Rechercher par nom, prénom ou CIN...',
                on_change=filter_patients
            ).props('outlined dense clearable').classes('flex-1')
            
            ui.button('Actualiser', icon='refresh', on_click=refresh_patients_table).props('flat no-caps').classes('text-blue-600')
        
        # Tableau des patients
        columns = [
            {'name': 'id', 'label': 'ID', 'field': 'id', 'align': 'center', 'sortable': True},
            {'name': 'nom', 'label': 'Nom', 'field': 'nom', 'align': 'left', 'sortable': True},
            {'name': 'prenom', 'label': 'Prénom', 'field': 'prenom', 'align': 'left', 'sortable': True},
            {'name': 'age', 'label': 'Âge', 'field': 'age', 'align': 'center', 'sortable': True},
            {'name': 'sexe', 'label': 'Sexe', 'field': 'sexe', 'align': 'center'},
            {'name': 'cin', 'label': 'CIN', 'field': 'cin', 'align': 'center'},
            {'name': 'telephone', 'label': 'Téléphone', 'field': 'telephone', 'align': 'center'},
        ]
        
        patients_data = get_all_patients() or []
        patients_table = ui.table(
            columns=columns, 
            rows=patients_data,
            row_key='id',
            selection='single'
        ).classes('w-full shadow rounded-lg')
        
        # Boutons d'action
        with ui.row().classes('gap-2 mt-4'):
            def on_view():
                if patients_table.selected:
                    patient = patients_table.selected[0]
                    open_patient_detail(patient['id'])
                else:
                    ui.notify('Sélectionnez un patient', type='warning')
            
            ui.button('Voir détails', icon='visibility', on_click=on_view).props('no-caps outline').classes('text-blue-600')
