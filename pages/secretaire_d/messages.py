from nicegui import ui, app
from conxBD import get_all_medecins, get_conversation, send_message, mark_as_read, get_unread_count
from datetime import datetime


def render_messages():
    sec_id  = app.user_state.get('id', 1)
    medecins = get_all_medecins() or []
    state    = {'medecin': None, 'conv': None, 'header': None, 'input': None}

    ui.add_head_html('''<style>
        .bubble-sent {
            background: #2563eb; color: white;
            border-radius: 18px 18px 4px 18px;
            padding: 10px 16px;
            max-width: 65%; min-width: 80px;
            font-size: 14px; word-break: break-word;
            white-space: pre-wrap; display: inline-block;
        }
        .bubble-recv {
            background: #f1f5f9; color: #1e293b;
            border-radius: 18px 18px 18px 4px;
            padding: 10px 16px;
            max-width: 65%; min-width: 80px;
            font-size: 14px; word-break: break-word;
            white-space: pre-wrap; display: inline-block;
        }
        .time-sent { font-size:10px; color:rgba(255,255,255,0.6); margin-top:3px; text-align:right; display:block; }
        .time-recv { font-size:10px; color:#94a3b8; margin-top:3px; display:block; }
        .med-item  { padding:12px 14px; border-radius:10px; cursor:pointer; transition:background 0.2s; }
        .med-item:hover  { background:#eff6ff; }
        .med-item.active { background:#eff6ff; border:1px solid #bfdbfe; }
        .conv-scroll {
            display: flex; flex-direction: column;
            gap: 10px; padding: 16px;
            overflow-y: auto;
            flex: 1;
        }
        .msg-wrapper {
            display: flex;
            flex-direction: column;
            height: 100%;
        }
        .msg-zone {
            display: flex;
            flex-direction: column;
            flex: 1;
            overflow: hidden;
        }
    </style>''')

    def load_conv():
        if not state['conv'] or not state['medecin']:
            return
        m = state['medecin']
        mark_as_read(m['id_medecin'], 'medecin', sec_id)
        msgs = get_conversation(sec_id, 'secretaire', m['id_medecin'], 'medecin') or []

        state['conv'].clear()
        with state['conv']:
            if not msgs:
                with ui.column().classes('items-center justify-center w-full gap-2').style('flex:1; min-height:200px;'):
                    ui.icon('chat_bubble_outline', size='48px', color='grey')
                    ui.label(f"Démarrez une conversation avec Dr. {m['nom']}").classes('text-gray-400')
            else:
                for msg in msgs:
                    is_sent  = (msg['id_expediteur'] == sec_id and msg['role_expediteur'] == 'secretaire')
                    time_str = msg['date_envoi'].strftime('%H:%M') if hasattr(msg['date_envoi'], 'strftime') else str(msg['date_envoi'])[11:16]

                    with ui.element('div').style(f'width:100%; display:flex; justify-content:{"flex-end" if is_sent else "flex-start"};'):
                        with ui.element('div').classes('bubble-sent' if is_sent else 'bubble-recv'):
                            ui.label(msg['contenu']).style('font-size:14px; display:block;')
                            ui.label(time_str).classes('time-sent' if is_sent else 'time-recv')

    def select_medecin(m: dict):
        state['medecin'] = m
        load_conv()
        if state['header']:
            state['header'].clear()
            with state['header']:
                with ui.element('div').classes('w-10 h-10 rounded-full bg-blue-600 flex items-center justify-center'):
                    ui.icon('person', size='20px', color='white')
                with ui.column().classes('gap-0'):
                    ui.label(f"Dr. {m['nom']} {m.get('prenom','')}").classes('font-semibold text-gray-800')
                    ui.label(m.get('specialite', 'Médecin')).classes('text-xs text-gray-400')

    def envoyer():
        if not state['input'] or not state['input'].value or not state['medecin']:
            return
        contenu = state['input'].value.strip()
        if not contenu:
            return
        send_message(sec_id, 'secretaire', state['medecin']['id_medecin'], 'medecin', contenu)
        state['input'].value = ''
        load_conv()

    # ══════════════════════════════════════════════════════════════
    # UI
    # ══════════════════════════════════════════════════════════════
    with ui.column().style('width:100%; height:calc(100vh - 64px); padding:24px; box-sizing:border-box;'):
        ui.label('Messages').classes('text-2xl font-bold mb-4')

        # Conteneur principal chat
        with ui.row().style('width:100%; flex:1; border:1px solid #e2e8f0; border-radius:12px; overflow:hidden; height:calc(100vh - 160px);'):

            # ── Liste médecins ────────────────────────────────────
            with ui.column().style('width:240px; flex-shrink:0; border-right:1px solid #f1f5f9; background:#f8fafc; height:100%;'):
                with ui.element('div').style('padding:16px; border-bottom:1px solid #f1f5f9;'):
                    ui.label('MÉDECINS').classes('text-xs font-bold text-gray-400 tracking-widest')

                with ui.scroll_area().style('height:calc(100% - 56px);'):
                    with ui.column().classes('p-2 gap-1'):
                        for m in medecins:
                            unread   = get_unread_count(sec_id, m['id_medecin'], 'medecin')
                            med_item = ui.element('div').classes('med-item')
                            with med_item:
                                with ui.row().classes('items-center gap-3 w-full'):
                                    with ui.element('div').classes('w-9 h-9 rounded-full bg-blue-500 flex items-center justify-center flex-shrink-0'):
                                        ui.icon('person', size='18px', color='white')
                                    with ui.column().classes('flex-1 gap-0'):
                                        ui.label(f"Dr. {m['nom']}").classes('font-medium text-gray-800 text-sm')
                                        ui.label(m.get('specialite', 'Médecin')).classes('text-xs text-gray-400')
                                    if unread > 0:
                                        ui.badge(str(unread), color='red')

                            def make_click(med):
                                def click(): select_medecin(med)
                                return click
                            med_item.on('click', make_click(m))

            # ── Zone conversation ─────────────────────────────────
            with ui.column().style('flex:1; height:100%; display:flex; flex-direction:column; overflow:hidden; background:white;'):

                # Header
                state['header'] = ui.row().style('padding:16px; border-bottom:1px solid #f1f5f9; min-height:64px; align-items:center; gap:12px; flex-shrink:0;')
                with state['header']:
                    ui.label('Sélectionnez un médecin').classes('text-gray-400 w-full text-center')

                # Zone messages scrollable
                state['conv'] = ui.element('div').classes('conv-scroll').style('flex:1; overflow-y:auto; display:flex; flex-direction:column; gap:10px; padding:16px;')
                with state['conv']:
                    with ui.column().classes('items-center justify-center gap-3').style('flex:1; min-height:300px;'):
                        ui.icon('forum', size='56px', color='#cbd5e1')
                        ui.label('Sélectionnez un médecin pour commencer').classes('text-gray-400')

                # Saisie — collée en bas
                with ui.row().style('padding:12px 16px; border-top:1px solid #f1f5f9; gap:8px; align-items:center; flex-shrink:0; background:white;'):
                    state['input'] = ui.input(placeholder='Écrire un message...').props('outlined dense rounded').classes('flex-1')
                    state['input'].on('keydown.enter', lambda: envoyer())
                    ui.button(icon='send', on_click=envoyer).props('round').classes('bg-blue-600 text-white')

                with ui.row().style('padding:0 16px 8px; flex-shrink:0;'):
                    ui.button('Actualiser', icon='refresh', on_click=load_conv).props('flat dense no-caps').classes('text-xs text-gray-400')