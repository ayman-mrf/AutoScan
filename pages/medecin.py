from nicegui import ui, app
from datetime import datetime
from components import create_header
from .medecin_d.dossiers_patients import show_dossiers_patients
from .medecin_d.examens_scanner import show_examens_scanner
from .medecin_d.analyses_ia import show_analyses_ia
from .medecin_d.rapports import show_rapports
from .medecin_d.dashboard import show_dashboard
from .medecin_d.messages import show_messages_medecin


@ui.page('/medecin')
def page_medecin():

    nom         = app.user_state.get('nom', 'Martin')
    prenom      = app.user_state.get('prenom', 'Dr.')
    doctor_name = f"Dr.{prenom} {nom}"

    menu_items = [
        ('dashboard',   'Tableau de bord'),
        ('people',      'Dossiers patients'),
        ('scanner',     'Examens scanner'),
        ('smart_toy',   'Analyses IA'),
        ('description', 'Rapports'),
        ('mail',        'Messages'),
    ]

    renderers = [
        show_dashboard,
        show_dossiers_patients,
        show_examens_scanner,
        show_analyses_ia,
        show_rapports,
        show_messages_medecin,
    ]

    current_section = [0]
    button_list     = []
    content_area    = None

    ui.add_head_html('''
        <style>
            html, body {
                margin: 0; padding: 0;
                height: 100%; width: 100%;
                overflow: hidden;
            }
            .nicegui-content {
                height: 100vh !important;
                width:  100vw !important;
                padding: 0 !important;
                margin:  0 !important;
            }
        </style>
    ''')

    def on_menu_click(index: int):
        current_section[0] = index
        content_area.clear()
        with content_area:
            renderers[index]()
        for i, btn in enumerate(button_list):
            if i == index:
                btn.classes(
                    'w-full justify-start px-3 py-2 rounded-lg text-left bg-blue-600 text-white font-semibold',
                    remove='text-blue-100 hover:bg-blue-700'
                )
            else:
                btn.classes(
                    'text-blue-100 hover:bg-blue-700',
                    remove='bg-blue-600 text-white font-semibold'
                )

    with ui.row().style('width:100vw; height:100vh; overflow:hidden; margin:0; padding:0;'):

        # ── Sidebar ───────────────────────────────────────────────
        with ui.column().style('width:256px; height:100vh; flex-shrink:0; overflow:hidden;').classes('bg-gradient-to-b from-blue-700 to-blue-900 shadow-xl text-white'):

            # Logo
            with ui.column().classes('p-5 items-center'):
                ui.icon('biotech', size='48px', color='white')
                ui.label('AutoScan Pro').classes('text-lg font-bold text-white mt-2')

            # Profil
            with ui.column().classes('items-center px-5 pb-5 border-b border-blue-600'):
                with ui.element('div').classes('w-16 h-16 rounded-full bg-blue-500 flex items-center justify-center'):
                    ui.icon('person', size='32px', color='white')
                ui.label(doctor_name).classes('text-base font-bold text-white mt-3')
                ui.label('Radiologue').classes('text-blue-200 text-sm')
                ui.badge('En ligne', color='green').classes('mt-2')

            # Menu
            with ui.column().classes('p-3 gap-1').style('flex:1; overflow-y:auto;'):
                for idx, (icon, text) in enumerate(menu_items):
                    def create_button(i, ic, lbl):
                        def on_click():
                            on_menu_click(i)
                        is_active   = i == current_section[0]
                        btn_classes = 'w-full justify-start px-3 py-2 rounded-lg text-left '
                        btn_classes += 'bg-blue-600 text-white font-semibold' if is_active else 'text-blue-100 hover:bg-blue-700'
                        btn = ui.button(lbl, icon=ic, on_click=on_click).props('flat no-caps').classes(btn_classes)
                        button_list.append(btn)
                    create_button(idx, icon, text)

            # Déconnexion
            with ui.column().classes('p-3 border-t border-blue-600'):
                def on_disconnect():
                    app.user_state.clear()
                    ui.navigate.to('/')
                ui.button('Déconnexion', icon='logout', on_click=on_disconnect).props('flat no-caps').classes('w-full justify-start text-red-300 hover:text-red-100')

        # ── Contenu principal ─────────────────────────────────────
        with ui.column().style('flex:1; height:100vh; overflow:hidden; display:flex; flex-direction:column; min-width:0;'):

            create_header(f'Bienvenue, {doctor_name}', datetime.now().strftime('%A %d %B %Y'))

            with ui.element('div').style('flex:1; overflow-y:auto; width:100%;'):
                content_area = ui.column().style('width:100%;')

    with content_area:
        show_dashboard()