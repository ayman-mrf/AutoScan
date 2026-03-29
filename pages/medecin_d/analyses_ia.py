from nicegui import ui
from conxBD import get_resultats_with_details, update_observations
from datetime import datetime


def show_analyses_ia():

    state = {'resultats': [], 'filtre': 'Tous', 'container': None}

    def load():
        state['resultats'] = get_resultats_with_details() or []

    load()

    def get_filtered():
        if state['filtre'] == 'Tous':
            return state['resultats']
        elif state['filtre'] == 'Malin':
            return [r for r in state['resultats'] if float(r.get('proba_cancer') or 0) > 0.7]
        elif state['filtre'] == 'Normal':
            return [r for r in state['resultats'] if float(r.get('proba_cancer') or 0) <= 0.7]
        elif state['filtre'] == 'Urgent':
            return [r for r in state['resultats'] if r.get('urgence') == 'Urgent']
        return state['resultats']

    def get_diag(proba):
        if proba is None: return 'En attente'
        p = float(proba)
        if p > 0.7: return 'Malin'
        if p > 0.3: return 'Bénin'
        return 'Normal'

    # ── Dialogue détail ───────────────────────────────────────────
    def open_detail_dialog(r: dict):
        proba   = float(r.get('proba_cancer') or 0)
        diag    = get_diag(r.get('proba_cancer'))
        date_str = datetime.now().strftime('%d/%m/%Y')

        with ui.dialog() as dialog, ui.card().classes('w-[700px]').style('max-height:90vh; overflow-y:auto;'):

            with ui.row().classes('items-center justify-between w-full mb-4'):
                with ui.row().classes('items-center gap-3'):
                    ui.icon('biotech', size='28px', color='#2563eb')
                    ui.label('Détails Analyse IA').classes('text-xl font-bold text-gray-800')
                ui.label(f"Généré le {date_str}").classes('text-sm text-gray-400')

            ui.separator()

            # Infos patient
            with ui.card().classes('w-full bg-gray-50 rounded-xl p-4 mt-4 mb-3'):
                ui.label('PATIENT').classes('text-xs font-bold text-gray-400 tracking-widest mb-3')
                with ui.grid(columns=3).classes('w-full gap-3'):
                    for label, val in [
                        ('Nom',     r.get('patient', '—')),
                        ('Âge',     str(r.get('age', '—'))),
                        ('Sexe',    r.get('sexe', '—')),
                        ('CIN',     r.get('cin', '—')),
                        ('Examen',  r.get('type_examen', '—')),
                        ('Date',    str(r.get('date_scanner', '—'))[:10]),
                    ]:
                        with ui.column().classes('gap-0'):
                            ui.label(label).classes('text-xs text-gray-400')
                            ui.label(str(val)).classes('font-medium text-gray-800 text-sm')

            # Résultats IA
            diag_color = ('bg-red-50 border-red-200 text-red-700'    if diag == 'Malin' else
                          'bg-orange-50 border-orange-200 text-orange-700' if diag == 'Bénin' else
                          'bg-green-50 border-green-200 text-green-700')

            with ui.card().classes(f'w-full rounded-xl p-4 border mb-3 {diag_color}'):
                ui.label('RÉSULTATS IA').classes('text-xs font-bold uppercase tracking-widest opacity-60 mb-3')
                with ui.grid(columns=3).classes('w-full gap-3'):
                    color_p = 'text-red-600' if proba > 0.7 else 'text-green-600'
                    for label, val, color in [
                        ('Probabilité cancer', f"{round(proba*100, 1)} %", color_p),
                        ('Stade',              r.get('stade_cancer', '—') or '—', 'font-bold'),
                        ('Urgence',            r.get('urgence', '—') or '—', 'text-orange-600' if r.get('urgence') == 'Urgent' else ''),
                    ]:
                        with ui.column().classes('gap-0'):
                            ui.label(label).classes('text-xs opacity-60 font-bold uppercase')
                            ui.label(val).classes(f'text-2xl font-bold {color}')

            # Barre probabilité visuelle
            with ui.column().classes('w-full mb-3 gap-2'):
                ui.label('Probabilité cancer').classes('text-sm font-semibold text-gray-600')
                with ui.element('div').classes('w-full rounded-full').style('background:#e5e7eb; height:14px;'):
                    bar_color = '#ef4444' if proba > 0.7 else '#f97316' if proba > 0.3 else '#22c55e'
                    ui.element('div').style(
                        f'height:14px; width:{proba*100}%; max-width:100%;'
                        f'background:{bar_color}; border-radius:9999px; transition:width 0.5s;'
                    )
                with ui.row().classes('justify-between w-full'):
                    ui.label('0%').classes('text-xs text-gray-400')
                    ui.label(f'{round(proba*100,1)}%').classes('text-xs font-bold text-gray-700')
                    ui.label('100%').classes('text-xs text-gray-400')

            # Recommandations
            recommandations = {
                'Malin':  ['🔴 Consultation urgente en oncologie', '🔬 Biopsie recommandée', '📋 Bilan d\'extension nécessaire', '📅 Scanner de contrôle dans 2 semaines'],
                'Bénin':  ['🟡 Surveillance radiologique recommandée', '📅 Contrôle dans 3-6 mois', '✅ Pas de traitement immédiat'],
                'Normal': ['✅ Aucun suivi particulier', '📅 Contrôle annuel recommandé', '👍 Résultat rassurant'],
            }
            rec_color = ('bg-red-50 border-red-200' if diag == 'Malin' else
                         'bg-orange-50 border-orange-200' if diag == 'Bénin' else
                         'bg-green-50 border-green-200')
            with ui.card().classes(f'w-full rounded-xl p-4 border {rec_color} mb-3'):
                ui.label('RECOMMANDATIONS').classes('text-xs font-bold text-gray-400 tracking-widest mb-2')
                for rec in recommandations.get(diag, []):
                    ui.label(rec).classes('text-sm text-gray-700 mb-1')

            # Observations
            ui.label('OBSERVATIONS MÉDICALES').classes('text-xs font-bold text-gray-400 tracking-widest mb-2')
            obs_input = ui.textarea(
                value=r.get('observations', '') or '',
                placeholder='Rédigez vos observations...'
            ).props('outlined').classes('w-full').style('min-height:100px')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Fermer', on_click=dialog.close).props('flat no-caps')

                def save_obs():
                    update_observations(r['id_resultat'], obs_input.value)
                    ui.notify('Observations sauvegardées', type='positive')
                    dialog.close()
                    refresh()

                ui.button('Sauvegarder observations', icon='save', on_click=save_obs).props('no-caps').classes('bg-blue-600 text-white')

        dialog.open()

    def refresh():
        load()
        if state['container']:
            state['container'].clear()
            with state['container']:
                render_content()

    def render_content():
        rows = get_filtered()

        if not rows:
            with ui.column().classes('items-center py-10 w-full gap-3'):
                ui.icon('biotech', size='56px', color='grey')
                ui.label('Aucune analyse disponible').classes('text-gray-400 text-lg')
            return

        for r in rows:
            proba = float(r.get('proba_cancer') or 0)
            diag  = get_diag(r.get('proba_cancer'))

            border = ('border-red-200'    if diag == 'Malin'  else
                      'border-orange-200' if diag == 'Bénin'  else
                      'border-green-200')
            bg     = ('bg-red-50'    if diag == 'Malin'  else
                      'bg-orange-50' if diag == 'Bénin'  else
                      'bg-green-50')

            with ui.card().classes(f'w-full shadow rounded-xl p-4 border-l-4 {border} mb-3'):
                with ui.row().classes('items-center justify-between w-full'):

                    # Infos patient
                    with ui.row().classes('items-center gap-4'):
                        with ui.element('div').classes(f'w-12 h-12 rounded-full {bg} flex items-center justify-center'):
                            ui.icon('person', size='24px', color='#2563eb')
                        with ui.column().classes('gap-0'):
                            ui.label(r.get('patient', '—')).classes('font-bold text-gray-800')
                            ui.label(f"Examen : {r.get('type_examen','—')} • {str(r.get('date_scanner','—'))[:10]}").classes('text-xs text-gray-400')

                    # Diagnostic badge
                    with ui.column().classes('items-center gap-1'):
                        ui.label('DIAGNOSTIC').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        diag_color = ('bg-red-500' if diag == 'Malin' else
                                      'bg-orange-500' if diag == 'Bénin' else
                                      'bg-green-500')
                        ui.label(diag).classes(f'px-4 py-1 rounded-full text-white font-bold text-sm {diag_color}')

                    # Probabilité
                    with ui.column().classes('items-center gap-1'):
                        ui.label('PROBABILITÉ').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        color = 'text-red-600' if proba > 0.7 else 'text-green-600'
                        ui.label(f'{round(proba*100,1)} %').classes(f'text-2xl font-bold {color}')

                    # Urgence
                    with ui.column().classes('items-center gap-1'):
                        ui.label('URGENCE').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        urgence = r.get('urgence', 'Normal') or 'Normal'
                        u_color = 'red' if urgence == 'Urgent' else 'grey'
                        ui.badge(urgence, color=u_color)

                    # Observations
                    with ui.column().classes('items-center gap-1'):
                        ui.label('OBS.').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        has_obs = bool(r.get('observations'))
                        ui.icon('check_circle' if has_obs else 'radio_button_unchecked',
                                size='24px', color='green' if has_obs else 'grey')

                    # Bouton détail
                    def make_click(result):
                        def click(): open_detail_dialog(result)
                        return click

                    ui.button('Voir détails', icon='visibility', on_click=make_click(r)).props('no-caps outline').classes('text-blue-600 rounded-xl')

    # ══════════════════════════════════════════════════════════════
    # UI PRINCIPALE
    # ══════════════════════════════════════════════════════════════
    with ui.column().classes('p-6 gap-6 w-full'):

        with ui.row().classes('items-center justify-between w-full'):
            ui.label('Analyses IA').classes('text-2xl font-bold')
            ui.button('Actualiser', icon='refresh', on_click=refresh).props('no-caps outline').classes('text-blue-600 rounded-xl')

        # Cartes résumé
        total    = len(state['resultats'])
        malins   = len([r for r in state['resultats'] if float(r.get('proba_cancer') or 0) > 0.7])
        normaux  = total - malins
        urgents  = len([r for r in state['resultats'] if r.get('urgence') == 'Urgent'])
        avec_obs = len([r for r in state['resultats'] if r.get('observations')])

        with ui.row().classes('gap-4 flex-wrap'):
            for label, count, color, border in [
                ('Total analyses', total,    'text-blue-600',   'border-blue-400'),
                ('Malins',         malins,   'text-red-600',    'border-red-400'),
                ('Normaux',        normaux,  'text-green-600',  'border-green-400'),
                ('Urgents',        urgents,  'text-orange-600', 'border-orange-400'),
                ('Avec observations', avec_obs, 'text-purple-600', 'border-purple-400'),
            ]:
                with ui.card().classes(f'flex-1 min-w-[130px] shadow rounded-xl p-4 border-l-4 {border}'):
                    ui.label(label).classes('text-sm text-gray-500')
                    ui.label(str(count)).classes(f'text-3xl font-bold {color}')

        # Filtres
        with ui.row().classes('gap-2 flex-wrap'):
            for f in ['Tous', 'Malin', 'Normal', 'Urgent']:
                def make_filtre(fi):
                    def click():
                        state['filtre'] = fi
                        refresh()
                    is_active = fi == state['filtre']
                    ui.button(fi, on_click=click).props('no-caps' if is_active else 'no-caps outline').classes(
                        'rounded-xl bg-blue-600 text-white' if is_active else 'rounded-xl text-blue-600 border-blue-300'
                    )
                make_filtre(f)

        # Liste analyses
        state['container'] = ui.column().classes('w-full')
        with state['container']:
            render_content()