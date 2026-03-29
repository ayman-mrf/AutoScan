from nicegui import ui, app
from components import create_stat_card
from conxBD import get_all_patients, add_patient, get_all_medecins, get_rdv_today_with_names, update_statut_rdv, add_rendez_vous
from datetime import datetime


def render_dashboard():

    state = {
        'table':          None,
        'rows':           [],
        'patients_count': 0,
    }

    def load_data():
        state['rows']           = get_rdv_today_with_names() or []
        state['patients_count'] = len(get_all_patients() or [])

    load_data()

    # ── Dialogue Nouveau Patient ──────────────────────────────────
    def open_add_patient_dialog():
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Nouveau Patient').classes('text-xl font-bold mb-4')

            nom_input    = ui.input(label='Nom *',     placeholder='Ex: DUPONT').props('outlined dense').classes('w-full')
            prenom_input = ui.input(label='Prénom *',  placeholder='Ex: Jean').props('outlined dense').classes('w-full')
            age_input    = ui.number(label='Âge', value=30, min=0, max=150).props('outlined dense').classes('w-full')
            sexe_input   = ui.select(label='Sexe', options=['M', 'F'], value='M').props('outlined dense').classes('w-full')
            cin_input    = ui.input(label='CIN',       placeholder='Ex: AB123456').props('outlined dense').classes('w-full')
            tel_input    = ui.input(label='Téléphone', placeholder='Ex: 0612345678').props('outlined dense').classes('w-full')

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
                    else:
                        ui.notify("Erreur lors de l'ajout du patient", type='negative')

                ui.button('Enregistrer', icon='save', on_click=save_patient).props('no-caps').classes('bg-green-600 text-white')
        dialog.open()

    # ── Dialogue Nouveau RDV ──────────────────────────────────────
    def open_add_rdv_dialog():
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Nouveau RDV').classes('text-xl font-bold mb-4')

            patients      = get_all_patients() or []
            medecins      = get_all_medecins() or []
            patient_names = [f"{p['nom']} {p['prenom']}" for p in patients] or ['Aucun patient']
            medecin_names = [f"Dr. {m['nom']}" for m in medecins] or ['Aucun médecin']

            patient_input = ui.select(label='Patient *',  options=patient_names).props('outlined dense').classes('w-full')
            medecin_input = ui.select(label='Médecin *',  options=medecin_names, value=medecin_names[0] if medecin_names else '').props('outlined dense').classes('w-full')
            heure_input   = ui.select(label='Heure *',    options=['08:00','08:30','09:00','09:30','10:00','10:30','11:00','11:30','14:00','14:30','15:00','15:30','16:00','16:30'], value='09:00').props('outlined dense').classes('w-full')
            motif_input   = ui.input(label='Motif',       placeholder='Ex: Consultation générale').props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_rdv():
                    if not patient_input.value:
                        ui.notify('Sélectionnez un patient', type='warning')
                        return

                    selected_patient = next((p for p in patients if f"{p['nom']} {p['prenom']}" == patient_input.value), None)
                    selected_medecin = next((m for m in medecins if f"Dr. {m['nom']}" == medecin_input.value), None)

                    if not selected_patient or not selected_medecin:
                        ui.notify('Patient ou médecin introuvable', type='warning')
                        return

                    today  = datetime.now().strftime('%Y-%m-%d')
                    result = add_rendez_vous(
                        id_patient=selected_patient['id'],
                        id_medecin=selected_medecin['id_medecin'],
                        date_rdv=today,
                        heure_rdv=heure_input.value,
                        motif=motif_input.value or ''
                    )

                    if result:
                        ui.notify(f"RDV ajouté pour {patient_input.value} à {heure_input.value}", type='positive')
                        dialog.close()
                        load_data()
                        if state['table']:
                            state['table'].rows = state['rows']
                            state['table'].update()
                    else:
                        ui.notify("Erreur lors de l'ajout du RDV", type='negative')

                ui.button('Enregistrer', icon='save', on_click=save_rdv).props('no-caps').classes('bg-blue-600 text-white')
        dialog.open()

    # ── Dialogue Changer Statut ───────────────────────────────────
    def open_change_statut_dialog(row: dict):
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Changer le statut').classes('text-lg font-bold mb-2')
            ui.label(f"Patient : {row['patient']} à {row['heure']}").classes('text-gray-500 mb-4')

            statut_input = ui.select(
                label='Statut',
                options=['Confirmé', 'En attente', 'Annulé', 'Terminé'],
                value=row.get('statut', 'En attente')
            ).props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_statut():
                    update_statut_rdv(row['id_rdv'], statut_input.value)
                    row['statut'] = statut_input.value
                    if state['table']:
                        state['table'].rows = state['rows']
                        state['table'].update()
                    ui.notify(f"Statut mis à jour : {statut_input.value}", type='positive')
                    dialog.close()

                ui.button('Enregistrer', icon='save', on_click=save_statut).props('no-caps').classes('bg-green-600 text-white')
        dialog.open()

    # ══════════════════════════════════════════════════════════════
    # UI
    # ══════════════════════════════════════════════════════════════

    sec_prenom = app.user_state.get('prenom', '')
    sec_nom    = app.user_state.get('nom', '')
    sec_name   = f"{sec_prenom} {sec_nom}".strip() or 'Secrétaire'

    with ui.column().classes('p-6 gap-6 w-full'):

        ui.label(f'Bonjour, {sec_name} 👋').classes('text-2xl font-bold')

        with ui.row().classes('gap-4 flex-wrap'):
            create_stat_card('Total Patients', str(state['patients_count']), 'Base de données', 'people', 'blue-600')
            create_stat_card("RDV aujourd'hui", str(len(state['rows'])), '3 confirmés', 'event', 'green-600')
            create_stat_card('Résultats à envoyer', '7', 'Urgent', 'send', 'amber-600')

        ui.label('Actions Rapides').classes('text-xl font-bold mt-2')
        with ui.row().classes('gap-4 flex-wrap'):
            ui.button('Créer un patient', icon='person_add', on_click=open_add_patient_dialog).props('no-caps outline').classes(
                'flex-1 min-w-[180px] h-16 text-blue-600 border-blue-300 text-base font-medium rounded-xl'
            )
            ui.button('Nouveau RDV', icon='calendar_month', on_click=open_add_rdv_dialog).props('no-caps outline').classes(
                'flex-1 min-w-[180px] h-16 text-blue-600 border-blue-300 text-base font-medium rounded-xl'
            )

        ui.label('Planning du Jour').classes('text-xl font-bold mt-2')

        if not state['rows']:
            with ui.card().classes('w-full shadow rounded-xl p-8'):
                with ui.column().classes('items-center gap-2'):
                    ui.icon('event_busy', size='48px', color='grey')
                    ui.label('Aucun rendez-vous aujourd\'hui').classes('text-gray-400 text-lg')

        columns = [
            {'name': 'heure',   'label': 'Heure',   'field': 'heure',   'align': 'left'},
            {'name': 'patient', 'label': 'Patient',  'field': 'patient', 'align': 'left'},
            {'name': 'medecin', 'label': 'Médecin',  'field': 'medecin', 'align': 'left'},
            {'name': 'type',    'label': 'Motif',    'field': 'type',    'align': 'left'},
            {'name': 'statut',  'label': 'Statut',   'field': 'statut',  'align': 'left'},
            {'name': 'action',  'label': '',         'field': 'action',  'align': 'center'},
        ]

        state['table'] = ui.table(
            columns=columns,
            rows=state['rows'],
            row_key='id_rdv'
        ).classes('w-full shadow rounded-xl')

        state['table'].add_slot('body-cell-statut', '''
            <q-td :props="props">
                <q-badge
                    :color="props.value === 'Confirmé' ? 'green' :
                            props.value === 'Annulé'   ? 'red'   :
                            props.value === 'Terminé'  ? 'grey'  : 'orange'"
                    :label="props.value || 'En attente'"
                    class="text-white text-sm px-2 py-1 rounded-full"/>
            </q-td>
        ''')

        state['table'].add_slot('body-cell-action', '''
            <q-td :props="props">
                <q-btn flat round dense icon="edit" color="blue"
                    @click="$parent.$emit('edit_statut', props.row)" />
            </q-td>
        ''')

        state['table'].on('edit_statut', lambda e: open_change_statut_dialog(e.args))

        ui.label('Aperçu Activité').classes('text-xl font-bold mt-2')
        with ui.card().classes('w-full shadow rounded-xl p-4'):
            ui.echart({
                'xAxis': {
                    'type': 'category',
                    'data': ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim'],
                    'axisLine': {'lineStyle': {'color': '#94a3b8'}},
                },
                'yAxis': {
                    'type': 'value',
                    'axisLine': {'lineStyle': {'color': '#94a3b8'}},
                },
                'series': [{
                    'data': [8, 12, 7, 15, 10, 5, 3],
                    'type': 'line',
                    'smooth': True,
                    'areaStyle': {'color': 'rgba(59,130,246,0.15)'},
                    'lineStyle': {'color': '#3b82f6', 'width': 3},
                    'itemStyle': {'color': '#3b82f6'},
                }],
                'tooltip': {'trigger': 'axis'},
                'grid': {'left': '3%', 'right': '3%', 'bottom': '3%', 'containLabel': True},
            }).classes('w-full h-48')