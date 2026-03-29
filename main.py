from nicegui import ui, app

# =====================================================
# ÉTAT GLOBAL DE L'APPLICATION
# =====================================================
# Stocke les infos de l'utilisateur connecté
app.user_state = {
    'id': None,
    'nom': None,
    'prenom': None,
    'role': None,  # 'medecin', 'secretaire', 'chercheur'
    'email': None,
}

# Import de toutes les pages (les décorateurs @ui.page sont exécutés à l'import)
from pages import login
from pages import medecin
from pages import secretaire
from conxBD import create_tables_if_not_exist, insert_sample_rendez_vous



# =====================================================
# CONFIGURATION AU DÉMARRAGE
# =====================================================
@app.on_startup
def startup():
    print("Startup running")
    create_tables_if_not_exist()
    insert_sample_rendez_vous()
    ui.colors(
        primary='#4F46E5',
        secondary='#10B981',
        accent='#F59E0B',
        positive='#10B981',
        negative='#EF4444',
        warning='#F59E0B',
        info='#3B82F6',
    )


# =====================================================
# LANCEMENT DE L'APPLICATION
# =====================================================
if __name__ in {"__main__", "__mp_main__"}:
    # Configuration de la fenêtre native
    app.native.window_args.update({
        'title': 'AutoScan Pro',
        'width': 1400,
        'height': 900,
    })
    
    # Lancement du serveur
    ui.run(
        title='AutoScan Pro',
        favicon='🏥',
        dark=False,
        native=True,
        port=8080,
    )
