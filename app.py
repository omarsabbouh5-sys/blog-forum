from flask import Flask, render_template, request, redirect, url_for, abort, flash
import mysql.connector

from database import (get_articles, get_article, get_categories, creer_article,supprimer_article, get_commentaires, ajouter_commentaire,compter, get_articles_les_plus_commentes)

app = Flask(__name__)
app.secret_key = "change-moi" 

@app.route('/')
def accueil():
    return render_template('index.html', articles=get_articles())


@app.route('/create', methods=('GET', 'POST'))
def create():
    if request.method == 'POST':
        titre = request.form['titre'].strip()
        contenu = request.form['contenu'].strip()
        categorie_id = request.form.get('categorie_id')
        if not titre or not contenu:
            flash("Le titre et le contenu sont obligatoires")
        else:
            creer_article(titre, contenu, int(categorie_id) if categorie_id else None)
            return redirect(url_for('accueil'))
    return render_template('create.html', categories=get_categories())

@app.route('/article/<int:article_id>', methods=('GET', 'POST'))
def article(article_id):
    art = get_article(article_id)
    if art is None:
        abort(404)
    if request.method == 'POST':
        try:
            ajouter_commentaire(article_id, request.form['contenu'])
        except mysql.connector.Error as erreur:
            flash(erreur.msg)   
        return redirect(url_for('article', article_id=article_id))
    return render_template('article.html', article=art,
                           commentaires=get_commentaires(article_id))

@app.route('/article/<int:article_id>/supprimer', methods=('POST',))
def supprimer(article_id):
    supprimer_article(article_id)
    return redirect(url_for('accueil'))


@app.route('/stats')
def stats():
    nb_articles, nb_commentaires = compter()
    return render_template('stats.html', nb_articles=nb_articles,
                           nb_commentaires=nb_commentaires,
                           populaires=get_articles_les_plus_commentes())


if __name__ == '__main__':
    app.run(debug=True)
