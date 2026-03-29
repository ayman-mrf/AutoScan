from nicegui import ui, app
from datetime import datetime
from components import create_sidebar, create_header
from pages.secretaire_d.dashboard import render_dashboard
from pages.secretaire_d.patients import render_patients
from pages.secretaire_d.planning import render_planning
from pages.secretaire_d.examens import render_examens
from pages.secretaire_d.messages import render_messages


@ui.page('/secretaire')
def page_secretaire():

    # ── Nom de la secrétaire connectée ────────────────────────────
    sec_prenom = app.user_state.get('prenom', '')
    sec_nom    = app.user_state.get('nom', '')
    sec_name   = f"{sec_prenom} {sec_nom}".strip() or 'Secrétaire'

    menu_items = [
        ('dashboard',      'Accueil'),
        ('people',         'Patients'),
        ('calendar_month', 'Planning'),
        ('scanner',        'Examens'),
        ('mail',           'Messages'),
    ]

    renderers = [render_dashboard, render_patients, render_planning, render_examens, render_messages]

    ui.add_head_html('''
        <style>
            html, body {
                margin: 0; padding: 0;
                height: 100%; width: 100%;
                overflow: hidden;
            }
            .nicegui-content {
                height: 100vh !important;
                width: 100vw !important;
                padding: 0 !important;
                margin: 0 !important;
            }
        </style>
    ''')

    content_area = None

    def show_page(index: int):
        content_area.clear()
        with content_area:
            renderers[index]()

    with ui.row().style('width:100vw; height:100vh; overflow:hidden; margin:0; padding:0;'):

        # ── Sidebar ───────────────────────────────────────────────
        create_sidebar(
            sec_name,
            'Secrétaire médicale',
            menu_items,
            active_index=0,
            on_select=show_page
        )

        # ── Contenu principal ─────────────────────────────────────
        with ui.column().style('flex:1; height:100vh; overflow:hidden; display:flex; flex-direction:column; min-width:0;'):

            create_header('Espace Secrétariat', datetime.now().strftime('%A %d %B %Y'))

            with ui.element('div').style('flex:1; overflow-y:auto; width:100%;'):
                content_area = ui.column().style('width:100%;')

    show_page(0)