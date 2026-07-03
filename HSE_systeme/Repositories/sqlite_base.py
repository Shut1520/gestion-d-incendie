import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional


class DatabaseManager:
    """Gère la connexion SQLite et l'initialisation du schéma HSE."""

    def __init__(self, database_path: str) -> None:
        self._database_path = database_path
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize_schema()
        self._ensure_admin_account()

    def get_connection(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize_schema(self) -> None:
        with self.get_connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS employe (
                    id_employe INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prenom TEXT,
                    email TEXT UNIQUE,
                    telephone TEXT,
                    fonction TEXT,
                    departement TEXT,
                    sexe TEXT,
                    age INTEGER
                );

                CREATE TABLE IF NOT EXISTS utilisateur (
                    id_user INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    mot_de_passe_hash TEXT NOT NULL,
                    id_employe INTEGER,
                    role TEXT,
                    date_creation TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_employe) REFERENCES employe(id_employe) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS site (
                    id_site INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    adresse TEXT,
                    ville TEXT,
                    pays TEXT
                );

                CREATE TABLE IF NOT EXISTS equipement (
                    id_equip INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    type_equip TEXT,
                    localisation TEXT,
                    id_site INTEGER,
                    FOREIGN KEY (id_site) REFERENCES site(id_site) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS incident (
                    id_incident INTEGER PRIMARY KEY AUTOINCREMENT,
                    reference_code TEXT UNIQUE,
                    date_occurrence TEXT NOT NULL,
                    heure_occurrence TEXT,
                    type_incident TEXT,
                    description TEXT,
                    lieu TEXT,
                    gravite TEXT DEFAULT 'moyenne',
                    statut TEXT DEFAULT 'ouvert',
                    id_declarant INTEGER,
                    date_declaration TEXT DEFAULT CURRENT_TIMESTAMP,
                    id_equip INTEGER,
                    FOREIGN KEY (id_declarant) REFERENCES utilisateur(id_user) ON DELETE SET NULL,
                    FOREIGN KEY (id_equip) REFERENCES equipement(id_equip) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS victime (
                    id_victime INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prenom TEXT,
                    role TEXT,
                    contact TEXT,
                    id_incident INTEGER,
                    FOREIGN KEY (id_incident) REFERENCES incident(id_incident) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS risque (
                    id_risque INTEGER PRIMARY KEY AUTOINCREMENT,
                    categorie TEXT,
                    titre TEXT,
                    description TEXT,
                    probabilite TEXT DEFAULT 'moyenne',
                    gravite TEXT DEFAULT 'moyenne',
                    niveau_risque INTEGER,
                    detecte_par INTEGER,
                    date_detection TEXT,
                    FOREIGN KEY (detecte_par) REFERENCES utilisateur(id_user) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS inspection (
                    id_inspection INTEGER PRIMARY KEY AUTOINCREMENT,
                    date_inspection TEXT,
                    id_inspecteur INTEGER,
                    id_site INTEGER,
                    resultat TEXT DEFAULT 'a_verifier',
                    rapport TEXT,
                    FOREIGN KEY (id_inspecteur) REFERENCES utilisateur(id_user) ON DELETE SET NULL,
                    FOREIGN KEY (id_site) REFERENCES site(id_site) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS inspection_risque (
                    id_inspection INTEGER NOT NULL,
                    id_risque INTEGER NOT NULL,
                    resultat TEXT,
                    PRIMARY KEY (id_inspection, id_risque),
                    FOREIGN KEY (id_inspection) REFERENCES inspection(id_inspection) ON DELETE CASCADE,
                    FOREIGN KEY (id_risque) REFERENCES risque(id_risque) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS action_corrective (
                    id_action INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_incident INTEGER,
                    id_risque INTEGER,
                    description TEXT,
                    responsable_id INTEGER,
                    date_creation TEXT DEFAULT CURRENT_TIMESTAMP,
                    date_echeance TEXT,
                    statut TEXT DEFAULT 'planifie',
                    commentaire_cloture TEXT,
                    FOREIGN KEY (id_incident) REFERENCES incident(id_incident) ON DELETE SET NULL,
                    FOREIGN KEY (id_risque) REFERENCES risque(id_risque) ON DELETE SET NULL,
                    FOREIGN KEY (responsable_id) REFERENCES utilisateur(id_user) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS piece_jointe (
                    id_piece INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT,
                    mime_type TEXT,
                    storage_path TEXT,
                    id_incident INTEGER,
                    id_action INTEGER,
                    uploaded_by INTEGER,
                    uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_incident) REFERENCES incident(id_incident) ON DELETE CASCADE,
                    FOREIGN KEY (id_action) REFERENCES action_corrective(id_action) ON DELETE CASCADE,
                    FOREIGN KEY (uploaded_by) REFERENCES utilisateur(id_user) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS formation (
                    id_formation INTEGER PRIMARY KEY AUTOINCREMENT,
                    theme TEXT,
                    date_formation TEXT,
                    formateur TEXT,
                    duree_jours INTEGER,
                    validite_mois INTEGER
                );

                CREATE TABLE IF NOT EXISTS employe_formation (
                    id_employe INTEGER NOT NULL,
                    id_formation INTEGER NOT NULL,
                    statut TEXT,
                    PRIMARY KEY (id_employe, id_formation),
                    FOREIGN KEY (id_employe) REFERENCES employe(id_employe) ON DELETE CASCADE,
                    FOREIGN KEY (id_formation) REFERENCES formation(id_formation) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS maintenance (
                    id_maintenance INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_equip INTEGER,
                    date_maintenance TEXT,
                    type_maintenance TEXT,
                    technicien_id INTEGER,
                    notes TEXT,
                    FOREIGN KEY (id_equip) REFERENCES equipement(id_equip) ON DELETE CASCADE,
                    FOREIGN KEY (technicien_id) REFERENCES employe(id_employe) ON DELETE SET NULL
                );
                """
            )

    def _ensure_admin_account(self) -> None:
        with self.get_connection() as connection:
            count = connection.execute("SELECT COUNT(*) FROM utilisateur").fetchone()[0]
            if count > 0:
                return
            connection.execute(
                "INSERT INTO employe (nom, prenom, email, fonction, departement) VALUES (?, ?, ?, ?, ?)",
                ("Administrateur", "Super", "admin@hse.local", "Administrateur", "IT"),
            )
            connection.execute(
                "INSERT INTO utilisateur (username, mot_de_passe_hash, id_employe, role) VALUES (?, ?, ?, ?)",
                ("admin", self.hash_password("admin123"), 1, "admin"),
            )

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def seed_initial_data(self) -> None:
        with self.get_connection() as connection:
            count = connection.execute("SELECT COUNT(*) FROM employe").fetchone()[0]
            if count > 0:
                return

            employes = [
                ("KABONGO", "Jean", "jean.k@example.com", "+243812345678", "Opérateur", "Production", "M", 32),
                ("MULUMBA", "Grace", "grace.m@example.com", "+243812345679", "Responsable HSE", "HSE", "F", 38),
                ("TSHILOMBO", "Paul", "paul.t@example.com", "+243812345680", "Superviseur", "Production", "M", 45),
                ("KASENGA", "Marie", "marie.k@example.com", "+243812345681", "Inspecteur", "Qualité", "F", 34),
                ("LUBOYA", "Eric", "eric.l@example.com", "+243812345682", "Auditeur", "Audit", "M", 41),
                ("NKULU", "Admin", "admin@example.com", "+243812345683", "Administrateur", "IT", "M", 30),
            ]
            connection.executemany(
                """
                INSERT INTO employe (nom, prenom, email, telephone, fonction, departement, sexe, age)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                employes,
            )

            users = [
                ("jkabongo", self.hash_password("operateur123"), 1, "operateur"),
                ("hse.manager", self.hash_password("hse123"), 2, "responsable_hse"),
                ("superviseur", self.hash_password("sup123"), 3, "superviseur"),
                ("inspecteur", self.hash_password("insp123"), 4, "inspecteur"),
                ("auditeur", self.hash_password("audit123"), 5, "auditeur"),
                ("admin", self.hash_password("admin123"), 6, "admin"),
            ]
            connection.executemany(
                """
                INSERT INTO utilisateur (username, mot_de_passe_hash, id_employe, role)
                VALUES (?, ?, ?, ?)
                """,
                users,
            )

            connection.execute(
                """
                INSERT INTO site (nom, adresse, ville, pays)
                VALUES ('Site Principal', 'Avenue X', 'Kinshasa', 'RDC')
                """
            )
            connection.execute(
                """
                INSERT INTO equipement (nom, type_equip, localisation, id_site)
                VALUES ('Presse #1', 'Presse Hydraulique', 'Atelier A', 1)
                """
            )
            connection.execute(
                """
                INSERT INTO incident (
                    reference_code, date_occurrence, heure_occurrence, type_incident,
                    description, lieu, gravite, statut, id_declarant, id_equip
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "INC-2025-0001",
                    "2025-06-15",
                    "09:30:00",
                    "accident",
                    "Blessure main droite",
                    "Atelier A",
                    "elevee",
                    "en_cours",
                    1,
                    1,
                ),
            )
            connection.execute(
                """
                INSERT INTO action_corrective (
                    id_incident, description, responsable_id, date_echeance, statut
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (1, "Nettoyer sol et installer panneau avertissement", 2, "2025-06-20", "en_cours"),
            )
            connection.execute(
                """
                INSERT INTO risque (
                    categorie, titre, description, probabilite, gravite, niveau_risque,
                    detecte_par, date_detection
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "Mécanique",
                    "Fuite hydraulique",
                    "Risque de glissade sur sol huileux",
                    "moyenne",
                    "elevee",
                    6,
                    2,
                    "2025-06-10",
                ),
            )
            connection.execute(
                """
                INSERT INTO formation (theme, date_formation, formateur, duree_jours, validite_mois)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Sécurité machine", "2025-05-01", "Formateur HSE", 2, 12),
            )
            connection.execute(
                """
                INSERT INTO employe_formation (id_employe, id_formation, statut)
                VALUES (?, ?, ?)
                """,
                (1, 1, "validé"),
            )

    def next_incident_reference(self) -> str:
        with self.get_connection() as connection:
            max_id = connection.execute(
                "SELECT COALESCE(MAX(id_incident), 0) FROM incident"
            ).fetchone()[0]
            return f"INC-{datetime.now().year}-{max_id + 1:04d}"
