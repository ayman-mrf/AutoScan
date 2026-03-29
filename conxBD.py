import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta

# =====================================================
# CONFIGURATION DE LA BASE DE DONNÉES
# =====================================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'autoscan'
}


def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Erreur de connexion à la base de données: {e}")
        return None


def execute_query(query: str, params: tuple = None):
    conn = get_connection()
    if conn:
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            last_id = cursor.lastrowid
            return last_id if last_id else True
        except Error as e:
            print(f"Erreur lors de l'exécution de la requête: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
            conn.close()


def fetch_all(query: str, params: tuple = None, silent: bool = False):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            results = cursor.fetchall()
            return results
        except Error as e:
            if not silent:
                print(f"Erreur lors de la récupération des données: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    return []


def fetch_one(query: str, params: tuple = None):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            result = cursor.fetchone()
            return result
        except Error as e:
            print(f"Erreur lors de la récupération des données: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    return None


# =====================================================
# FONCTIONS PATIENTS
# =====================================================
def get_all_patients():
    return fetch_all("""
        SELECT id_patient as id, nom, prenom, age, sexe, cin, téléphone as telephone
        FROM patients
    """, silent=True)


def get_patient_by_id(patient_id: int):
    return fetch_one("SELECT * FROM patients WHERE id_patient = %s", (patient_id,))


def add_patient(nom: str, prenom: str, age: int, sexe: str = '', cin: str = '', telephone: str = ''):
    query = "INSERT INTO patients (nom, prenom, age, sexe, cin, téléphone) VALUES (%s, %s, %s, %s, %s, %s)"
    return execute_query(query, (nom, prenom, age, sexe, cin, telephone))


def update_patient(patient_id: int, **kwargs):
    fields = ', '.join([f"{k} = %s" for k in kwargs.keys()])
    query  = f"UPDATE patients SET {fields} WHERE id_patient = %s"
    return execute_query(query, (*kwargs.values(), patient_id))


def delete_patient(patient_id: int):
    return execute_query("DELETE FROM patients WHERE id_patient = %s", (patient_id,))


# =====================================================
# FONCTIONS SCANNERS
# =====================================================
def get_all_scanners():
    return fetch_all("""
        SELECT 
            s.id_scanner  as id,
            CONCAT(p.nom, ' ', p.prenom) as patient,
            s.date_scanner as date,
            s.description  as type,
            s.file_path    as file_path,
            'À analyser'   as status
        FROM scanner s
        LEFT JOIN patients p ON s.id_patient = p.id_patient
        ORDER BY s.date_scanner DESC
    """, silent=True)


def get_scanners_by_patient(patient_id: int):
    return fetch_all("SELECT * FROM scanner WHERE id_patient = %s", (patient_id,))


def add_scanner(patient_id: int, date_scanner: str, description: str, file_path: str = ''):
    query = "INSERT INTO scanner (id_patient, date_scanner, description, file_path) VALUES (%s, %s, %s, %s)"
    return execute_query(query, (patient_id, date_scanner, description, file_path))


# =====================================================
# FONCTIONS RÉSULTATS
# =====================================================
def get_all_resultats():
    return fetch_all("""
        SELECT r.*, s.id_patient, p.nom, p.prenom
        FROM resultats r
        LEFT JOIN scanner  s ON r.id_scanner  = s.id_scanner
        LEFT JOIN patients p ON s.id_patient  = p.id_patient
    """, silent=True)


def add_resultat(id_scanner: int, proba_cancer: float, stade_cancer: str, urgence: str = ''):
    query = """
        INSERT INTO resultats (id_scanner, proba_cancer, stade_cancer, date_resultat, urgence)
        VALUES (%s, %s, %s, CURDATE(), %s)
    """
    return execute_query(query, (id_scanner, proba_cancer, stade_cancer, urgence))


def get_resultats_with_details():
    return fetch_all("""
        SELECT 
            r.id_resultat,
            r.proba_cancer,
            r.stade_cancer,
            r.urgence,
            r.date_resultat,
            COALESCE(r.observations, '')            as observations,
            COALESCE(r.traitement,   '')            as traitement,
            s.description                           as type_examen,
            DATE_FORMAT(s.date_scanner, '%Y-%m-%d') as date_scanner,
            CONCAT(p.nom, ' ', p.prenom)            as patient,
            p.age                                   as age,
            p.sexe                                  as sexe,
            p.cin                                   as cin,
            s.id_scanner
        FROM resultats r
        LEFT JOIN scanner  s ON r.id_scanner = s.id_scanner
        LEFT JOIN patients p ON s.id_patient = p.id_patient
        ORDER BY r.date_resultat DESC
    """, silent=True)


def update_observations(id_resultat: int, observations: str):
    return execute_query(
        "UPDATE resultats SET observations=%s WHERE id_resultat=%s",
        (observations, id_resultat)
    )


def update_traitement(id_resultat: int, traitement: str):
    return execute_query(
        "UPDATE resultats SET traitement=%s WHERE id_resultat=%s",
        (traitement, id_resultat)
    )


def get_stats_resultats():
    return fetch_all("""
        SELECT 
            DATE_FORMAT(date_resultat, '%Y-%m') as mois,
            COUNT(*) as total,
            SUM(CASE WHEN proba_cancer > 0.7 THEN 1 ELSE 0 END) as anormaux,
            SUM(CASE WHEN proba_cancer <= 0.7 THEN 1 ELSE 0 END) as normaux,
            SUM(CASE WHEN urgence = 'Urgent' THEN 1 ELSE 0 END)  as urgents
        FROM resultats
        GROUP BY DATE_FORMAT(date_resultat, '%Y-%m')
        ORDER BY mois DESC
        LIMIT 6
    """, silent=True)


# =====================================================
# FONCTIONS MÉDECINS
# =====================================================
def get_all_medecins():
    return fetch_all("SELECT * FROM medecin", silent=True)


def get_medecin_by_email(email: str):
    return fetch_one("SELECT * FROM medecin WHERE email = %s", (email,))


def verify_medecin_login(email: str, password: str):
    return fetch_one("SELECT * FROM medecin WHERE email = %s AND motdepasse = %s", (email, password))


def verify_medecin_login_by_nom(nom: str, password: str):
    return fetch_one(
        "SELECT * FROM medecin WHERE LOWER(nom) = LOWER(%s) AND motdepasse = %s",
        (nom, password)
    )


# =====================================================
# FONCTIONS SECRÉTAIRES
# =====================================================
def get_all_secretaires():
    return fetch_all("SELECT * FROM secretaire", silent=True)


def get_secretaire_by_email(email: str):
    return fetch_one("SELECT * FROM secretaire WHERE email = %s", (email,))


def verify_secretaire_login(email: str, password: str):
    return fetch_one(
        "SELECT * FROM secretaire WHERE email = %s AND motdepasse = %s",
        (email, password)
    )


def verify_secretaire_login_by_nom(nom: str, password: str):
    return fetch_one(
        "SELECT * FROM secretaire WHERE LOWER(nom) = LOWER(%s) AND motdepasse = %s",
        (nom, password)
    )


def verify_chercheur_login(identifier: str, password: str):
    query = "SELECT * FROM chercheur WHERE (email = %s OR LOWER(nom) = LOWER(%s)) AND motdepasse = %s"
    return fetch_one(query, (identifier, identifier, password))


def get_all_secretaires_basic():
    return fetch_all("SELECT id_secretaire, nom, prenom FROM secretaire", silent=True)


# =====================================================
# FONCTIONS MODÈLES IA
# =====================================================
def get_all_ia_models():
    return fetch_all("SELECT * FROM ia_model", silent=True)


def add_ia_model(nom: str, accuracy: float, version: str, description: str = ''):
    query = "INSERT INTO ia_model (nom, accuracy, version, description) VALUES (%s, %s, %s, %s)"
    return execute_query(query, (nom, accuracy, version, description))


# =====================================================
# FONCTIONS RENDEZ-VOUS
# =====================================================
def create_tables_if_not_exist():
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS rendez_vous (
                    id_rdv     INT AUTO_INCREMENT PRIMARY KEY,
                    id_patient INT,
                    id_medecin INT,
                    date_rdv   DATE,
                    heure_rdv  TIME,
                    motif      VARCHAR(255),
                    FOREIGN KEY (id_patient) REFERENCES patients(id_patient),
                    FOREIGN KEY (id_medecin) REFERENCES medecin(id_medecin)
                )
            """)
            conn.commit()
        except Error as e:
            print(f"Erreur lors de la création des tables: {e}")
        finally:
            cursor.close()
            conn.close()


def get_all_rendez_vous():
    return fetch_all("""
        SELECT r.*, p.nom, p.prenom
        FROM rendez_vous r
        LEFT JOIN patients p ON r.id_patient = p.id_patient
        ORDER BY r.date_rdv, r.heure_rdv
    """, silent=True)


def get_rendez_vous_today():
    today = datetime.now().strftime('%Y-%m-%d')
    return fetch_all("""
        SELECT r.*, p.nom, p.prenom
        FROM rendez_vous r
        LEFT JOIN patients p ON r.id_patient = p.id_patient
        WHERE DATE(r.date_rdv) = %s
        ORDER BY r.heure_rdv
    """, (today,), silent=True)


def add_rendez_vous(id_patient: int, id_medecin: int, date_rdv: str, heure_rdv: str, motif: str = ''):
    query = """
        INSERT INTO rendez_vous (id_patient, id_medecin, date_rdv, heure_rdv, motif)
        VALUES (%s, %s, %s, %s, %s)
    """
    return execute_query(query, (id_patient, id_medecin, date_rdv, heure_rdv, motif))


def update_statut_rdv(id_rdv: int, statut: str):
    return execute_query(
        "UPDATE rendez_vous SET statut = %s WHERE id_rdv = %s",
        (statut, id_rdv)
    )


def get_rdv_today_with_names():
    today = datetime.now().strftime('%Y-%m-%d')
    return fetch_all("""
        SELECT 
            r.id_rdv,
            TIME_FORMAT(r.heure_rdv, '%H:%i')  as heure,
            CONCAT(p.nom, ' ', p.prenom)        as patient,
            CONCAT('Dr. ', m.nom)               as medecin,
            r.motif                             as type,
            COALESCE(r.statut, 'En attente')    as statut
        FROM rendez_vous r
        LEFT JOIN patients p ON r.id_patient = p.id_patient
        LEFT JOIN medecin  m ON r.id_medecin = m.id_medecin
        WHERE DATE(r.date_rdv) = %s
        ORDER BY r.heure_rdv
    """, (today,), silent=True)


def get_rdv_by_date(date_str: str):
    return fetch_all("""
        SELECT 
            r.id_rdv                            as id,
            r.date_rdv                          as date,
            TIME_FORMAT(r.heure_rdv, '%H:%i')   as heure,
            CONCAT(p.nom, ' ', p.prenom)        as patient,
            CONCAT('Dr. ', m.nom)               as medecin,
            r.motif                             as type,
            COALESCE(r.statut, 'En attente')    as statut,
            r.id_patient,
            r.id_medecin
        FROM rendez_vous r
        LEFT JOIN patients p ON r.id_patient = p.id_patient
        LEFT JOIN medecin  m ON r.id_medecin = m.id_medecin
        WHERE DATE(r.date_rdv) = %s
        ORDER BY r.heure_rdv
    """, (date_str,), silent=True)


def get_rdv_by_week(date_start: str, date_end: str):
    return fetch_all("""
        SELECT 
            r.id_rdv                            as id,
            DATE_FORMAT(r.date_rdv, '%Y-%m-%d') as date,
            TIME_FORMAT(r.heure_rdv, '%H:%i')   as heure,
            CONCAT(p.nom, ' ', p.prenom)        as patient,
            CONCAT('Dr. ', m.nom)               as medecin,
            r.motif                             as type,
            COALESCE(r.statut, 'En attente')    as statut,
            r.id_patient,
            r.id_medecin
        FROM rendez_vous r
        LEFT JOIN patients p ON r.id_patient = p.id_patient
        LEFT JOIN medecin  m ON r.id_medecin = m.id_medecin
        WHERE DATE(r.date_rdv) BETWEEN %s AND %s
        ORDER BY r.date_rdv, r.heure_rdv
    """, (date_start, date_end), silent=True)


def get_rdv_by_month(year: int, month: int):
    return fetch_all("""
        SELECT 
            r.id_rdv                            as id,
            DATE_FORMAT(r.date_rdv, '%Y-%m-%d') as date,
            TIME_FORMAT(r.heure_rdv, '%H:%i')   as heure,
            CONCAT(p.nom, ' ', p.prenom)        as patient,
            CONCAT('Dr. ', m.nom)               as medecin,
            r.motif                             as type,
            COALESCE(r.statut, 'En attente')    as statut,
            r.id_patient,
            r.id_medecin
        FROM rendez_vous r
        LEFT JOIN patients p ON r.id_patient = p.id_patient
        LEFT JOIN medecin  m ON r.id_medecin = m.id_medecin
        WHERE YEAR(r.date_rdv) = %s AND MONTH(r.date_rdv) = %s
        ORDER BY r.date_rdv, r.heure_rdv
    """, (year, month), silent=True)


def update_rdv(id_rdv: int, id_patient: int, id_medecin: int, date_rdv: str, heure_rdv: str, motif: str):
    return execute_query("""
        UPDATE rendez_vous
        SET id_patient=%s, id_medecin=%s, date_rdv=%s, heure_rdv=%s, motif=%s
        WHERE id_rdv=%s
    """, (id_patient, id_medecin, date_rdv, heure_rdv, motif, id_rdv))


def delete_rdv(id_rdv: int):
    return execute_query("DELETE FROM rendez_vous WHERE id_rdv = %s", (id_rdv,))


def insert_sample_rendez_vous():
    if not get_all_rendez_vous():
        patients = get_all_patients()
        medecins = get_all_medecins()
        if patients and medecins:
            today    = datetime.now().strftime('%Y-%m-%d')
            tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            add_rendez_vous(patients[0]['id'], medecins[0]['id_medecin'], today,    '10:00', 'Consultation générale')
            add_rendez_vous(patients[0]['id'], medecins[0]['id_medecin'], today,    '14:00', 'Suivi scanner')
            add_rendez_vous(patients[0]['id'], medecins[0]['id_medecin'], tomorrow, '09:00', 'Contrôle')


# =====================================================
# FONCTIONS MESSAGES
# =====================================================
def get_conversation(id_user1: int, role1: str, id_user2: int, role2: str):
    return fetch_all("""
        SELECT * FROM messages
        WHERE
            (id_expediteur=%s AND role_expediteur=%s AND id_destinataire=%s AND role_destinataire=%s)
            OR
            (id_expediteur=%s AND role_expediteur=%s AND id_destinataire=%s AND role_destinataire=%s)
        ORDER BY date_envoi ASC
    """, (id_user1,role1,id_user2,role2, id_user2,role2,id_user1,role1), silent=True)


def send_message(id_expediteur: int, role_expediteur: str,
                 id_destinataire: int, role_destinataire: str, contenu: str):
    return execute_query("""
        INSERT INTO messages (id_expediteur, role_expediteur, id_destinataire, role_destinataire, contenu)
        VALUES (%s, %s, %s, %s, %s)
    """, (id_expediteur, role_expediteur, id_destinataire, role_destinataire, contenu))


def mark_as_read(id_expediteur: int, role_expediteur: str, id_destinataire: int):
    return execute_query("""
        UPDATE messages SET lu=1
        WHERE id_expediteur=%s AND role_expediteur=%s AND id_destinataire=%s AND lu=0
    """, (id_expediteur, role_expediteur, id_destinataire))


def get_unread_count(id_destinataire: int, id_expediteur: int, role_expediteur: str):
    result = fetch_one("""
        SELECT COUNT(*) as count FROM messages
        WHERE id_destinataire=%s AND id_expediteur=%s AND role_expediteur=%s AND lu=0
    """, (id_destinataire, id_expediteur, role_expediteur))
    return result['count'] if result else 0


# =====================================================
# TEST DE CONNEXION
# =====================================================
if __name__ == "__main__":
    conn = get_connection()
    if conn:
        print("✓ Connexion réussie à la base de données!")
        patients = get_all_patients()
        for p in patients[:3]:
            print(f"  {p['nom']} {p['prenom']}, {p['age']} ans")
        conn.close()
    else:
        print("✗ Échec de la connexion")