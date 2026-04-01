import sqlite3
# import socket
# from datetime import datetime
import hashlib
import secrets


class Database:
    def __init__(self):
        self.conn = sqlite3.connect('factures.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.create_triggers()
        self.create_indexes()

    def create_tables(self):
        # Table utilisateurs
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'user')),
                email TEXT,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                dernier_connexion DATETIME,
                actif BOOLEAN DEFAULT 1
            )
        ''')

        # Table facture (ajout de user_id)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS facture (
                num_facture INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                nom TEXT NOT NULL,
                date_facture DATE NOT NULL,
                montant REAL NOT NULL,
                statut TEXT DEFAULT 'En attente',
                categorie TEXT DEFAULT 'General',
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                updated_by TEXT,
                FOREIGN KEY (user_id) REFERENCES utilisateurs(id)
            )
        ''')

        # Table audit (ajout de user_id)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_facture (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                utilisateur TEXT NOT NULL,
                type_action TEXT NOT NULL,
                date_action DATETIME NOT NULL,
                machine_hote TEXT,
                num_facture INTEGER,
                nom_client TEXT,
                date_facture DATE,
                montant_ancien REAL,
                montant_nouveau REAL,
                requete_sql TEXT,
                details TEXT,
                FOREIGN KEY (user_id) REFERENCES utilisateurs(id)
            )
        ''')

        # Table des sessions
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                token TEXT UNIQUE,
                date_connexion DATETIME DEFAULT CURRENT_TIMESTAMP,
                machine_hote TEXT,
                actif BOOLEAN DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES utilisateurs(id)
            )
        ''')

        # Table temporaire pour stocker les informations de session
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS temp_user (
                user TEXT,
                machine TEXT,
                user_id INTEGER
            )
        ''')

        self.conn.commit()

        # Créer un compte admin par défaut
        self.create_default_admin()

    def create_default_admin(self):
        self.cursor.execute('SELECT COUNT(*) FROM utilisateurs WHERE role = "admin"')
        if self.cursor.fetchone()[0] == 0:
            password_hash = hashlib.sha256("admin123".encode()).hexdigest()
            self.cursor.execute('''
                INSERT INTO utilisateurs (username, password, role, email)
                VALUES (?, ?, ?, ?)
            ''', ('admin', password_hash, 'admin', 'admin@example.com'))
            self.conn.commit()
            print("✅ Compte admin créé par défaut (admin/admin123)")

    def create_triggers(self):
        # Trigger INSERT avec user_id
        self.cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS audit_facture_insert
            AFTER INSERT ON facture
            BEGIN
                INSERT INTO audit_facture (
                    user_id, utilisateur, type_action, date_action, machine_hote,
                    num_facture, nom_client, date_facture, montant_nouveau,
                    requete_sql, details
                ) VALUES (
                    NEW.user_id,
                    COALESCE((SELECT user FROM temp_user), 'SYSTEM'),
                    'INSERT', datetime('now'),
                    COALESCE((SELECT machine FROM temp_user), 'UNKNOWN'),
                    NEW.num_facture, NEW.nom, NEW.date_facture, NEW.montant,
                    'INSERT INTO facture (nom, date_facture, montant, statut, categorie) VALUES (...)', 
                    'statut: ' || NEW.statut || ', categorie: ' || NEW.categorie
                );
            END
        ''')

        # Trigger UPDATE
        self.cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS audit_facture_update
            AFTER UPDATE ON facture
            BEGIN
                INSERT INTO audit_facture (
                    user_id, utilisateur, type_action, date_action, machine_hote,
                    num_facture, nom_client, date_facture,
                    montant_ancien, montant_nouveau,
                    requete_sql, details
                ) VALUES (
                    NEW.user_id,
                    COALESCE((SELECT user FROM temp_user), 'SYSTEM'),
                    'UPDATE', datetime('now'),
                    COALESCE((SELECT machine FROM temp_user), 'UNKNOWN'),
                    NEW.num_facture, NEW.nom, NEW.date_facture,
                    OLD.montant, NEW.montant,
                    'UPDATE facture SET ... WHERE num_facture = ' || NEW.num_facture,
                    'statut_ancien: ' || OLD.statut || ', statut_nouveau: ' || NEW.statut
                );
            END
        ''')

        # Trigger DELETE
        self.cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS audit_facture_delete
            AFTER DELETE ON facture
            BEGIN
                INSERT INTO audit_facture (
                    user_id, utilisateur, type_action, date_action, machine_hote,
                    num_facture, nom_client, date_facture, montant_ancien,
                    requete_sql, details
                ) VALUES (
                    OLD.user_id,
                    COALESCE((SELECT user FROM temp_user), 'SYSTEM'),
                    'DELETE', datetime('now'),
                    COALESCE((SELECT machine FROM temp_user), 'UNKNOWN'),
                    OLD.num_facture, OLD.nom, OLD.date_facture, OLD.montant,
                    'DELETE FROM facture WHERE num_facture = ' || OLD.num_facture,
                    'statut: ' || OLD.statut
                );
            END
        ''')

        self.conn.commit()

    def create_indexes(self):
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_audit_date ON audit_facture(date_action)')
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_facture(utilisateur)')
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_facture(type_action)')
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_facture_user ON facture(user_id)')
        self.conn.commit()

    # Méthodes d'authentification
    def register_user(self, username, password, role, email=None, admin_password=None):
        """Inscription d'un nouvel utilisateur avec vérification admin"""
        try:
            # Vérifier si le rôle est valide
            if role not in ['admin', 'user']:
                return False, "Rôle invalide. Choisissez 'admin' ou 'user'"

            # Si admin, vérifier le mot de passe spécial
            if role == 'admin':
                if admin_password != "facture":
                    return False, "Mot de passe administrateur incorrect. Pour créer un compte admin, vous devez connaître le mot de passe spécial."

            # Vérifier si le nom d'utilisateur existe déjà
            self.cursor.execute('SELECT id FROM utilisateurs WHERE username = ?', (username,))
            if self.cursor.fetchone():
                return False, "Ce nom d'utilisateur existe déjà"

            password_hash = hashlib.sha256(password.encode()).hexdigest()
            self.cursor.execute('''
                INSERT INTO utilisateurs (username, password, role, email)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, role, email))
            self.conn.commit()

            role_text = "Administrateur" if role == "admin" else "Utilisateur"
            return True, f"Compte {role_text} créé avec succès"
        except Exception as e:
            return False, f"Erreur: {str(e)}"

    def login_user(self, username, password, machine_name):
        """Connexion d'un utilisateur"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        self.cursor.execute('''
            SELECT id, username, role, actif FROM utilisateurs 
            WHERE username = ? AND password = ? AND actif = 1
        ''', (username, password_hash))

        user = self.cursor.fetchone()
        if user:
            # Mettre à jour la dernière connexion
            self.cursor.execute('''
                UPDATE utilisateurs SET dernier_connexion = datetime('now')
                WHERE id = ?
            ''', (user[0],))

            # Créer un token de session
            token = secrets.token_hex(32)
            self.cursor.execute('''
                INSERT INTO sessions (user_id, token, machine_hote)
                VALUES (?, ?, ?)
            ''', (user[0], token, machine_name))

            self.conn.commit()

            # Définir les informations de session pour les triggers
            self.set_session_info(username, machine_name, user[0])

            return True, {
                'id': user[0],
                'username': user[1],
                'role': user[2],
                'token': token
            }
        return False, "Nom d'utilisateur ou mot de passe incorrect"

    def logout_user(self, token):
        """Déconnexion d'un utilisateur"""
        self.cursor.execute('''
            UPDATE sessions SET actif = 0 WHERE token = ?
        ''', (token,))
        self.conn.commit()

        # Effacer la session temporaire
        self.cursor.execute('DELETE FROM temp_user')
        self.conn.commit()

    def set_session_info(self, username, machine_name, user_id):
        """Définit les informations de session pour les triggers"""
        self.cursor.execute('DELETE FROM temp_user')
        self.cursor.execute('''
            INSERT INTO temp_user (user, machine, user_id) 
            VALUES (?, ?, ?)
        ''', (username, machine_name, user_id))
        self.conn.commit()
        return machine_name

    def get_current_session(self):
        """Récupère la session courante"""
        self.cursor.execute('SELECT user, machine, user_id FROM temp_user')
        return self.cursor.fetchone()

    # Méthodes CRUD pour les utilisateurs (avec isolation)
    def get_factures_for_user(self, user_id):
        """Récupère les factures d'un utilisateur spécifique"""
        self.cursor.execute('''
            SELECT * FROM facture WHERE user_id = ? ORDER BY num_facture DESC
        ''', (user_id,))
        return self.cursor.fetchall()

    def get_all_factures(self):
        """Récupère toutes les factures (pour admin)"""
        self.cursor.execute('SELECT * FROM facture ORDER BY num_facture DESC')
        return self.cursor.fetchall()

    def insert_facture(self, nom, date_facture, montant, statut='En attente', categorie='General'):
        session = self.get_current_session()
        if not session:
            return False, "Session non trouvée"

        user_id = session[2]
        created_by = session[0]

        self.cursor.execute('''
            INSERT INTO facture (user_id, nom, date_facture, montant, statut, categorie, created_by, updated_by) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, nom, date_facture, montant, statut, categorie, created_by, created_by))
        self.conn.commit()
        return True, self.cursor.lastrowid

    def update_facture(self, num_facture, nom, date_facture, montant, statut=None, categorie=None, user_id=None):
        updated_by = None

        if user_id is None:
            session = self.get_current_session()
            if not session:
                return False, "Session non trouvée"
            user_id = session[2]
            updated_by = session[0]
        else:
            updated_by = str(user_id)

        # Vérifier que la facture appartient à l'utilisateur
        self.cursor.execute('SELECT user_id FROM facture WHERE num_facture = ?', (num_facture,))
        facture_user = self.cursor.fetchone()
        if not facture_user or facture_user[0] != user_id:
            return False, "Vous n'avez pas le droit de modifier cette facture"

        if statut:
            self.cursor.execute('''
                UPDATE facture 
                SET nom=?, date_facture=?, montant=?, statut=?, categorie=?, updated_by=?
                WHERE num_facture=? AND user_id=?
            ''', (nom, date_facture, montant, statut, categorie, updated_by, num_facture, user_id))
        else:
            self.cursor.execute('''
                UPDATE facture 
                SET nom=?, date_facture=?, montant=?, updated_by=?
                WHERE num_facture=? AND user_id=?
            ''', (nom, date_facture, montant, updated_by, num_facture, user_id))
        self.conn.commit()
        return True, "Modifié"

    def delete_facture(self, num_facture, user_id=None):
        if user_id is None:
            session = self.get_current_session()
            if not session:
                return False, "Session non trouvée"
            user_id = session[2]

        # Vérifier que la facture appartient à l'utilisateur
        self.cursor.execute('SELECT user_id FROM facture WHERE num_facture = ?', (num_facture,))
        facture_user = self.cursor.fetchone()
        if not facture_user or facture_user[0] != user_id:
            return False, "Vous n'avez pas le droit de supprimer cette facture"

        self.cursor.execute('DELETE FROM facture WHERE num_facture=? AND user_id=?', (num_facture, user_id))
        self.conn.commit()
        return True, "Supprimé"

    def search_factures_for_user(self, keyword, user_id):
        self.cursor.execute('''
            SELECT * FROM facture 
            WHERE user_id = ? AND (nom LIKE ? OR CAST(num_facture AS TEXT) LIKE ?)
            ORDER BY num_facture DESC
        ''', (user_id, f'%{keyword}%', f'%{keyword}%'))
        return self.cursor.fetchall()

    def search_all_factures(self, keyword):
        self.cursor.execute('''
            SELECT * FROM facture 
            WHERE nom LIKE ? OR CAST(num_facture AS TEXT) LIKE ?
            ORDER BY num_facture DESC
        ''', (f'%{keyword}%', f'%{keyword}%'))
        return self.cursor.fetchall()

    # Méthodes pour l'administrateur (consultation de tout)
    def get_all_audits(self, limit=200):
        self.cursor.execute('''
            SELECT id, utilisateur, type_action, date_action, machine_hote,
                   num_facture, nom_client, date_facture, 
                   montant_ancien, montant_nouveau, requete_sql
            FROM audit_facture 
            ORDER BY date_action DESC
            LIMIT ?
        ''', (limit,))
        return self.cursor.fetchall()

    def get_audits_for_user(self, user_id, limit=200):
        """Pour un utilisateur normal, voir uniquement ses propres audits"""
        self.cursor.execute('''
            SELECT id, utilisateur, type_action, date_action, machine_hote,
                   num_facture, nom_client, date_facture, 
                   montant_ancien, montant_nouveau, requete_sql
            FROM audit_facture 
            WHERE user_id = ?
            ORDER BY date_action DESC
            LIMIT ?
        ''', (user_id, limit))
        return self.cursor.fetchall()

    def get_action_counts(self):
        self.cursor.execute('''
            SELECT 
                COUNT(CASE WHEN type_action = 'INSERT' THEN 1 END) as insertions,
                COUNT(CASE WHEN type_action = 'UPDATE' THEN 1 END) as modifications,
                COUNT(CASE WHEN type_action = 'DELETE' THEN 1 END) as suppressions,
                COUNT(*) as total
            FROM audit_facture
        ''')
        return self.cursor.fetchone()

    def get_action_counts_for_user(self, user_id):
        self.cursor.execute('''
            SELECT 
                COUNT(CASE WHEN type_action = 'INSERT' THEN 1 END) as insertions,
                COUNT(CASE WHEN type_action = 'UPDATE' THEN 1 END) as modifications,
                COUNT(CASE WHEN type_action = 'DELETE' THEN 1 END) as suppressions,
                COUNT(*) as total
            FROM audit_facture
            WHERE user_id = ?
        ''', (user_id,))
        return self.cursor.fetchone()

    def get_user_activity(self):
        self.cursor.execute('''
            SELECT utilisateur, 
                   COUNT(*) as actions,
                   COUNT(CASE WHEN type_action = 'INSERT' THEN 1 END) as inserts,
                   COUNT(CASE WHEN type_action = 'UPDATE' THEN 1 END) as updates,
                   COUNT(CASE WHEN type_action = 'DELETE' THEN 1 END) as deletes
            FROM audit_facture
            GROUP BY utilisateur
            ORDER BY actions DESC
        ''')
        return self.cursor.fetchall()

    def get_all_users(self):
        self.cursor.execute('''
            SELECT id, username, role, email, date_creation, dernier_connexion, actif
            FROM utilisateurs
            ORDER BY date_creation DESC
        ''')
        return self.cursor.fetchall()

    def get_audit_count(self):
        self.cursor.execute('SELECT COUNT(*) FROM audit_facture')
        return self.cursor.fetchone()[0]

    def close(self):
        self.conn.close()