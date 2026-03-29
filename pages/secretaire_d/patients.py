from nicegui import ui
from conxBD import get_all_patients, add_patient, delete_patient, update_patient, get_patient_by_id

def render_patients():
    state = {'table': None, 'search': None}

    def refresh_patients_table():
        if state['table']:
            state['table'].rows = get_all_patients() or []
            state['table'].update()

    def filter_patients():
        search_term = state['search'].value.lower() if state['search'].value else ''
        all_patients = get_all_patients() or []
        filtered = [
            p for p in all_patients
            if search_term in p.get('nom', '').lower()
            or search_term in p.get('prenom', '').lower()
            or search_term in str(p.get('cin', '')).lower()
        ] if search_term else all_patients
        if state['table']:
            state['table'].rows = filtered
            state['table'].update()

    def open_add_patient_dialog():
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Nouveau Patient').classes('text-xl font-bold mb-4')
            nom_input = ui.input(label='Nom *', placeholder='Ex: DUPONT').props('outlined dense').classes('w-full')
            prenom_input = ui.input(label='Prénom *', placeholder='Ex: Jean').props('outlined dense').classes('w-full')
            age_input = ui.number(label='Âge', value=30, min=0, max=150).props('outlined dense').classes('w-full')
            sexe_input = ui.select(label='Sexe', options=['M', 'F'], value='M').props('outlined dense').classes('w-full')
            cin_input = ui.input(label='CIN', placeholder='Ex: AB123456').props('outlined dense').classes('w-full')
            tel_input = ui.input(label='Téléphone', placeholder='Ex: 0612345678').props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_patient():
                    if not nom_input.value or not prenom_input.value:
                        ui.notify('Le nom et prénom sont obligatoires', type='warning')
                        return
                    result = add_patient(
                        nom=nom_input.value.upper(),
                        prenom=prenom_input.value.capitalize(),
                        age=int(age_input.value) if age_input.value else 0,
                        sexe=sexe_input.value,
                        cin=cin_input.value,
                        telephone=tel_input.value
                    )
                    if result:
                        ui.notify(f'Patient {nom_input.value} ajouté avec succès!', type='positive')
                        dialog.close()
                        refresh_patients_table()
                    else:
                        ui.notify("Erreur lors de l'ajout du patient", type='negative')

                ui.button('Enregistrer', icon='save', on_click=save_patient).props('no-caps').classes('bg-green-600 text-white')
        dialog.open()

    def open_edit_patient_dialog(patient_id: int):
        patient = get_patient_by_id(patient_id)
        if not patient:
            ui.notify('Patient introuvable', type='negative')
            return

        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Modifier Patient').classes('text-xl font-bold mb-4')
            nom_input = ui.input(label='Nom *', value=patient.get('nom', '')).props('outlined dense').classes('w-full')
            prenom_input = ui.input(label='Prénom *', value=patient.get('prenom', '')).props('outlined dense').classes('w-full')
            age_input = ui.number(label='Âge', value=patient.get('age', 0), min=0, max=150).props('outlined dense').classes('w-full')
            sexe_input = ui.select(label='Sexe', options=['M', 'F'], value=patient.get('sexe', 'M')).props('outlined dense').classes('w-full')
            cin_input = ui.input(label='CIN', value=patient.get('cin', '')).props('outlined dense').classes('w-full')
            tel_input = ui.input(label='Téléphone', value=patient.get('téléphone', '') or patient.get('telephone', '')).props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_changes():
                    if not nom_input.value or not prenom_input.value:
                        ui.notify('Le nom et prénom sont obligatoires', type='warning')
                        return
                    update_patient(
                        patient_id,
                        nom=nom_input.value.upper(),
                        prenom=prenom_input.value.capitalize(),
                        age=int(age_input.value) if age_input.value else 0,
                        sexe=sexe_input.value,
                        cin=cin_input.value,
                        téléphone=tel_input.value
                    )
                    ui.notify(f'Patient {nom_input.value} modifié!', type='positive')
                    dialog.close()
                    refresh_patients_table()

                ui.button('Enregistrer', icon='save', on_click=save_changes).props('no-caps').classes('bg-blue-600 text-white')
        dialog.open()

    def confirm_delete_patient(patient_id: int, patient_name: str):
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Confirmer la suppression').classes('text-lg font-bold')
            ui.label(f'Voulez-vous vraiment supprimer le patient {patient_name} ?').classes('text-gray-600 my-4')

            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def do_delete():
                    delete_patient(patient_id)
                    ui.notify(f'Patient {patient_name} supprimé', type='positive')
                    dialog.close()
                    refresh_patients_table()

                ui.button('Supprimer', icon='delete', on_click=do_delete).props('no-caps').classes('bg-red-600 text-white')
        dialog.open()

    # ========== UI ==========
    with ui.column().classes('p-6 gap-4 w-full'):
        ui.label('Liste des patients').classes('text-lg font-semibold mb-4')

        with ui.row().classes('gap-2 mb-4 items-center'):
            state['search'] = ui.input(
                placeholder='Rechercher par nom, prénom ou CIN...',
                on_change=filter_patients
            ).props('outlined dense clearable').classes('flex-1')
            ui.button('Actualiser', icon='refresh', on_click=refresh_patients_table).props('flat no-caps').classes('text-blue-600')
            ui.button('Nouveau patient', icon='add', on_click=open_add_patient_dialog).props('no-caps').classes('bg-green-600 text-white')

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
        state['table'] = ui.table(
            columns=columns,
            rows=patients_data,
            row_key='id',
            selection='single'
        ).classes('w-full shadow rounded-lg')

        with ui.row().classes('gap-2 mt-4'):
            def on_edit():
                if state['table'].selected:
                    open_edit_patient_dialog(state['table'].selected[0]['id'])
                else:
                    ui.notify('Sélectionnez un patient à modifier', type='warning')

            def on_delete():
                if state['table'].selected:
                    p = state['table'].selected[0]
                    confirm_delete_patient(p['id'], f"{p['nom']} {p['prenom']}")
                else:
                    ui.notify('Sélectionnez un patient à supprimer', type='warning')

            ui.button('Modifier', icon='edit', on_click=on_edit).props('no-caps outline').classes('text-blue-600')
            ui.button('Supprimer', icon='delete', on_click=on_delete).props('no-caps outline').classes('text-red-600')