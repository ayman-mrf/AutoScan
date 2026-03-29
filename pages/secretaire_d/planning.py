from nicegui import ui
from conxBD import (
    get_all_patients, get_all_medecins,
    get_rdv_by_date, get_rdv_by_week, get_rdv_by_month,
    add_rendez_vous, update_rdv, delete_rdv, update_statut_rdv
)
from datetime import datetime, timedelta
import calendar


def render_planning():

    today = datetime.now()

    state = {
        'vue':               'jour',
        'date_selectionnee': today,
        'semaine_offset':    0,
        'mois_offset':       0,
        'rdvs':              [],
        'vue_container':     None,
    }

    def load_rdvs_jour(date_str):
        state['rdvs'] = get_rdv_by_date(date_str) or []

    def load_rdvs_semaine(lundi, dimanche):
        state['rdvs'] = get_rdv_by_week(
            lundi.strftime('%Y-%m-%d'),
            dimanche.strftime('%Y-%m-%d')
        ) or []

    def load_rdvs_mois(year, month):
        state['rdvs'] = get_rdv_by_month(year, month) or []

    def get_rdvs_for_date(date_str):
        return [r for r in state['rdvs'] if str(r.get('date', ''))[:10] == date_str]

    # ── Dialogue Ajouter RDV ──────────────────────────────────────
    def open_add_rdv_dialog(date_par_defaut=None):
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Nouveau RDV').classes('text-xl font-bold mb-4')

            patients      = get_all_patients() or []
            medecins      = get_all_medecins() or []
            patient_names = [f"{p['nom']} {p['prenom']}" for p in patients] or ['Aucun patient']
            medecin_names = [f"Dr. {m['nom']}" for m in medecins] or ['Aucun médecin']

            patient_input = ui.select(label='Patient *',   options=patient_names).props('outlined dense').classes('w-full')
            medecin_input = ui.select(label='Médecin *',   options=medecin_names, value=medecin_names[0] if medecin_names else '').props('outlined dense').classes('w-full')
            date_input    = ui.input(label='Date *',       value=date_par_defaut or today.strftime('%Y-%m-%d'), placeholder='YYYY-MM-DD').props('outlined dense').classes('w-full')
            heure_input   = ui.select(label='Heure *',     options=['08:00','08:30','09:00','09:30','10:00','10:30','11:00','11:30','14:00','14:30','15:00','15:30','16:00','16:30'], value='09:00').props('outlined dense').classes('w-full')
            motif_input   = ui.input(label='Motif',        placeholder='Ex: Consultation générale').props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_rdv():
                    if not patient_input.value:
                        ui.notify('Sélectionnez un patient', type='warning')
                        return
                    if not date_input.value:
                        ui.notify('Entrez une date', type='warning')
                        return

                    sel_patient = next((p for p in patients if f"{p['nom']} {p['prenom']}" == patient_input.value), None)
                    sel_medecin = next((m for m in medecins if f"Dr. {m['nom']}" == medecin_input.value), None)

                    if not sel_patient or not sel_medecin:
                        ui.notify('Patient ou médecin introuvable', type='warning')
                        return

                    result = add_rendez_vous(
                        id_patient=sel_patient['id'],
                        id_medecin=sel_medecin['id_medecin'],
                        date_rdv=date_input.value,
                        heure_rdv=heure_input.value,
                        motif=motif_input.value or ''
                    )

                    if result:
                        ui.notify(f"RDV ajouté pour {patient_input.value}", type='positive')
                        dialog.close()
                        refresh_vue()
                    else:
                        ui.notify("Erreur lors de l'ajout", type='negative')

                ui.button('Enregistrer', icon='save', on_click=save_rdv).props('no-caps').classes('bg-green-600 text-white')
        dialog.open()

    # ── Dialogue Modifier RDV ─────────────────────────────────────
    def open_edit_rdv_dialog(rdv: dict):
        with ui.dialog() as dialog, ui.card().classes('w-96'):
            ui.label('Modifier RDV').classes('text-xl font-bold mb-4')

            patients      = get_all_patients() or []
            medecins      = get_all_medecins() or []
            patient_names = [f"{p['nom']} {p['prenom']}" for p in patients] or ['Aucun patient']
            medecin_names = [f"Dr. {m['nom']}" for m in medecins] or ['Aucun médecin']

            patient_input = ui.select(label='Patient *', options=patient_names, value=rdv.get('patient', '')).props('outlined dense').classes('w-full')
            medecin_input = ui.select(label='Médecin *', options=medecin_names, value=rdv.get('medecin', '')).props('outlined dense').classes('w-full')
            date_input    = ui.input(label='Date *',     value=str(rdv.get('date', ''))[:10]).props('outlined dense').classes('w-full')
            heure_input   = ui.select(label='Heure *',  options=['08:00','08:30','09:00','09:30','10:00','10:30','11:00','11:30','14:00','14:30','15:00','15:30','16:00','16:30'], value=rdv.get('heure', '09:00')).props('outlined dense').classes('w-full')
            motif_input   = ui.input(label='Motif',     value=rdv.get('type', '')).props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_changes():
                    sel_patient = next((p for p in patients if f"{p['nom']} {p['prenom']}" == patient_input.value), None)
                    sel_medecin = next((m for m in medecins if f"Dr. {m['nom']}" == medecin_input.value), None)

                    if not sel_patient or not sel_medecin:
                        ui.notify('Patient ou médecin introuvable', type='warning')
                        return

                    update_rdv(
                        id_rdv=rdv['id'],
                        id_patient=sel_patient['id'],
                        id_medecin=sel_medecin['id_medecin'],
                        date_rdv=date_input.value,
                        heure_rdv=heure_input.value,
                        motif=motif_input.value or ''
                    )
                    ui.notify(f"RDV modifié pour {patient_input.value}", type='positive')
                    dialog.close()
                    refresh_vue()

                ui.button('Enregistrer', icon='save', on_click=save_changes).props('no-caps').classes('bg-blue-600 text-white')
        dialog.open()

    # ── Dialogue Changer Statut ───────────────────────────────────
    def open_change_statut_dialog(rdv: dict):
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Changer le statut').classes('text-lg font-bold mb-2')
            ui.label(f"{rdv.get('patient', '')} — {rdv.get('heure', '')}").classes('text-gray-500 mb-4')

            statut_input = ui.select(
                label='Statut',
                options=['Confirmé', 'En attente', 'Annulé', 'Terminé'],
                value=rdv.get('statut', 'En attente')
            ).props('outlined dense').classes('w-full')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_statut():
                    update_statut_rdv(rdv['id'], statut_input.value)
                    rdv['statut'] = statut_input.value
                    ui.notify(f"Statut : {statut_input.value}", type='positive')
                    dialog.close()
                    refresh_vue()

                ui.button('Enregistrer', icon='save', on_click=save_statut).props('no-caps').classes('bg-green-600 text-white')
        dialog.open()

    # ── Dialogue Supprimer RDV ────────────────────────────────────
    def confirm_delete_rdv(rdv: dict):
        with ui.dialog() as dialog, ui.card().classes('w-80'):
            ui.label('Supprimer ce RDV ?').classes('text-lg font-bold')
            ui.label(f"{rdv.get('patient', '')} — {str(rdv.get('date',''))[:10]} à {rdv.get('heure', '')}").classes('text-gray-500 my-4')

            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def do_delete():
                    delete_rdv(rdv['id'])
                    ui.notify('RDV supprimé', type='positive')
                    dialog.close()
                    refresh_vue()

                ui.button('Supprimer', icon='delete', on_click=do_delete).props('no-caps').classes('bg-red-600 text-white')
        dialog.open()

    # ── Rendu tableau commun ──────────────────────────────────────
    def render_table(rows, show_date=False):
        columns = []
        if show_date:
            columns.append({'name': 'date', 'label': 'Date', 'field': 'date', 'align': 'left'})
        columns += [
            {'name': 'heure',   'label': 'Heure',   'field': 'heure',   'align': 'left'},
            {'name': 'patient', 'label': 'Patient',  'field': 'patient', 'align': 'left'},
            {'name': 'medecin', 'label': 'Médecin',  'field': 'medecin', 'align': 'left'},
            {'name': 'type',    'label': 'Motif',    'field': 'type',    'align': 'left'},
            {'name': 'statut',  'label': 'Statut',   'field': 'statut',  'align': 'center'},
            {'name': 'actions', 'label': 'Actions',  'field': 'actions', 'align': 'center'},
        ]

        table = ui.table(columns=columns, rows=rows, row_key='id').classes('w-full shadow rounded-xl')

        table.add_slot('body-cell-statut', '''
            <q-td :props="props">
                <q-badge
                    :color="props.value === 'Confirmé' ? 'green' :
                            props.value === 'Annulé'   ? 'red'   :
                            props.value === 'Terminé'  ? 'grey'  : 'orange'"
                    :label="props.value || 'En attente'"
                    class="text-white text-sm px-2 py-1 rounded-full"/>
            </q-td>
        ''')

        table.add_slot('body-cell-actions', '''
            <q-td :props="props">
                <q-btn flat round dense icon="edit"       color="blue"  size="sm" @click="$parent.$emit('edit_rdv',    props.row)" class="mr-1"/>
                <q-btn flat round dense icon="swap_horiz" color="green" size="sm" @click="$parent.$emit('statut_rdv', props.row)" class="mr-1"/>
                <q-btn flat round dense icon="delete"     color="red"   size="sm" @click="$parent.$emit('delete_rdv',  props.row)" />
            </q-td>
        ''')

        def find_rdv(id_):
            return next((r for r in state['rdvs'] if r['id'] == id_), None)

        table.on('edit_rdv',   lambda e: open_edit_rdv_dialog(find_rdv(e.args['id']) or e.args))
        table.on('statut_rdv', lambda e: open_change_statut_dialog(find_rdv(e.args['id']) or e.args))
        table.on('delete_rdv', lambda e: confirm_delete_rdv(find_rdv(e.args['id']) or e.args))

    # ── Vue Journalière ───────────────────────────────────────────
    def render_vue_jour(container):
        date     = state['date_selectionnee']
        date_str = date.strftime('%Y-%m-%d')
        load_rdvs_jour(date_str)
        rdvs = state['rdvs']

        with container:
            with ui.row().classes('items-center gap-3 mb-4'):
                ui.button(icon='chevron_left',  on_click=lambda: changer_jour(-1)).props('flat round')
                ui.label(date.strftime('%A %d %B %Y')).classes('text-lg font-semibold flex-1 text-center capitalize')
                ui.button(icon='chevron_right', on_click=lambda: changer_jour(+1)).props('flat round')

            if rdvs:
                render_table(rdvs, show_date=False)
            else:
                with ui.column().classes('items-center py-10 w-full'):
                    ui.icon('event_busy', size='48px', color='grey')
                    ui.label('Aucun RDV ce jour').classes('text-gray-400 mt-2')

    # ── Vue Hebdomadaire ──────────────────────────────────────────
    def render_vue_semaine(container):
        lundi    = today + timedelta(weeks=state['semaine_offset']) - timedelta(days=today.weekday())
        dimanche = lundi + timedelta(days=6)
        load_rdvs_semaine(lundi, dimanche)
        rdvs = state['rdvs']

        with container:
            with ui.row().classes('items-center gap-3 mb-4'):
                ui.button(icon='chevron_left',  on_click=lambda: changer_semaine(-1)).props('flat round')
                ui.label(f"{lundi.strftime('%d %b')} — {dimanche.strftime('%d %b %Y')}").classes('text-lg font-semibold flex-1 text-center')
                ui.button(icon='chevron_right', on_click=lambda: changer_semaine(+1)).props('flat round')

            # ── Cartes jours — toutes blanches ────────────────────
            with ui.row().classes('gap-3 w-full flex-wrap mb-4'):
                jours = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
                for i in range(7):
                    jour_date = lundi + timedelta(days=i)
                    jour_rdvs = get_rdvs_for_date(jour_date.strftime('%Y-%m-%d'))
                    is_today  = jour_date.date() == today.date()

                    with ui.card().classes('flex-1 min-w-[100px] rounded-xl p-3 text-center bg-white shadow'):
                        ui.label(jours[i]).classes('text-xs font-bold uppercase text-gray-500')
                        ui.label(jour_date.strftime('%d')).classes('text-2xl font-bold text-gray-800')
                        if is_today:
                            ui.label("Aujourd'hui").classes('text-xs font-bold text-red-500 mt-1')
                        ui.badge(f'{len(jour_rdvs)} RDV', color='blue').classes('mt-1')

            if rdvs:
                render_table(rdvs, show_date=True)
            else:
                with ui.column().classes('items-center py-10 w-full'):
                    ui.icon('event_busy', size='48px', color='grey')
                    ui.label('Aucun RDV cette semaine').classes('text-gray-400 mt-2')

    # ── Vue Mensuelle ─────────────────────────────────────────────
    def render_vue_mois(container):
        target = today.replace(day=1) + timedelta(days=31 * state['mois_offset'])
        target = target.replace(day=1)
        year, month = target.year, target.month

        load_rdvs_mois(year, month)
        rdvs_mois    = state['rdvs']
        premier_jour = target.weekday()
        nb_jours     = calendar.monthrange(year, month)[1]

        with container:
            with ui.row().classes('items-center gap-3 mb-4'):
                ui.button(icon='chevron_left',  on_click=lambda: changer_mois(-1)).props('flat round')
                ui.label(target.strftime('%B %Y')).classes('text-lg font-semibold flex-1 text-center capitalize')
                ui.button(icon='chevron_right', on_click=lambda: changer_mois(+1)).props('flat round')

            jours_labels = ['Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim']
            with ui.grid(columns=7).classes('w-full gap-1'):
                for j in jours_labels:
                    ui.label(j).classes('text-center text-xs font-bold text-gray-500 py-2')
                for _ in range(premier_jour):
                    ui.label('').classes('h-16')
                for day in range(1, nb_jours + 1):
                    date_str  = f'{year}-{month:02d}-{day:02d}'
                    jour_rdvs = get_rdvs_for_date(date_str)
                    is_today  = date_str == today.strftime('%Y-%m-%d')

                    # Toutes les cartes blanches, jour actuel avec bordure rouge
                    cell_cls  = 'rounded-lg p-1 text-center cursor-pointer border '
                    cell_cls += 'border-red-400 border-2' if is_today else 'bg-white border-gray-100 hover:border-blue-300'

                    with ui.card().classes(cell_cls).style('min-height:64px'):
                        txt_cls = 'text-sm font-bold '
                        txt_cls += 'text-red-500' if is_today else 'text-gray-700'
                        ui.label(str(day)).classes(txt_cls)
                        if is_today:
                            ui.label("Auj.").classes('text-xs text-red-400 font-bold')
                        if jour_rdvs:
                            ui.badge(str(len(jour_rdvs)), color='blue').classes('text-xs')

            if rdvs_mois:
                ui.label(f'{len(rdvs_mois)} RDV ce mois').classes('text-sm text-gray-500 mt-4 mb-2')
                render_table(rdvs_mois, show_date=True)
            else:
                with ui.column().classes('items-center py-10 w-full'):
                    ui.icon('event_busy', size='48px', color='grey')
                    ui.label('Aucun RDV ce mois').classes('text-gray-400 mt-2')

    # ── Navigation ────────────────────────────────────────────────
    def refresh_vue():
        state['vue_container'].clear()
        with state['vue_container']:
            if state['vue'] == 'jour':
                render_vue_jour(state['vue_container'])
            elif state['vue'] == 'semaine':
                render_vue_semaine(state['vue_container'])
            else:
                render_vue_mois(state['vue_container'])

    def changer_jour(delta):
        state['date_selectionnee'] += timedelta(days=delta)
        refresh_vue()

    def changer_semaine(delta):
        state['semaine_offset'] += delta
        refresh_vue()

    def changer_mois(delta):
        state['mois_offset'] += delta
        refresh_vue()

    def set_vue(vue: str):
        state['vue'] = vue
        refresh_vue()

    # ══════════════════════════════════════════════════════════════
    # UI PRINCIPALE
    # ══════════════════════════════════════════════════════════════
    with ui.column().classes('p-6 gap-4 w-full'):

        with ui.row().classes('items-center justify-between w-full'):
            ui.label('Planning').classes('text-2xl font-bold')
            ui.button('+ Nouveau RDV', icon='add', on_click=lambda: open_add_rdv_dialog()).props('no-caps').classes('bg-green-600 text-white rounded-xl')

        with ui.row().classes('gap-2'):
            def make_vue_btn(label, vue, icon):
                def click(): set_vue(vue)
                ui.button(label, icon=icon, on_click=click).props('no-caps outline').classes('rounded-xl text-blue-600 border-blue-300')

            make_vue_btn('Jour',    'jour',    'today')
            make_vue_btn('Semaine', 'semaine', 'view_week')
            make_vue_btn('Mois',    'mois',    'calendar_month')

        state['vue_container'] = ui.column().classes('w-full')
        render_vue_jour(state['vue_container'])