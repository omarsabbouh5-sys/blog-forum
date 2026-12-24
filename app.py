from flask import (Flask, render_template, request, redirect, url_for, abort,
                   flash, session, g)
import mysql.connector

import re
from functools import wraps

from werkzeug.security import generate_password_hash, check_password_hash

from database import (get_utilisateur, get_utilisateur_par_nom, creer_utilisateur,
                      get_articles, get_article, get_categories, creer_article,
                      supprimer_article, get_commentaires, get_commentaire,
                      ajouter_commentaire, supprimer_commentaire, compter,
                      get_articles_les_plus_commentes)

app = Flask(__name__)
app.secret_key = "change-moi"   # necessaire pour flash() (messages d'erreur)

REGEX_NOM = re.compile(r"[A-Za-z0-9_.-]{3,30}")
REGEX_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MOT_DE_PASSE_MIN = 6

@app.before_request
def charger_utilisateur():
    """Avant chaque page : retrouve l'utilisateur connecte (g.user) ou None."""
    g.user = None
    if request.endpoint == "static":
        return
    utilisateur_id = session.get("user_id")
    if utilisateur_id:
        g.user = get_utilisateur(utilisateur_id)
        if g.user is None:          # le compte n'existe plus
            session.clear()


def peut_supprimer(auteur_id) -> bool:
    """Vrai si l'utilisateur connecte est l'auteur du contenu ou un admin."""
    utilisateur = getattr(g, "user", None)
    if utilisateur is None:
        return False
    return utilisateur["role"] == "admin" or utilisateur["id"] == auteur_id


@app.context_processor
def variables_pour_les_templates():
    """Rend `user` et `peut_supprimer` disponibles dans tous les templates."""
    return {"user": getattr(g, "user", None), "peut_supprimer": peut_supprimer}


@app.template_filter("date_fr")
def date_fr(date) -> str:
    return date.strftime("%d/%m/%Y à %H:%M") if date else ""


def login_required(vue):
    """Decorateur : redirige vers la connexion si personne n'est connecte."""
    @wraps(vue)
    def verifier(*args, **kwargs):
        if g.user is None:
            flash("Connectez-vous pour continuer.", "erreur")
            return redirect(url_for("login", suivant=request.path))
        return vue(*args, **kwargs)
    return verifier


def cible_sure(cible: str | None) -> str:
    """N'accepte que les adresses internes (evite les redirections vers un autre site)."""
    if cible and cible.startswith("/") and not cible.startswith("//"):
        return cible
    return url_for("accueil")

@app.route('/')
def accueil():
    return render_template('index.html', articles=get_articles())



@app.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    if request.method == 'POST':
        titre = request.form['titre'].strip()
        contenu = request.form['contenu'].strip()
        categorie_id = request.form.get('categorie_id')
        if not titre or not contenu:
            flash("Le titre et le contenu sont obligatoires", "erreur")
        else:
            creer_article(titre, contenu, int(categorie_id) if categorie_id else None)
            return redirect(url_for('accueil'))
    return render_template('create.html', categories=get_categories(), form=request.form)


@app.route('/article/<int:article_id>', methods=('GET', 'POST'))
def article(article_id):
    art = get_article(article_id)
    if art is None:
        abort(404)
    if request.method == 'POST':
        if g.user is None:
            flash("Connectez-vous pour commenter.", "erreur")
            return redirect(url_for('login', suivant=request.path))
        try:
            ajouter_commentaire(article_id, request.form['contenu'], g.user["id"])
        except mysql.connector.Error as erreur:
            flash(erreur.msg, "erreur")    # message du trigger / de la procedure (SIGNAL)
        return redirect(url_for('article', article_id=article_id))
    return render_template('article.html', article=art,
                           commentaires=get_commentaires(article_id))

@app.route('/article/<int:article_id>/supprimer', methods=('POST',))
@login_required
def supprimer(article_id):
    art = get_article(article_id)
    if art is None:
        abort(404)
    if not peut_supprimer(art["utilisateur_id"]):
        abort(403)
    supprimer_article(article_id)
    flash("L’article a été supprimé.", "succes")
    return redirect(url_for('accueil'))

@app.route('/commentaire/<int:commentaire_id>/supprimer', methods=('POST',))
@login_required
def supprimer_un_commentaire(commentaire_id):
    commentaire = get_commentaire(commentaire_id)
    if commentaire is None:
        abort(404)
    if not peut_supprimer(commentaire["utilisateur_id"]):
        abort(403)
    supprimer_commentaire(commentaire_id)
    flash("Le commentaire a été supprimé.", "succes")
    return redirect(url_for('article', article_id=commentaire["article_id"]))

@app.route('/stats')
def stats():
    nb_articles, nb_commentaires, nb_membres = compter()
    return render_template('stats.html', nb_articles=nb_articles,
                           nb_commentaires=nb_commentaires, nb_membres=nb_membres,
                           populaires=get_articles_les_plus_commentes())

@app.route('/inscription', methods=('GET', 'POST'))
def register():
    if g.user is not None:
        return redirect(url_for('accueil'))
    if request.method == 'POST':
        nom = request.form['nom_utilisateur'].strip()
        email = request.form['email'].strip()
        mot_de_passe = request.form['mot_de_passe']
        confirmation = request.form['confirmation']

        if not REGEX_NOM.fullmatch(nom):
            flash("Le nom d’utilisateur doit contenir 3 à 30 caractères "
                  "(lettres, chiffres, _ . -).", "erreur")
        elif not REGEX_EMAIL.fullmatch(email):
            flash("Adresse e-mail invalide.", "erreur")
        elif len(mot_de_passe) < MOT_DE_PASSE_MIN:
            flash(f"Le mot de passe doit contenir au moins {MOT_DE_PASSE_MIN} caractères.",
                  "erreur")
        elif mot_de_passe != confirmation:
            flash("Les deux mots de passe ne sont pas identiques.", "erreur")
        else:
            try:
                utilisateur_id = creer_utilisateur(
                    nom, email, generate_password_hash(mot_de_passe, method="pbkdf2:sha256"))
            except mysql.connector.IntegrityError:
                flash("Ce nom d’utilisateur ou cette adresse e-mail est déjà utilisé.",
                      "erreur")
            else:
                session.clear()
                session["user_id"] = utilisateur_id
                flash(f"Bienvenue sur Thoughts, {nom} !", "succes")
                return redirect(url_for('accueil'))
    return render_template('register.html', form=request.form)


@app.route('/connexion', methods=('GET', 'POST'))
def login():
    if g.user is not None:
        return redirect(url_for('accueil'))
    suivant = request.values.get('suivant', '')
    if request.method == 'POST':
        nom = request.form['nom_utilisateur'].strip()
        utilisateur = get_utilisateur_par_nom(nom)
        if utilisateur and check_password_hash(utilisateur["mot_de_passe"],
                                               request.form['mot_de_passe']):
            session.clear()
            session["user_id"] = utilisateur["id"]
            flash(f"Content de vous revoir, {utilisateur['nom_utilisateur']} !", "succes")
            return redirect(cible_sure(suivant))
        flash("Nom d’utilisateur ou mot de passe incorrect.", "erreur")
    return render_template('login.html', form=request.form, suivant=suivant)


@app.route('/deconnexion', methods=('POST',))
def logout():
    session.clear()
    flash("Vous êtes déconnecté.", "succes")
    return redirect(url_for('accueil'))

if __name__ == '__main__':
    app.run(debug=True)
