from flask import Flask, render_template, request, redirect, url_for, abort, flash
import mysql.connector

from database import (get_articles, get_article, get_categories, creer_article,ßsupprimer_article, get_commentaires, ajouter_commentaire,compter, get_articles_les_plus_commentes)

app = Flask(__name__)
app.secret_key = "change-moi" 