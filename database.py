import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "blog_app",          
    "password": "blog_app_pwd",
    "database": "blog_forum",
    "autocommit": True,          
}
UTILISATEUR_PAR_DEFAUT = 1       


def get_db_connection():
    """Ouvre une connexion a la base MySQL."""
    return mysql.connector.connect(**DB_CONFIG)


def lire(sql: str, params: tuple = ()) -> list[dict]:
    """Execute un SELECT et retourne les lignes sous forme de dictionnaires."""
    conn = get_db_connection()
    try:
        curseur = conn.cursor(dictionary=True)
        curseur.execute(sql, params)
        return curseur.fetchall()
    finally:
        conn.close()


def ecrire(sql: str, params: tuple = ()) -> int:
    """Execute un INSERT / UPDATE / DELETE / CALL (valide automatiquement)."""
    conn = get_db_connection()
    try:
        curseur = conn.cursor()
        curseur.execute(sql, params)
        return curseur.lastrowid
    finally:
        conn.close()