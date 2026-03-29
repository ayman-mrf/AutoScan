from nicegui import ui, app
from conxBD import get_resultats_with_details, update_observations, get_stats_resultats, update_traitement
from datetime import datetime
import os


def generate_pdf(rapport: dict, med_nom: str) -> str:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT

        output_dir = 'uploads/rapports'
        os.makedirs(output_dir, exist_ok=True)
        patient_name = rapport.get('patient', 'inconnu').replace(' ', '_')
        filename     = f"rapport_{patient_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath     = os.path.join(output_dir, filename)

        doc    = SimpleDocTemplate(filepath, pagesize=A4,
                                   rightMargin=2*cm, leftMargin=2*cm,
                                   topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        story  = []

        BLUE  = colors.HexColor('#2563eb')
        RED   = colors.HexColor('#dc2626')
        GREEN = colors.HexColor('#16a34a')
        GRAY  = colors.HexColor('#6b7280')
        LIGHT = colors.HexColor('#f3f4f6')
        TEAL  = colors.HexColor('#0d9488')

        proba           = float(rapport.get('proba_cancer') or 0)
        resultat        = 'Anormal' if proba > 0.7 else 'Normal'
        stade           = rapport.get('stade_cancer', '—') or '—'
        urgence         = rapport.get('urgence', 'Normal') or 'Normal'
        traitement_text = rapport.get('traitement', '') or 'Aucun traitement prescrit.'

        # En-tête
        header_data = [[
            Paragraph('<font color="#2563eb"><b>AutoScan Pro</b></font><br/>'
                      '<font size="9" color="#6b7280">Intelligence Médicale IA</font>', styles['Normal']),
            Paragraph(f'<font size="9" color="#6b7280">Rapport généré le<br/>'
                      f'<b>{datetime.now().strftime("%d/%m/%Y à %H:%M")}</b></font>',
                      ParagraphStyle('right', parent=styles['Normal'], alignment=TA_RIGHT))
        ]]
        ht = Table(header_data, colWidths=[10*cm, 7*cm])
        ht.setStyle(TableStyle([
            ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
            ('LINEBELOW',     (0,0), (-1,0),  1, BLUE),
            ('BOTTOMPADDING', (0,0), (-1,0),  10),
        ]))
        story.append(ht)
        story.append(Spacer(1, 0.5*cm))

        # Titre
        story.append(Paragraph('<font size="18" color="#111827"><b>RAPPORT MÉDICAL</b></font>',
            ParagraphStyle('title', parent=styles['Normal'], alignment=TA_CENTER)))
        story.append(Spacer(1, 0.4*cm))

        # Infos patient
        story.append(Paragraph('<b>INFORMATIONS PATIENT</b>',
            ParagraphStyle('s', parent=styles['Normal'], textColor=BLUE, fontSize=10, spaceBefore=10)))
        story.append(HRFlowable(width='100%', thickness=1, color=BLUE))
        story.append(Spacer(1, 0.2*cm))
        pt = Table([
            ['Patient',   rapport.get('patient', '—'),    'Âge',   str(rapport.get('age', '—'))],
            ['Sexe',      rapport.get('sexe', '—'),        'CIN',   rapport.get('cin', '—') or '—'],
            ['Type exam', rapport.get('type_examen', '—'), 'Date',  str(rapport.get('date_scanner', '—'))[:10]],
        ], colWidths=[3.5*cm, 5.5*cm, 3.5*cm, 5*cm])
        pt.setStyle(TableStyle([
            ('BACKGROUND',     (0,0), (0,-1), LIGHT),
            ('BACKGROUND',     (2,0), (2,-1), LIGHT),
            ('FONTNAME',       (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTNAME',       (2,0), (2,-1), 'Helvetica-Bold'),
            ('FONTSIZE',       (0,0), (-1,-1), 9),
            ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor('#f9fafb')]),
            ('PADDING',        (0,0), (-1,-1), 6),
        ]))
        story.append(pt)
        story.append(Spacer(1, 0.4*cm))

        # Résultats IA
        story.append(Paragraph('<b>RÉSULTATS ANALYSE IA</b>',
            ParagraphStyle('s', parent=styles['Normal'], textColor=BLUE, fontSize=10, spaceBefore=10)))
        story.append(HRFlowable(width='100%', thickness=1, color=BLUE))
        story.append(Spacer(1, 0.2*cm))
        res_color = RED if proba > 0.7 else GREEN
        iat = Table([
            ['Probabilité cancer', f"{round(proba*100,1)} %", 'Résultat global', resultat],
            ['Stade',              stade,                      'Urgence',         urgence],
        ], colWidths=[3.5*cm, 5.5*cm, 3.5*cm, 5*cm])
        iat.setStyle(TableStyle([
            ('BACKGROUND',     (0,0), (0,-1), LIGHT),
            ('BACKGROUND',     (2,0), (2,-1), LIGHT),
            ('FONTNAME',       (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTNAME',       (2,0), (2,-1), 'Helvetica-Bold'),
            ('FONTNAME',       (1,0), (1,0),  'Helvetica-Bold'),
            ('TEXTCOLOR',      (1,0), (1,0),  res_color),
            ('TEXTCOLOR',      (3,0), (3,0),  res_color),
            ('FONTSIZE',       (0,0), (-1,-1), 9),
            ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor('#f9fafb')]),
            ('PADDING',        (0,0), (-1,-1), 6),
        ]))
        story.append(iat)
        story.append(Spacer(1, 0.4*cm))

        # Traitement
        story.append(Paragraph('<b>TRAITEMENT PRESCRIT</b>',
            ParagraphStyle('s', parent=styles['Normal'], textColor=TEAL, fontSize=10, spaceBefore=10)))
        story.append(HRFlowable(width='100%', thickness=1, color=TEAL))
        story.append(Spacer(1, 0.2*cm))
        tt = Table([[Paragraph(traitement_text,
                    ParagraphStyle('t', parent=styles['Normal'], fontSize=9))]],
                   colWidths=[17*cm])
        tt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f0fdfa')),
            ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#99f6e4')),
            ('PADDING',    (0,0), (-1,-1), 8),
        ]))
        story.append(tt)
        story.append(Spacer(1, 0.4*cm))

        # Recommandations
        story.append(Paragraph('<b>RECOMMANDATIONS</b>',
            ParagraphStyle('s', parent=styles['Normal'], textColor=BLUE, fontSize=10, spaceBefore=10)))
        story.append(HRFlowable(width='100%', thickness=1, color=BLUE))
        story.append(Spacer(1, 0.2*cm))
        recommandations = {
            'Malin':  ['Consultation urgente en oncologie', 'Biopsie recommandée',
                       "Bilan d'extension nécessaire", 'Scanner de contrôle dans 2 semaines',
                       'Discussion thérapeutique multidisciplinaire'],
            'Benin':  ['Surveillance radiologique recommandée', 'Contrôle dans 3 à 6 mois',
                       'Pas de traitement immédiat', 'Suivi clinique conseillé'],
            'Normal': ['Aucun suivi particulier', 'Contrôle annuel recommandé', 'Résultat rassurant'],
        }
        diag_key = stade if stade in recommandations else ('Malin' if proba > 0.7 else 'Normal')
        for rec in recommandations.get(diag_key, []):
            story.append(Paragraph(f'• {rec}',
                ParagraphStyle('r', parent=styles['Normal'], fontSize=9, leftIndent=10, spaceBefore=4)))
        story.append(Spacer(1, 0.4*cm))

        # Observations
        obs = rapport.get('observations', '') or 'Aucune observation rédigée.'
        story.append(Paragraph('<b>OBSERVATIONS MÉDICALES</b>',
            ParagraphStyle('s', parent=styles['Normal'], textColor=BLUE, fontSize=10, spaceBefore=10)))
        story.append(HRFlowable(width='100%', thickness=1, color=BLUE))
        story.append(Spacer(1, 0.2*cm))
        ot = Table([[Paragraph(obs, ParagraphStyle('o', parent=styles['Normal'], fontSize=9))]],
                   colWidths=[17*cm])
        ot.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), LIGHT),
            ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('PADDING',    (0,0), (-1,-1), 8),
        ]))
        story.append(ot)
        story.append(Spacer(1, 0.8*cm))

        # Signature
        st = Table([['', Paragraph(
            f'<b>{med_nom}</b><br/>'
            f'<font size="9" color="#6b7280">Médecin Radiologue</font><br/>'
            f'<font size="9" color="#6b7280">{datetime.now().strftime("%d/%m/%Y")}</font>',
            ParagraphStyle('sig', parent=styles['Normal'], alignment=TA_CENTER)
        )]], colWidths=[10*cm, 7*cm])
        st.setStyle(TableStyle([
            ('LINEABOVE',  (1,0), (1,0), 1, GRAY),
            ('TOPPADDING', (1,0), (1,0), 6),
        ]))
        story.append(st)

        doc.build(story)
        return filepath

    except Exception as ex:
        print(f"Erreur génération PDF: {ex}")
        return None


def show_rapports():

    med_nom = f"Dr. {app.user_state.get('nom', '')} {app.user_state.get('prenom', '')}"
    state   = {'rapports': [], 'filtre': 'Tous', 'table_container': None}

    def load_rapports():
        state['rapports'] = get_resultats_with_details() or []

    load_rapports()

    def get_resultat_label(proba):
        if proba is None: return 'En attente'
        return 'Anormal' if float(proba) > 0.7 else 'Normal'

    def get_filtered():
        if state['filtre'] == 'Tous':
            return state['rapports']
        return [r for r in state['rapports'] if get_resultat_label(r['proba_cancer']) == state['filtre']]

    def refresh_table():
        load_rapports()
        if state['table_container']:
            state['table_container'].clear()
            with state['table_container']:
                render_table()

    # ── Dialogue Observations ─────────────────────────────────────
    def open_observations_dialog(rapport: dict):
        with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
            ui.label(f"Observations — {rapport['patient']}").classes('text-xl font-bold mb-4')

            with ui.row().classes('gap-4 w-full mb-4'):
                with ui.column().classes('gap-1'):
                    ui.label('Date examen').classes('text-xs text-gray-400')
                    ui.label(str(rapport.get('date_scanner', '—'))[:10]).classes('font-medium')
                with ui.column().classes('gap-1'):
                    ui.label('Type').classes('text-xs text-gray-400')
                    ui.label(rapport.get('type_examen', '—')).classes('font-medium')
                with ui.column().classes('gap-1'):
                    ui.label('Probabilité').classes('text-xs text-gray-400')
                    proba = float(rapport.get('proba_cancer') or 0)
                    color = 'text-red-600' if proba > 0.7 else 'text-green-600'
                    ui.label(f"{round(proba * 100, 1)} %").classes(f'font-bold {color}')

            obs_input = ui.textarea(
                label='Observations médicales',
                value=rapport.get('observations', '') or '',
                placeholder='Rédigez vos observations...'
            ).props('outlined').classes('w-full').style('min-height:150px')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_obs():
                    update_observations(rapport['id_resultat'], obs_input.value)
                    rapport['observations'] = obs_input.value
                    ui.notify('Observations sauvegardées', type='positive')
                    dialog.close()
                    refresh_table()

                ui.button('Enregistrer', icon='save', on_click=save_obs).props('no-caps').classes('bg-blue-600 text-white')
        dialog.open()

    # ── Dialogue Traitement ───────────────────────────────────────
    def open_traitement_dialog(rapport: dict):
        proba = float(rapport.get('proba_cancer') or 0)
        diag  = 'Malin' if proba > 0.7 else 'Benin' if proba > 0.3 else 'Normal'

        suggestions = {
            'Malin': [
                'Chimiothérapie adjuvante',
                'Radiothérapie externe',
                'Chirurgie d\'exérèse',
                'Immunothérapie',
                'Thérapie ciblée',
                'Chimio + Radiothérapie combinées',
                'Soins palliatifs',
            ],
            'Benin': [
                'Surveillance active',
                'Exérèse chirurgicale simple',
                'Traitement médical conservateur',
                'Réévaluation dans 6 mois',
            ],
            'Normal': [
                'Aucun traitement nécessaire',
                'Suivi annuel recommandé',
                'Bilan de contrôle dans 12 mois',
            ],
        }

        with ui.dialog() as dialog, ui.card().classes('w-[600px]'):
            with ui.row().classes('items-center gap-3 mb-4'):
                ui.icon('medical_services', size='28px', color='#0d9488')
                ui.label(f"Traitement — {rapport['patient']}").classes('text-xl font-bold')

            # Infos diagnostic
            proba_color = 'text-red-600' if proba > 0.7 else 'text-orange-500' if proba > 0.3 else 'text-green-600'
            diag_bg     = 'bg-red-50 border-red-200' if proba > 0.7 else 'bg-orange-50 border-orange-200' if proba > 0.3 else 'bg-green-50 border-green-200'

            with ui.card().classes(f'w-full rounded-xl p-3 border {diag_bg} mb-4'):
                with ui.row().classes('items-center justify-between'):
                    with ui.column().classes('gap-0'):
                        ui.label('DIAGNOSTIC').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        ui.label(diag).classes(f'text-xl font-bold {proba_color}')
                    with ui.column().classes('items-end gap-0'):
                        ui.label('PROBABILITÉ').classes('text-xs font-bold text-gray-400 uppercase tracking-wide')
                        ui.label(f'{round(proba*100,1)} %').classes(f'text-xl font-bold {proba_color}')

            # Champ texte libre
            traitement_input = ui.textarea(
                label='Traitement prescrit',
                value=rapport.get('traitement', '') or '',
                placeholder='Décrivez le traitement prescrit...'
            ).props('outlined').classes('w-full').style('min-height:100px')

            # Liste déroulante suggestions
            ui.separator().classes('my-3')
            ui.label('Ajouter depuis les suggestions :').classes('text-xs text-gray-500 font-semibold mb-2')

            with ui.row().classes('items-center gap-2 w-full'):
                suggestion_select = ui.select(
                    label='Choisir un traitement suggéré',
                    options=suggestions.get(diag, []),
                ).props('outlined dense').classes('flex-1')

                def ajouter_suggestion():
                    if suggestion_select.value:
                        current = traitement_input.value or ''
                        sep     = '\n' if current.strip() else ''
                        traitement_input.value = (current + sep + suggestion_select.value).strip()
                        suggestion_select.value = None

                ui.button('Ajouter', icon='add', on_click=ajouter_suggestion).props('no-caps').classes('bg-teal-600 text-white rounded-xl')

            # Bouton effacer
            ui.button('Effacer tout', icon='clear',
                on_click=lambda: setattr(traitement_input, 'value', '')
            ).props('flat no-caps dense').classes('text-red-400 text-xs mt-1')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Annuler', on_click=dialog.close).props('flat no-caps')

                def save_traitement():
                    update_traitement(rapport['id_resultat'], traitement_input.value)
                    rapport['traitement'] = traitement_input.value
                    ui.notify('Traitement sauvegardé', type='positive')
                    dialog.close()
                    refresh_table()

                ui.button('Enregistrer', icon='save', on_click=save_traitement).props('no-caps').classes('bg-teal-600 text-white')

        dialog.open()

    # ── Dialogue Détail ───────────────────────────────────────────
    def open_detail_dialog(rapport: dict):
        proba    = float(rapport.get('proba_cancer') or 0)
        resultat = 'Anormal' if proba > 0.7 else 'Normal'
        stade    = rapport.get('stade_cancer', '—') or '—'
        date_str = datetime.now().strftime('%d/%m/%Y')

        with ui.dialog() as dialog, ui.card().classes('w-[700px]').style('max-height:90vh; overflow-y:auto;'):
            with ui.row().classes('w-full items-center justify-between mb-4'):
                with ui.row().classes('items-center gap-3'):
                    ui.icon('description', size='28px', color='#2563eb')
                    ui.label('Rapport Médical').classes('text-xl font-bold text-gray-800')
                ui.label(f"Généré le {date_str}").classes('text-sm text-gray-400')

            ui.separator()

            with ui.card().classes('w-full bg-gray-50 rounded-xl p-4 mt-4 mb-4'):
                ui.label('INFORMATIONS PATIENT').classes('text-xs font-bold text-gray-400 tracking-widest mb-3')
                with ui.grid(columns=3).classes('w-full gap-3'):
                    for label, val in [
                        ('Patient', rapport.get('patient', '—')),
                        ('Âge',     str(rapport.get('age', '—'))),
                        ('Sexe',    rapport.get('sexe', '—')),
                        ('CIN',     rapport.get('cin', '—')),
                        ('Examen',  rapport.get('type_examen', '—')),
                        ('Date',    str(rapport.get('date_scanner', '—'))[:10]),
                    ]:
                        with ui.column().classes('gap-0'):
                            ui.label(label).classes('text-xs text-gray-400')
                            ui.label(str(val)).classes('font-medium text-gray-800 text-sm')

            res_bg = 'background:#fef2f2;' if resultat == 'Anormal' else 'background:#f0fdf4;'
            with ui.card().classes('w-full rounded-xl p-4 mb-4').style(res_bg):
                ui.label('RÉSULTATS ANALYSE IA').classes('text-xs font-bold text-gray-400 tracking-widest mb-3')
                with ui.grid(columns=3).classes('w-full gap-3'):
                    color_proba = 'text-red-600' if proba > 0.7 else 'text-green-600'
                    for label, val, color in [
                        ('Probabilité cancer', f"{round(proba*100,1)} %", color_proba),
                        ('Stade',              stade,                     'text-gray-800'),
                        ('Urgence',            rapport.get('urgence','—') or '—',
                         'text-orange-600' if rapport.get('urgence') == 'Urgent' else 'text-gray-800'),
                    ]:
                        with ui.column().classes('gap-0'):
                            ui.label(label).classes('text-xs text-gray-400')
                            ui.label(val).classes(f'font-bold text-lg {color}')

            result_color = 'bg-red-100 text-red-700 border-red-200' if resultat == 'Anormal' else 'bg-green-100 text-green-700 border-green-200'
            ui.label(f'Résultat global : {resultat}').classes(f'px-4 py-2 rounded-lg border font-bold {result_color} mb-4 inline-block')

            # Traitement
            traitement_text = rapport.get('traitement', '') or 'Aucun traitement prescrit.'
            ui.label('TRAITEMENT PRESCRIT').classes('text-xs font-bold text-gray-400 tracking-widest mb-2')
            with ui.card().classes('w-full bg-teal-50 rounded-xl p-4 mb-4 border border-teal-100'):
                with ui.row().classes('items-start gap-2'):
                    ui.icon('medical_services', size='18px', color='#0d9488')
                    ui.label(traitement_text).classes('text-sm text-gray-700').style('white-space:pre-wrap;')

            # Observations
            obs_text = rapport.get('observations', '') or 'Aucune observation rédigée.'
            ui.label('OBSERVATIONS MÉDICALES').classes('text-xs font-bold text-gray-400 tracking-widest mb-2')
            with ui.card().classes('w-full bg-gray-50 rounded-xl p-4 mb-4'):
                ui.label(obs_text).classes('text-sm text-gray-700').style('white-space:pre-wrap;')

            with ui.row().classes('w-full justify-end mt-2'):
                with ui.column().classes('items-center gap-1'):
                    ui.label(med_nom).classes('font-bold text-gray-800')
                    ui.label('Médecin Radiologue').classes('text-xs text-gray-400')
                    ui.label(date_str).classes('text-xs text-gray-400')

            ui.separator().classes('mt-4')

            with ui.row().classes('w-full justify-end gap-2 mt-4'):
                ui.button('Fermer', on_click=dialog.close).props('flat no-caps')
                ui.button('Traitement', icon='medical_services',
                    on_click=lambda: (dialog.close(), open_traitement_dialog(rapport))
                ).props('no-caps outline').classes('text-teal-600')
                ui.button('Observations', icon='edit',
                    on_click=lambda: (dialog.close(), open_observations_dialog(rapport))
                ).props('no-caps outline').classes('text-blue-600')
                ui.button('Exporter PDF', icon='picture_as_pdf',
                    on_click=lambda: telecharger_pdf(rapport)
                ).props('no-caps').classes('bg-red-600 text-white')

        dialog.open()

    # ── Télécharger PDF ───────────────────────────────────────────
    def telecharger_pdf(rapport: dict):
        print(f"=== Traitement dans rapport: '{rapport.get('traitement', '')}'===")
        ui.notify('Génération du PDF en cours...', type='info')
        filepath = generate_pdf(rapport, med_nom)
        if filepath and os.path.exists(filepath):
            filename = os.path.basename(filepath)
            ui.download(filepath, filename)
            ui.notify(f'✓ PDF téléchargé : {filename}', type='positive')
        else:
            ui.notify('Erreur lors de la génération du PDF', type='negative')

    # ── Tableau ───────────────────────────────────────────────────
    def render_table():
        rows = get_filtered()
        for r in rows:
            r['resultat']  = get_resultat_label(r['proba_cancer'])
            r['proba_pct'] = f"{round(float(r['proba_cancer'] or 0) * 100, 1)} %"

        columns = [
            {'name': 'date_resultat', 'label': 'Date',        'field': 'date_resultat', 'align': 'left',   'sortable': True},
            {'name': 'patient',       'label': 'Patient',     'field': 'patient',       'align': 'left',   'sortable': True},
            {'name': 'type_examen',   'label': 'Type',        'field': 'type_examen',   'align': 'left'},
            {'name': 'proba_pct',     'label': 'Probabilité', 'field': 'proba_pct',     'align': 'center'},
            {'name': 'stade_cancer',  'label': 'Stade',       'field': 'stade_cancer',  'align': 'center'},
            {'name': 'urgence',       'label': 'Urgence',     'field': 'urgence',       'align': 'center'},
            {'name': 'resultat',      'label': 'Résultat',    'field': 'resultat',      'align': 'center'},
            {'name': 'traitement',    'label': 'Traitement',  'field': 'traitement',    'align': 'center'},
            {'name': 'observations',  'label': 'Obs.',        'field': 'observations',  'align': 'center'},
            {'name': 'actions',       'label': 'Actions',     'field': 'actions',       'align': 'center'},
        ]

        table = ui.table(columns=columns, rows=rows, row_key='id_resultat').classes('w-full shadow rounded-xl')

        table.add_slot('body-cell-resultat', '''
            <q-td :props="props">
                <q-badge :color="props.value === 'Anormal' ? 'red' : props.value === 'Normal' ? 'green' : 'grey'"
                    :label="props.value" class="text-white text-xs px-2 py-1 rounded-full"/>
            </q-td>
        ''')
        table.add_slot('body-cell-urgence', '''
            <q-td :props="props">
                <q-badge :color="props.value === 'Urgent' ? 'red' : 'grey'"
                    :label="props.value || '—'" class="text-white text-xs px-2 py-1 rounded-full"/>
            </q-td>
        ''')
        table.add_slot('body-cell-traitement', '''
            <q-td :props="props">
                <q-icon :name="props.value ? 'medical_services' : 'add_circle_outline'"
                    :color="props.value ? 'teal' : 'grey'" size="20px"/>
            </q-td>
        ''')
        table.add_slot('body-cell-observations', '''
            <q-td :props="props">
                <q-icon :name="props.value ? 'check_circle' : 'radio_button_unchecked'"
                    :color="props.value ? 'green' : 'grey'" size="20px"/>
            </q-td>
        ''')
        table.add_slot('body-cell-actions', '''
            <q-td :props="props">
                <q-btn flat round dense icon="visibility"       color="blue"  size="sm" @click="$parent.$emit('voir',        props.row)" class="mr-1"/>
                <q-btn flat round dense icon="medical_services" color="teal"  size="sm" @click="$parent.$emit('traitement',  props.row)" class="mr-1"/>
                <q-btn flat round dense icon="edit"             color="green" size="sm" @click="$parent.$emit('obs',         props.row)" class="mr-1"/>
                <q-btn flat round dense icon="picture_as_pdf"   color="red"   size="sm" @click="$parent.$emit('telecharger', props.row)" />
            </q-td>
        ''')

        def find_rapport(id_):
            return next((r for r in state['rapports'] if r['id_resultat'] == id_), None)

        table.on('voir',        lambda e: open_detail_dialog(find_rapport(e.args['id_resultat']) or e.args))
        table.on('traitement',  lambda e: open_traitement_dialog(find_rapport(e.args['id_resultat']) or e.args))
        table.on('obs',         lambda e: open_observations_dialog(find_rapport(e.args['id_resultat']) or e.args))
        table.on('telecharger', lambda e: telecharger_pdf(find_rapport(e.args['id_resultat']) or e.args))

    # ══════════════════════════════════════════════════════════════
    # UI PRINCIPALE
    # ══════════════════════════════════════════════════════════════
    with ui.column().classes('p-6 gap-6 w-full'):

        with ui.row().classes('items-center justify-between w-full'):
            ui.label('Rapports').classes('text-2xl font-bold')
            ui.button('Actualiser', icon='refresh', on_click=refresh_table).props('no-caps outline').classes('text-blue-600 rounded-xl')

        total    = len(state['rapports'])
        normaux  = len([r for r in state['rapports'] if get_resultat_label(r['proba_cancer']) == 'Normal'])
        anormaux = len([r for r in state['rapports'] if get_resultat_label(r['proba_cancer']) == 'Anormal'])
        urgents  = len([r for r in state['rapports'] if r.get('urgence') == 'Urgent'])
        avec_obs = len([r for r in state['rapports'] if r.get('observations')])

        with ui.row().classes('gap-4 flex-wrap'):
            for label, count, color, border in [
                ('Total rapports',    total,    'text-blue-600',   'border-blue-400'),
                ('Normaux',           normaux,  'text-green-600',  'border-green-400'),
                ('Anormaux',          anormaux, 'text-red-600',    'border-red-400'),
                ('Urgents',           urgents,  'text-orange-600', 'border-orange-400'),
                ('Avec observations', avec_obs, 'text-purple-600', 'border-purple-400'),
            ]:
                with ui.card().classes(f'flex-1 min-w-[140px] shadow rounded-xl p-4 border-l-4 {border}'):
                    ui.label(label).classes('text-sm text-gray-500')
                    ui.label(str(count)).classes(f'text-3xl font-bold {color}')

        stats = get_stats_resultats() or []
        if stats:
            with ui.row().classes('gap-4 w-full flex-wrap'):
                with ui.card().classes('flex-1 min-w-[300px] shadow rounded-xl p-4'):
                    ui.label('Résultats par mois').classes('text-sm font-semibold text-gray-600 mb-2')
                    mois_labels   = [s['mois'] for s in reversed(stats)]
                    normaux_data  = [int(s['normaux'])  for s in reversed(stats)]
                    anormaux_data = [int(s['anormaux']) for s in reversed(stats)]
                    ui.echart({
                            'tooltip': {'trigger': 'axis'},
                            'legend':  {'data': ['Normaux', 'Anormaux'], 'top': '5%'},
                            'xAxis':   {
                                'type': 'category',
                                'data': mois_labels,
                                'axisLabel': {'rotate': 0}
                            },
                            'yAxis':   {'type': 'value', 'minInterval': 1},
                            'series':  [
                                {
                                    'name': 'Normaux',
                                    'type': 'bar',
                                    'data': normaux_data,
                                    'itemStyle': {'color': '#22c55e'},
                                    'barGap': '0%',
                                },
                                {
                                    'name': 'Anormaux',
                                    'type': 'bar',
                                    'data': anormaux_data,
                                    'itemStyle': {'color': '#ef4444'},
                                    'barGap': '0%',
                                },
                            ],
                            'grid': {'left': '3%', 'right': '3%', 'bottom': '3%', 'top': '20%', 'containLabel': True},
                        }).classes('w-full h-48')

                with ui.card().classes('shadow rounded-xl p-4').style('width:280px'):
                    ui.label('Répartition globale').classes('text-sm font-semibold text-gray-600 mb-2')
                    ui.echart({
                        'tooltip': {'trigger': 'item'},
                        'series': [{'type': 'pie', 'radius': ['40%', '70%'],
                            'data': [
                                {'value': normaux,  'name': 'Normaux',  'itemStyle': {'color': '#22c55e'}},
                                {'value': anormaux, 'name': 'Anormaux', 'itemStyle': {'color': '#ef4444'}},
                            ],
                            'label': {'show': True, 'formatter': '{b}: {d}%'},
                        }],
                    }).classes('w-full h-48')

        with ui.row().classes('gap-2 flex-wrap'):
            for f in ['Tous', 'Normal', 'Anormal']:
                def make_filtre(fi):
                    def click():
                        state['filtre'] = fi
                        refresh_table()
                    is_active = fi == state['filtre']
                    ui.button(fi, on_click=click).props('no-caps' if is_active else 'no-caps outline').classes(
                        'rounded-xl bg-blue-600 text-white' if is_active else 'rounded-xl text-blue-600 border-blue-300'
                    )
                make_filtre(f)

        state['table_container'] = ui.column().classes('w-full')
        with state['table_container']:
            render_table()