from nicegui import ui
from config import COLORS


def create_stat_card(title: str, value: str, change: str, icon: str, color: str):
    """Crée une carte de statistique."""
    with ui.card().classes('flex-1 min-w-[220px] border-0 shadow-lg rounded-xl'):
        with ui.card_section().classes('p-5'):
            with ui.row().classes('items-center justify-between'):
                with ui.row().classes('items-center gap-3'):
                    with ui.element('div').classes(f'w-12 h-12 rounded-full bg-{color} flex items-center justify-center'):
                        ui.icon(icon, size='24px', color='white')
                    ui.label(value).classes('text-2xl font-bold text-gray-800')
                ui.badge(change, color='green')
            ui.label(title).classes('text-gray-600 mt-2 text-sm')


def create_sidebar(user_name: str, user_role: str, menu_items: list, active_index: int = 0, on_select=None):
    """Crée la barre latérale commune."""
    with ui.column().classes(f'w-64 bg-gradient-to-b from-[{COLORS["sidebar_bg"]}] to-blue-900 h-full shadow-xl flex-shrink-0'):
        # Logo
        with ui.column().classes('p-5 items-center'):
            ui.icon('biotech', size='48px', color='white')
            ui.label('AutoScan Pro').classes('text-lg font-bold text-white mt-2')
        
        # Profil utilisateur
        with ui.column().classes('items-center px-5 pb-5 border-b border-blue-800'):
            with ui.element('div').classes('w-16 h-16 rounded-full bg-blue-500 flex items-center justify-center'):
                ui.icon('person', size='32px', color='white')
            ui.label(user_name).classes('text-base font-bold text-white mt-3')
            ui.label(user_role).classes('text-blue-200 text-sm')
            ui.badge('En ligne', color='green').classes('mt-2')
        
        # Menu
        with ui.column().classes('flex-1 p-3 gap-1'):
            for idx, (icon, text) in enumerate(menu_items):
                is_active = idx == active_index
                btn_classes = 'w-full justify-start px-3 py-2 rounded-lg text-left '
                if is_active:
                    btn_classes += 'bg-blue-700 text-white'
                else:
                    btn_classes += 'text-blue-100 hover:bg-blue-800'

                def make_click(i):
                    def click():
                        if on_select:
                            on_select(i)
                    return click

                ui.button(text, icon=icon, on_click=make_click(idx)).props('flat no-caps').classes(btn_classes)
        
        # Déconnexion
        with ui.column().classes('p-3 border-t border-blue-800'):
            ui.button('Déconnexion', icon='logout', on_click=lambda: ui.navigate.to('/')).props('flat no-caps').classes('w-full justify-start text-red-300 hover:text-red-100')


def create_header(title: str, subtitle: str = None):
    """Crée l'en-tête commun."""
    with ui.row().classes('w-full h-16 bg-white border-b px-6 items-center justify-between shadow-sm flex-shrink-0'):
        with ui.column().classes('gap-0'):
            ui.label(title).classes('text-xl font-bold text-gray-800')
            if subtitle:
                ui.label(subtitle).classes('text-gray-500 text-sm')
        
        with ui.row().classes('items-center gap-3'):
            ui.input(placeholder='Rechercher...').props('outlined dense rounded').classes('w-48')
            ui.button(icon='notifications').props('flat round')
            with ui.element('div').classes('w-9 h-9 rounded-full bg-blue-500 flex items-center justify-center cursor-pointer'):
                ui.icon('person', size='20px', color='white')