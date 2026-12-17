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
        
def get_articles() -> list[dict]:
    """Tous les articles, du plus recent au plus ancien (via la vue)."""
    return lire("SELECT * FROM vue_articles ORDER BY date_creation DESC")


def get_article(article_id: int) -> dict | None:
    """Un article, ou None s'il n'existe pas."""
    resultat = lire("SELECT * FROM vue_articles WHERE id = %s", (article_id,))
    return resultat[0] if resultat else None


def get_categories() -> list[dict]:
    return lire("SELECT * FROM categories ORDER BY nom")


def creer_article(titre: str, contenu: str, categorie_id: int | None = None,
                  utilisateur_id: int = UTILISATEUR_PAR_DEFAUT) -> int:
    """Cree un article. Si categorie_id est None, le trigger met la categorie 1."""
    return ecrire(
        "INSERT INTO articles (titre, contenu, utilisateur_id, categorie_id) "
        "VALUES (%s, %s, %s, %s)",
        (titre, contenu, utilisateur_id, categorie_id),
    )


def supprimer_article(article_id: int) -> None:
    """Supprime un article ET ses commentaires : tout ou rien (transaction)."""
    conn = get_db_connection()
    try:
        conn.start_transaction()                     
        curseur = conn.cursor()
        curseur.execute("DELETE FROM commentaires WHERE article_id = %s", (article_id,))
        curseur.execute("DELETE FROM articles WHERE id = %s", (article_id,))
        conn.commit()                                
    except mysql.connector.Error:
        conn.rollback()                               
        raise
    finally:
        conn.close()

def get_commentaires(article_id: int) -> list[dict]:
    return lire(
        "SELECT * FROM vue_commentaires WHERE article_id = %s ORDER BY date_creation",
        (article_id,),
    )


def ajouter_commentaire(article_id: int, contenu: str,
                        utilisateur_id: int = UTILISATEUR_PAR_DEFAUT) -> None:
    """Appelle la procedure stockee (le trigger refuse les commentaires vides)."""
    ecrire("CALL ajouter_commentaire(%s, %s, %s)", (article_id, utilisateur_id, contenu))


def compter() -> tuple[int, int]:
    """Retourne (nombre d'articles, nombre de commentaires)."""
    nb_articles = lire("SELECT COUNT(*) AS n FROM articles")[0]["n"]
    nb_commentaires = lire("SELECT COUNT(*) AS n FROM commentaires")[0]["n"]
    return nb_articles, nb_commentaires


def get_articles_les_plus_commentes() -> list[dict]:
    """Article(s) avec le plus de commentaires (vue + MAX, comme l'exercice 1)."""
    return lire(
        "SELECT * FROM vue_articles_commentes "
        "WHERE nb_commentaires = (SELECT MAX(nb_commentaires) FROM vue_articles_commentes)"
    )
