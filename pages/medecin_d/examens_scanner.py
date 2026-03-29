from nicegui import ui
from conxBD import get_all_scanners, get_all_patients, add_scanner, add_resultat
from datetime import datetime
import os
import io
import base64


_predictor = None

def get_predictor():
    global _predictor
    if _predictor is None:
        try:
            from predictor import Predictor
            _predictor = Predictor(model_path='model.h5')
            print("✓ Modèle IA chargé avec succès")
        except Exception as e:
            print(f"✗ Erreur chargement modèle: {e}")
            _predictor = None
    return _predictor


def show_examens_scanner():

    state = {
        'search':            '',
        'cards_container':   None,
        'recents_container': None,
        'scanners_data':     [],
    }

    def reload_data():
        state['scanners_data'] = get_all_scanners() or []

    reload_data()

    def get_examens_par_patient(search=''):
        groupes = {}
        for s in state['scanners_data']:
            patient = s.get('patient', 'Inconnu')
            if search.lower() not in patient.lower():
                continue
            if patient not in groupes:
                groupes[patient] = []
            groupes[patient].append(s)
        return groupes

    # ── Dialogue voir scanner ─────────────────────────────────────
    def open_scanner_image_dialog(examen: dict):
        file_path = examen.get('file_path') or ''

        with ui.dialog() as dialog, ui.card().classes('w-[700px]').style('max-height:90vh; overflow-y:auto;'):
            with ui.row().classes('items-center justify-between w-full mb-4'):
                with ui.row().classes('items-center gap-3'):
                    ui.icon('scanner', size='24px', color='#2563eb')
                    ui.label(f"Scanner — {examen.get('patient', '—')}").classes('text-xl font-bold')
                ui.label(str(examen.get('date', '—'))[:10]).classes('text-sm text-gray-400')

            ui.separator().classes('mb-4')

            with ui.row().classes('gap-6 mb-4'):
                for label, val in [
                    ('TYPE',        examen.get('type', '—')),
                    ('DATE',        str(examen.get('date', '—'))[:10]),
                    ('DESCRIPTION', examen.get('type', '—')),
                ]:
                    with ui.column().classes('gap-0'):
                        ui.label(label).classes('text-xs text-gray-400 font-bold uppercase tracking-wide')
                        ui.label(str(val)).classes('font-medium text-gray-800')

            # Afficher image
            if file_path and os.path.exists(file_path):
                try:
                    ui.image(file_path).classes('w-full rounded-xl').style('max-height:400px; object-fit:contain;')
                except Exception as ex:
                    with ui.column().classes('items-center py-8 gap-3 w-full'):
                        ui.icon('broken_image', size='48px', color='grey')
                        ui.label(f'Impossible de charger : {ex}').classes('text-gray-400 text-sm')
            else:
                with ui.column().classes('items-center py-8 gap-3 w-full'):
                    ui.icon('image_not_supported', size='56px', color='grey')
                    ui.label('Image non disponible').classes('text-gray-400 text-lg')
                    if file_path:
                        ui.label(file_path).classes('text-xs text-gray-300')

            with ui.row().classes('w-full justify-end mt-4'):
                ui.button('Fermer', on_click=dialog.close).props('flat no-caps')

        dialog.open()

    # ── Dialogue examens d'un patient ─────────────────────────────
    def open_patient_examens_dialog(patient_name: str, examens: list):
        with ui.dialog() as dialog, ui.card().classes('w-[700px]').style('max-height:90vh; overflow-y:auto;'):
            with ui.row().classes('items-center gap-3 mb-4'):
                with ui.element('div').classes('w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center'):
                    ui.icon('person', size='24px', color='#2563eb')
                with ui.column().classes('gap-0'):
                    ui.label(patient_name).classes('text-xl font-bold text-gray-800')
                    ui.label(f"{len(examens)} examen(s) au total").classes('text-sm text-gray-400')

            ui.separator().classes('mb-4')

            for e in examens:
                with ui.card().classes('w-full rounded-xl p-4 border border-gray-100 shadow-sm mb-3'):
                    with ui.row().classes('items-center justify-between w-full'):
                        with ui.row().classes('items-center gap-3'):
                            with ui.element('div').classes('w-10 h-10 rounded-full bg-blue-50 flex items-center justify-center'):
                                ui.icon('scanner', size='20px', color='#2563eb')
                            with ui.column().classes('gap-0'):
                                ui.label(e.get('type', '—')).classes('font-semibold text-gray-800')
                                ui.label(str(e.get('date', '—'))[:10]).classes('text-xs text-gray-400')

                        def make_view(examen):
                            def click(): open_scanner_image_dialog(examen)
                            return click

                        ui.button('Voir scanner', icon='visibility', on_click=make_view(e)).props('no-caps outline').classes('text-blue-600 rounded-xl')

            with ui.row().classes('w-full justify-end mt-4'):
                ui.button('Fermer', on_click=dialog.close).props('flat no-caps')

        dialog.open()

    # ── Dialogue Ajouter examen ───────────────────────────────────
    def open_add_dialog():
        file_data = [None, None, None]

        with ui.dialog() as dialog, ui.card().classes('w-[620px]').style('max-height:90vh; overflow-y:auto;'):
            ui.label('Nouvel Examen Scanner').classes('text-xl font-bold mb-4')

            patients      = get_all_patients() or []
            patient_names = [f"{p['nom']} {p['prenom']}" for p in patients] or ['Aucun patient']
            patient_input = ui.select(label='Patient *', options=patient_names).props('outlined dense').classes('w-full')
            desc_input    = ui.input(label='Description', placeholder='Ex: Scanner thoracique').props('outlined dense').classes('w-full')

            ui.separator().classes('my-3')
            ui.label('Image Scanner').classes('font-semibold text-gray-700 mb-2')

            ui.add_head_html('''<style>
                .drop-zone {
                    border: 2px dashed #93c5fd; border-radius: 16px;
                    background: #f0f9ff; transition: all 0.2s ease;
                    width: 100%; display: flex; flex-direction: column;
                    align-items: center; justify-content: center;
                    padding: 40px 20px; box-sizing: border-box; min-height: 220px;
                }
                .drop-zone:hover { border-color: #2563eb; background: #eff6ff; }
                .drop-zone.has-image { border-color: #22c55e; background: #f0fdf4; padding: 20px; min-height: unset; }
            </style>''')

            result_area = ui.column().classes('w-full')

            def handle_upload(e):
                try:
                    file    = e.file
                    name    = file.name
                    content = bytes(file._data)
                except:
                    ui.notify('Erreur lecture fichier', type='negative'); return
                if not content:
                    ui.notify('Fichier vide', type='warning'); return

                file_data[0] = content
                upload_dir   = 'uploads/scanners'
                os.makedirs(upload_dir, exist_ok=True)
                file_path = os.path.join(upload_dir, name)
                with open(file_path, 'wb') as f:
                    f.write(content)
                file_data[1] = file_path

                drop_zone.classes('drop-zone has-image')
                drop_content.clear()
                with drop_content:
                    try:
                        b64  = base64.b64encode(content).decode()
                        ext  = name.split('.')[-1].lower()
                        mime = 'image/png' if ext == 'png' else 'image/jpeg'
                        ui.html(f'<img src="data:{mime};base64,{b64}" style="max-height:200px; max-width:100%; border-radius:12px;"/>', sanitize=False)
                    except:
                        ui.icon('image', size='48px', color='green')
                    with ui.row().classes('items-center gap-2 mt-3'):
                        ui.icon('check_circle', size='20px', color='green')
                        ui.label(name).classes('text-green-600 font-medium text-sm')
                        ui.label(f'({round(len(content)/1024, 1)} KB)').classes('text-gray-400 text-xs')
                ui.notify(f'✓ Image chargée : {name}', type='positive')

            drop_zone = ui.element('div').classes('drop-zone')
            with drop_zone:
                drop_content = ui.column().classes('items-center gap-2 w-full')
                with drop_content:
                    ui.icon('cloud_upload', size='56px', color='#93c5fd')
                    ui.label('Glisser l\'image ici').classes('text-blue-400 font-semibold text-lg')
                    ui.label('JPG, PNG acceptés').classes('text-gray-400 text-xs mt-1')

            ui.label('— ou —').classes('text-gray-400 text-sm text-center w-full mt-3')
            ui.upload(label='  Parcourir', on_upload=handle_upload, auto_upload=True).props('accept=".jpg,.jpeg,.png" outlined no-caps color=primary').classes('w-full mt-1')

            def lancer_analyse():
                if file_data[0] is None:
                    ui.notify("Veuillez d'abord charger une image", type='warning'); return
                predictor = get_predictor()
                if not predictor:
                    ui.notify('Modèle IA non disponible', type='negative'); return
                try:
                    ui.notify('Analyse en cours...', type='info')
                    result       = predictor.predict(io.BytesIO(file_data[0]))
                    file_data[2] = result
                    diag, conf, probas = result['diagnostic'], result['confiance'], result['probabilites']
                    recommandations = {
                        'Malin':  ['🔴 Consultation urgente en oncologie', '🔬 Biopsie recommandée', '📋 Bilan d\'extension nécessaire', '📅 Contrôle dans 2 semaines', '💊 Discussion multidisciplinaire'],
                        'Benin':  ['🟡 Surveillance radiologique recommandée', '📅 Contrôle dans 3-6 mois', '✅ Pas de traitement immédiat', '📋 Suivi clinique conseillé'],
                        'Normal': ['✅ Aucun suivi particulier', '📅 Contrôle annuel recommandé', '👍 Résultat rassurant'],
                    }
                    result_area.clear()
                    with result_area:
                        ui.separator().classes('my-3')
                        ui.label('Résultat Analyse IA').classes('font-bold text-gray-700 mb-2')
                        diag_color = ('border-red-300 bg-red-50 text-red-700' if diag == 'Malin' else
                                      'border-orange-300 bg-orange-50 text-orange-700' if diag == 'Benin' else
                                      'border-green-300 bg-green-50 text-green-700')
                        with ui.card().classes(f'w-full rounded-xl p-4 border-2 {diag_color} mb-3'):
                            with ui.row().classes('items-center justify-between w-full'):
                                with ui.column().classes('gap-0'):
                                    ui.label('DIAGNOSTIC').classes('text-xs font-bold uppercase tracking-widest opacity-60')
                                    ui.label(diag).classes('text-3xl font-bold')
                                with ui.column().classes('items-end gap-0'):
                                    ui.label('CONFIANCE').classes('text-xs font-bold uppercase tracking-widest opacity-60')
                                    ui.label(f'{conf} %').classes('text-3xl font-bold')
                        ui.label('Détail des probabilités').classes('text-sm font-semibold text-gray-600 mb-2')
                        colors = {'Benin': '#f97316', 'Malin': '#ef4444', 'Normal': '#22c55e'}
                        for classe, proba in probas.items():
                            with ui.row().classes('items-center gap-2 w-full mb-1'):
                                ui.label(classe).classes('text-sm text-gray-600').style('width:60px')
                                with ui.element('div').classes('flex-1 rounded-full').style('background:#e5e7eb; height:10px;'):
                                    ui.element('div').style(f'height:10px; width:{proba}%; max-width:100%; background:{colors.get(classe,"#94a3b8")}; border-radius:9999px;')
                                ui.label(f'{proba} %').classes('text-sm font-bold text-gray-700').style('width:55px; text-align:right')
                        ui.separator().classes('my-3')
                        ui.label('Recommandations').classes('font-bold text-gray-700 mb-2')
                        rec_color = ('bg-red-50 border-red-200' if diag == 'Malin' else
                                     'bg-orange-50 border-orange-200' if diag == 'Benin' else
                                     'bg-green-50 border-green-200')
                        with ui.card().classes(f'w-full rounded-xl p-4 border {rec_color}'):
                            for rec in recommandations.get(diag, []):
                                ui.label(rec).classes('text-sm text-gray-700 mb-1')
                    ui.notify(f'Diagnostic : {diag} ({conf}%)', type='positive')
                except Exception as ex:
                    ui.notify(f'Erreur analyse : {str(ex)}', type='negative')

            ui.button('🔬 Analyser avec IA', icon='smart_toy', on_click=lancer_analyse).props('no-caps').classes('w-full bg-purple-600 text-white mt-3')

            def valider_et_sauvegarder():
                if not patient_input.value:
                    ui.notify('Sélectionnez un patient', type='warning'); return
                if file_data[1] is None:
                    ui.notify("Chargez d'abord une image", type='warning'); return
                if file_data[2] is None:
                    ui.notify("Lancez l'analyse IA avant de sauvegarder", type='warning'); return

                sel_patient = next((p for p in patients if f"{p['nom']} {p['prenom']}" == patient_input.value), None)
                if not sel_patient:
                    ui.notify('Patient introuvable', type='warning'); return

                id_scanner = add_scanner(
                    patient_id=sel_patient['id'],
                    date_scanner=datetime.now().strftime('%Y-%m-%d'),
                    description=desc_input.value or 'Scanner',
                    file_path=file_data[1]
                )
                if not id_scanner:
                    ui.notify('Erreur sauvegarde scanner', type='negative'); return

                result       = file_data[2]
                diag         = result['diagnostic']
                probas       = result['probabilites']
                proba_cancer = probas.get('Malin', 0) / 100
                stade        = diag if diag in ['Benin', 'Malin'] else 'Normal'
                urgence      = 'Urgent' if diag == 'Malin' and result['confiance'] > 80 else 'Normal'

                id_resultat = add_resultat(id_scanner=id_scanner, proba_cancer=proba_cancer, stade_cancer=stade, urgence=urgence)
                if not id_resultat:
                    ui.notify('Erreur sauvegarde résultat', type='negative'); return

                ui.notify(f'✓ Sauvegardé ! Diagnostic : {diag} ({result["confiance"]}%)', type='positive')
                dialog.close()
                reload_data()
                refresh_recents()
                refresh_cards()

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')
                ui.button('Valider et Sauvegarder', icon='save', on_click=valider_et_sauvegarder).props('no-caps').classes('bg-blue-600 text-white')

        dialog.open()

    # ── Rendu examens récents ─────────────────────────────────────
    def render_recents():
        recents = state['scanners_data'][:3]
        if not recents:
            ui.label('Aucun examen récent').classes('text-gray-400 text-sm')
            return
        with ui.row().classes('gap-4 flex-wrap w-full'):
            for s in recents:
                with ui.card().classes('flex-1 min-w-[200px] shadow rounded-xl p-4 border border-gray-100'):
                    with ui.row().classes('items-center gap-3 mb-2'):
                        with ui.element('div').classes('w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center'):
                            ui.icon('person', size='20px', color='#2563eb')
                        with ui.column().classes('gap-0'):
                            ui.label(s.get('patient', '—')).classes('font-semibold text-gray-800 text-sm')
                            ui.label(str(s.get('date', '—'))[:10]).classes('text-xs text-gray-400')
                    ui.separator()
                    with ui.row().classes('items-center justify-between mt-2'):
                        ui.label(s.get('type', '—')).classes('text-sm text-gray-600')
                        def make_view_recent(examen):
                            def click(): open_scanner_image_dialog(examen)
                            return click
                        ui.button('', icon='visibility', on_click=make_view_recent(s)).props('flat round dense').classes('text-blue-600')

    def refresh_recents():
        if state['recents_container']:
            state['recents_container'].clear()
            with state['recents_container']:
                render_recents()

    # ── Rendu cards patients ──────────────────────────────────────
    def render_cards(search=''):
        groupes = get_examens_par_patient(search)
        if not groupes:
            with ui.column().classes('items-center py-10 w-full gap-3'):
                ui.icon('search_off', size='48px', color='grey')
                ui.label('Aucun patient trouvé').classes('text-gray-400 text-lg')
            return
        with ui.grid(columns=3).classes('w-full gap-4'):
            for patient_name, examens in groupes.items():
                dernier = examens[0]
                nb      = len(examens)
                with ui.card().classes('shadow rounded-xl p-4 border border-gray-100 hover:shadow-lg transition-all'):
                    with ui.row().classes('items-center gap-3 mb-3'):
                        with ui.element('div').classes('w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center flex-shrink-0'):
                            ui.icon('person', size='24px', color='#2563eb')
                        with ui.column().classes('gap-0 flex-1'):
                            ui.label(patient_name).classes('font-bold text-gray-800')
                            ui.label(f'{nb} examen(s)').classes('text-xs text-gray-400')
                    ui.separator()
                    with ui.column().classes('gap-1 mt-2'):
                        ui.label('Dernier examen').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        with ui.row().classes('items-center gap-2'):
                            ui.icon('calendar_today', size='14px', color='grey')
                            ui.label(str(dernier.get('date', '—'))[:10]).classes('text-sm text-gray-600')
                        with ui.row().classes('items-center gap-2'):
                            ui.icon('scanner', size='14px', color='grey')
                            ui.label(dernier.get('type', '—')).classes('text-sm text-gray-600')

                    def make_click(pname, pexamens):
                        def click(): open_patient_examens_dialog(pname, pexamens)
                        return click

                    ui.button('Voir examens', icon='folder_open', on_click=make_click(patient_name, examens)).props('no-caps outline').classes('w-full mt-3 text-blue-600 rounded-xl')

    def refresh_cards():
        if state['cards_container']:
            state['cards_container'].clear()
            with state['cards_container']:
                render_cards(state['search'])

    # ══════════════════════════════════════════════════════════════
    # UI PRINCIPALE
    # ══════════════════════════════════════════════════════════════
    with ui.column().classes('p-6 gap-6 w-full'):

        with ui.row().classes('items-center justify-between w-full'):
            ui.label('Examens Scanner').classes('text-2xl font-bold text-gray-800')
            ui.button('+ Nouvel Examen', icon='add', on_click=open_add_dialog).props('no-caps').classes('bg-green-600 text-white rounded-xl')

        # Stats
        total       = len(state['scanners_data'])
        nb_patients = len(set(s.get('patient', '') for s in state['scanners_data']))

        with ui.row().classes('gap-4 flex-wrap'):
            for label, count, color, border in [
                ('Total scans', total,       'text-blue-600',   'border-blue-400'),
                ('Patients',    nb_patients, 'text-purple-600', 'border-purple-400'),
            ]:
                with ui.card().classes(f'flex-1 min-w-[130px] shadow rounded-xl p-4 border-l-4 {border}'):
                    ui.label(label).classes('text-sm text-gray-500')
                    ui.label(str(count)).classes(f'text-3xl font-bold {color}')

        # Examens récents
        ui.label('Examens récents').classes('text-lg font-semibold')
        state['recents_container'] = ui.column().classes('w-full')
        with state['recents_container']:
            render_recents()

        # Barre de recherche sophistiquée
        ui.label('Examens par patient').classes('text-lg font-semibold mt-2')

        with ui.card().classes('w-full shadow-sm rounded-xl p-3 border border-gray-100'):
            with ui.row().classes('items-center gap-3 w-full'):
                ui.icon('search', size='24px', color='#93c5fd')
                search_input = ui.input(
                    placeholder='Rechercher par nom du patient...',
                ).props('borderless dense').classes('flex-1')
                ui.icon('tune', size='20px', color='#94a3b8')

            with ui.row().classes('gap-2 mt-2 flex-wrap'):
                ui.label('Filtres rapides :').classes('text-xs text-gray-400 self-center')
                patients_list = list(set(s.get('patient', '') for s in state['scanners_data']))
                for p in patients_list[:5]:
                    first_name = p.split(' ')[0] if p else ''
                    def make_chip(name):
                        def click():
                            search_input.value = name
                            state['search']    = name
                            refresh_cards()
                        return click
                    ui.chip(first_name, on_click=make_chip(p)).props('outline clickable color=primary').classes('text-xs')

                def clear_search():
                    search_input.value = ''
                    state['search']    = ''
                    refresh_cards()

                ui.chip('Tous', on_click=clear_search).props('outline clickable color=grey').classes('text-xs')

        def on_search(e):
            state['search'] = e.value or ''
            refresh_cards()

        search_input.on('input', on_search)

        # Cards patients
        state['cards_container'] = ui.column().classes('w-full mt-2')
        with state['cards_container']:
            render_cards()