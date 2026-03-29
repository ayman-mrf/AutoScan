from nicegui import ui, app
from config import COLORS
from conxBD import (
    verify_medecin_login_by_nom,
    verify_secretaire_login_by_nom,
    verify_chercheur_login,
)


@ui.page('/')
def page_login():
    with ui.column().classes('h-screen w-full items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100'):
        with ui.card().classes('w-96 shadow-2xl rounded-2xl overflow-hidden p-0').style('padding: 0 !important'):
            # En-tête
            with ui.element('div').classes(f'w-full h-28 bg-gradient-to-r from-[{COLORS["primary"]}] to-[{COLORS["secondary"]}] flex flex-col items-center justify-center -mx-0 -mt-0'):
                ui.icon('biotech', size='40px', color='white')
                ui.label('AutoScan Pro').classes('text-xl font-bold text-white mt-1')
                ui.label('Intelligence Artificielle Médicale').classes('text-white/80 text-xs')
            
            # Formulaire
            with ui.column().classes('p-6 gap-4 items-center w-full'):
                ui.label('Connexion sécurisée').classes('text-lg font-bold text-gray-800')
                
                username = ui.input(label='Identifiant', placeholder='Votre identifiant').props('outlined dense').classes('w-full')
                password = ui.input(label='Mot de passe', placeholder='Votre mot de passe', password=True, password_toggle_button=True).props('outlined dense').classes('w-full')
                
                role = ui.select(
                    label="Profil d'accès",
                    options=['Médecin Radiologue', 'Secrétaire Médicale', 'Chercheur IA'],
                    value='Médecin Radiologue'
                ).props('outlined dense').classes('w-full')
                
                def on_connect():
                    user = username.value.strip() if username.value else ''
                    pwd = password.value or ''

                    if not user or not pwd:
                        ui.notify('Veuillez entrer identifiant et mot de passe', type='warning')
                        return

                    if 'Médecin' in role.value:
                        valid = verify_medecin_login_by_nom(user, pwd)
                        if valid:
                            app.user_state['id'] = valid.get('id_medecin')
                            app.user_state['nom'] = valid.get('nom')
                            app.user_state['prenom'] = valid.get('prenom')
                            app.user_state['role'] = 'medecin'
                            app.user_state['email'] = valid.get('email')
                            ui.navigate.to('/medecin')
                        else:
                            ui.notify('mot de passe ou identifiant incorrect', type='negative')
                    elif 'Secrétaire' in role.value:
                        valid = verify_secretaire_login_by_nom(user, pwd)
                        if valid:
                            app.user_state['id'] = valid.get('id_secretaire')
                            app.user_state['nom'] = valid.get('nom')
                            app.user_state['prenom'] = valid.get('prenom')
                            app.user_state['role'] = 'secretaire'
                            app.user_state['email'] = valid.get('email')
                            ui.navigate.to('/secretaire')
                        else:
                            ui.notify('mot de passe ou identifiant incorrect', type='negative')
                    else:
                        valid = verify_chercheur_login(user, pwd)
                        if valid:
                            app.user_state['id'] = valid.get('id_chercheur')
                            app.user_state['nom'] = valid.get('nom')
                            app.user_state['prenom'] = valid.get('prenom')
                            app.user_state['role'] = 'chercheur'
                            app.user_state['email'] = valid.get('email')
                            ui.navigate.to('/chercheur')
                        else:
                            ui.notify('mot de passe ou identifiant incorrect', type='negative')
                
                ui.button('SE CONNECTER', icon='login', on_click=on_connect).props('no-caps').classes('w-full mt-2 bg-indigo-600 text-white')
                
                ui.link('Identifiants oubliés ?', '#').classes('text-xs text-blue-600 self-center')
            
            # Pied de page
            with ui.element('div').classes('w-full bg-gray-100 p-3 text-center'):
                ui.label('🔒 Protocole HIPAA • Chiffrement AES-256').classes('text-xs text-gray-500')