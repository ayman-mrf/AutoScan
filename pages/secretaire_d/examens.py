from nicegui import ui
from conxBD import get_all_patients
from datetime import datetime


def render_examens():

    today = datetime.now().strftime('%Y-%m-%d')

    state = {
        'table': None,
        'filtre': 'Tous',
        'examens': [
            {'id': 1, 'date': today, 'patient': 'Jean Dupont',   'medecin': 'Dr. Lemaire', 'type': 'Scanner',    'priorite': 'Normal', 'statut': 'Terminé',            'resultat': 'Normal'},
            {'id': 2, 'date': today, 'patient': 'Marie Martin',  'medecin': 'Dr. Martin',  'type': 'IRM',        'priorite': 'Urgent', 'statut': 'En cours',           'resultat': 'En attente'},
            {'id': 3, 'date': today, 'patient': 'Paul Bernard',  'medecin': 'Dr. Alaoui',  'type': 'Radio',      'priorite': 'Normal', 'statut': 'En attente',         'resultat': 'En attente'},
            {'id': 4, 'date': today, 'patient': 'Sara Alami',    'medecin': 'Dr. Lemaire', 'type': 'Échographie','priorite': 'Urgent', 'statut': 'Résultat disponible','resultat': 'Anormal'},
            {'id': 5, 'date': today, 'patient': 'Youssef Idris', 'medecin': 'Dr. Martin',  'type': 'Scanner',    'priorite': 'Normal', 'statut': 'En attente',         'resultat': 'En attente'},
        ],
        'next_id': 6,
        'table_container': None,
    }

    def get_filtered():
        if state['filtre'] == 'Tous':
            return state['examens']
        return [e for e in state['examens'] if e['statut'] == state['filtre']]

    def refresh_table():
        if state['table_container']:
            state['table_container'].clear()
            with state['table_container']:
                render_table()

    # ── Dialogue Ajouter ─────────────────────────────────────────
    def open_add_dialog():
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Nouvel Examen').classes('text-xl font-bold mb-4')

            patients = get_all_patients() or []
            patient_names = [f"{p['nom']} {p['prenom']}" for p in patients] or ['Aucun patient']

            patient_input  = ui.select(label='Patient *',         options=patient_names).props('outlined dense').classes('w-full')
            medecin_input  = ui.select(label='Médecin prescripteur *', options=['Dr. Lemaire', 'Dr. Martin', 'Dr. Alaoui'], value='Dr. Lemaire').props('outlined dense').classes('w-full')
            type_input     = ui.select(label="Type d'examen *",   options=['Scanner', 'IRM', 'Radio', 'Échographie', 'Analyse sanguine'], value='Scanner').props('outlined dense').classes('w-full')
            date_input     = ui.input(label='Date *',             value=today, placeholder='YYYY-MM-DD').props('outlined dense').classes('w-full')
            priorite_input = ui.select(label='Priorité',          options=['Normal', 'Urgent'], value='Normal').props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save():
                    if not patient_input.value:
                        ui.notify('Sélectionnez un patient', type='warning')
                        return
                    state['examens'].append({
                        'id':       state['next_id'],
                        'date':     date_input.value,
                        'patient':  patient_input.value,
                        'medecin':  medecin_input.value,
                        'type':     type_input.value,
                        'priorite': priorite_input.value,
                        'statut':   'En attente',
                        'resultat': 'En attente',
                    })
                    state['next_id'] += 1
                    ui.notify(f"Examen ajouté pour {patient_input.value}", type='positive')
                    dialog.close()
                    refresh_table()

                ui.button('Enregistrer', icon='save', on_click=save).props('no-caps').classes('bg-green-600 text-white')
        dialog.open()

    # ── Dialogue Modifier ─────────────────────────────────────────
    def open_edit_dialog(examen: dict):
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Modifier Examen').classes('text-xl font-bold mb-4')

            patients = get_all_patients() or []
            patient_names = [f"{p['nom']} {p['prenom']}" for p in patients] or ['Aucun patient']

            patient_input  = ui.select(label='Patient *',              options=patient_names,  value=examen['patient']).props('outlined dense').classes('w-full')
            medecin_input  = ui.select(label='Médecin prescripteur *', options=['Dr. Lemaire', 'Dr. Martin', 'Dr. Alaoui'], value=examen['medecin']).props('outlined dense').classes('w-full')
            type_input     = ui.select(label="Type d'examen *",        options=['Scanner', 'IRM', 'Radio', 'Échographie', 'Analyse sanguine'], value=examen['type']).props('outlined dense').classes('w-full')
            date_input     = ui.input(label='Date *',                  value=examen['date']).props('outlined dense').classes('w-full')
            priorite_input = ui.select(label='Priorité',               options=['Normal', 'Urgent'], value=examen['priorite']).props('outlined dense').classes('w-full')
            statut_input   = ui.select(label='Statut',                 options=['En attente', 'En cours', 'Terminé', 'Résultat disponible'], value=examen['statut']).props('outlined dense').classes('w-full')
            resultat_input = ui.select(label='Résultat',               options=['En attente', 'Normal', 'Anormal'], value=examen['resultat']).props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_changes():
                    examen['patient']  = patient_input.value
                    examen['medecin']  = medecin_input.value
                    examen['type']     = type_input.value
                    examen['date']     = date_input.value
                    examen['priorite'] = priorite_input.value
                    examen['statut']   = statut_input.value
                    examen['resultat'] = resultat_input.value
                    ui.notify(f"Examen modifié pour {patient_input.value}", type='positive')
                    dialog.close()
                    refresh_table()

                ui.button('Enregistrer', icon='save', on_click=save_changes).props('no-caps').classes('bg-blue-600 text-white')
        dialog.open()

    # ── Dialogue Supprimer ────────────────────────────────────────
    def confirm_delete(examen: dict):
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Supprimer cet examen ?').classes('text-lg font-bold')
            ui.label(f"{examen['patient']} — {examen['type']}").classes('text-gray-500 my-4')

            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def do_delete():
                    state['examens'].remove(examen)
                    ui.notify('Examen supprimé', type='positive')
                    dialog.close()
                    refresh_table()

                ui.button('Supprimer', icon='delete', on_click=do_delete).props('no-caps').classes('bg-red-600 text-white')
        dialog.open()

    # ── Tableau ───────────────────────────────────────────────────
    def render_table():
        rows = get_filtered()

        columns = [
            {'name': 'date',     'label': 'Date',       'field': 'date',     'align': 'left',   'sortable': True},
            {'name': 'patient',  'label': 'Patient',    'field': 'patient',  'align': 'left',   'sortable': True},
            {'name': 'medecin',  'label': 'Médecin',    'field': 'medecin',  'align': 'left'},
            {'name': 'type',     'label': 'Type',       'field': 'type',     'align': 'left'},
            {'name': 'priorite', 'label': 'Priorité',   'field': 'priorite', 'align': 'center'},
            {'name': 'statut',   'label': 'Statut',     'field': 'statut',   'align': 'center'},
            {'name': 'resultat', 'label': 'Résultat',   'field': 'resultat', 'align': 'center'},
            {'name': 'actions',  'label': 'Actions',    'field': 'actions',  'align': 'center'},
        ]

        table = ui.table(columns=columns, rows=rows, row_key='id').classes('w-full shadow rounded-xl')

        table.add_slot('body-cell-priorite', '''
            <q-td :props="props">
                <q-badge
                    :color="props.value === 'Urgent' ? 'red' : 'grey'"
                    :label="props.value"
                    class="text-white text-xs px-2 py-1 rounded-full"
                />
            </q-td>
        ''')

        table.add_slot('body-cell-statut', '''
            <q-td :props="props">
                <q-badge
                    :color="props.value === 'Terminé'             ? 'green'  :
                            props.value === 'En cours'            ? 'blue'   :
                            props.value === 'Résultat disponible' ? 'purple' : 'orange'"
                    :label="props.value"
                    class="text-white text-xs px-2 py-1 rounded-full"
                />
            </q-td>
        ''')

        table.add_slot('body-cell-resultat', '''
            <q-td :props="props">
                <q-badge
                    :color="props.value === 'Normal'   ? 'green'  :
                            props.value === 'Anormal'  ? 'red'    : 'grey'"
                    :label="props.value"
                    class="text-white text-xs px-2 py-1 rounded-full"
                />
            </q-td>
        ''')

        table.add_slot('body-cell-actions', '''
            <q-td :props="props">
                <q-btn flat round dense icon="edit"   color="blue" size="sm" @click="$parent.$emit('edit_examen',   props.row)" class="mr-1"/>
                <q-btn flat round dense icon="delete" color="red"  size="sm" @click="$parent.$emit('delete_examen', props.row)" />
            </q-td>
        ''')

        table.on('edit_examen',   lambda e: open_edit_dialog(next((x for x in state['examens'] if x['id'] == e.args['id']), e.args)))
        table.on('delete_examen', lambda e: confirm_delete(next((x for x in state['examens'] if x['id'] == e.args['id']), e.args)))

    # ══════════════════════════════════════════════════════════════
    # UI PRINCIPALE
    # ══════════════════════════════════════════════════════════════
    with ui.column().classes('p-6 gap-6 w-full'):

        # ── Header ────────────────────────────────────────────────
        with ui.row().classes('items-center justify-between w-full'):
            ui.label('Examens').classes('text-2xl font-bold')
            ui.button('+ Nouvel Examen', icon='add', on_click=open_add_dialog).props('no-caps').classes('bg-green-600 text-white rounded-xl')

        # ── Cartes résumé ─────────────────────────────────────────
        with ui.row().classes('gap-4 flex-wrap'):
            def count_by(statut):
                return len([e for e in state['examens'] if e['statut'] == statut])

            with ui.card().classes('flex-1 min-w-[160px] shadow rounded-xl p-4 border-l-4 border-orange-400'):
                ui.label('En attente').classes('text-sm text-gray-500')
                ui.label(str(count_by('En attente'))).classes('text-3xl font-bold text-orange-500')

            with ui.card().classes('flex-1 min-w-[160px] shadow rounded-xl p-4 border-l-4 border-blue-400'):
                ui.label('En cours').classes('text-sm text-gray-500')
                ui.label(str(count_by('En cours'))).classes('text-3xl font-bold text-blue-500')

            with ui.card().classes('flex-1 min-w-[160px] shadow rounded-xl p-4 border-l-4 border-green-400'):
                ui.label('Terminés').classes('text-sm text-gray-500')
                ui.label(str(count_by('Terminé'))).classes('text-3xl font-bold text-green-500')

            with ui.card().classes('flex-1 min-w-[160px] shadow rounded-xl p-4 border-l-4 border-purple-400'):
                ui.label('Résultats disponibles').classes('text-sm text-gray-500')
                ui.label(str(count_by('Résultat disponible'))).classes('text-3xl font-bold text-purple-500')

            urgents = len([e for e in state['examens'] if e['priorite'] == 'Urgent'])
            with ui.card().classes('flex-1 min-w-[160px] shadow rounded-xl p-4 border-l-4 border-red-400'):
                ui.label('Urgents').classes('text-sm text-gray-500')
                ui.label(str(urgents)).classes('text-3xl font-bold text-red-500')

        # ── Filtres par statut ────────────────────────────────────
        with ui.row().classes('gap-2 flex-wrap'):
            filtres = ['Tous', 'En attente', 'En cours', 'Terminé', 'Résultat disponible']

            def make_filtre_btn(f):
                def click():
                    state['filtre'] = f
                    refresh_table()
                is_active = f == state['filtre']
                cls = 'rounded-xl no-caps '
                cls += 'bg-blue-600 text-white' if is_active else 'text-blue-600 border-blue-300'
                prop = 'no-caps' if is_active else 'no-caps outline'
                ui.button(f, on_click=click).props(prop).classes(cls)

            for f in filtres:
                make_filtre_btn(f)

        # ── Tableau ───────────────────────────────────────────────
        state['table_container'] = ui.column().classes('w-full')
        with state['table_container']:
            render_table()