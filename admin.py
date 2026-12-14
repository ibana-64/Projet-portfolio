"""Étape 5 — L'espace d'administration (adresse /admin/...).

Vous seul(e) devez pouvoir écrire un article ou lire vos messages.
Principe :
  1. /admin/connexion vérifie l'identifiant et le mot de passe ;
  2. s'ils sont bons, on écrit session["admin"] = identifiant. Flask range
     la session dans un cookie SIGNÉ avec la clé secrète : le visiteur peut
     le lire mais pas le falsifier ;
  3. chaque route protégée porte le décorateur @login_requis (fourni), qui
     renvoie vers /admin/connexion si session ne contient pas "admin".

Les routes qui MODIFIENT quelque chose n'acceptent que POST : un simple
lien (GET) ne doit jamais pouvoir supprimer un article.
"""
from functools import wraps

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash

import db

admin = Blueprint("admin", __name__)


# --------------------------------------------------------------------------
# Fourni
# --------------------------------------------------------------------------
def login_requis(vue):
    """Décorateur : la route n'est accessible qu'une fois connecté."""
    @wraps(vue)
    def vue_protegee(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("admin.connexion", suivant=request.path))
        return vue(*args, **kwargs)
    return vue_protegee


@admin.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.clear()
    flash("Vous êtes déconnecté(e).", "info")
    return redirect(url_for("pages.accueil"))


@admin.route("/messages")
@login_requis
def messages():
    return render_template("admin/messages.html", messages=db.lister_messages())


# --------------------------------------------------------------------------
# À écrire
# --------------------------------------------------------------------------
def verifier_admin(identifiant, mot_de_passe):
    """True si le couple identifiant / mot de passe est celui de la table admin."""
    compte = db.requete("SELECT * FROM admin WHERE id = 1", une=True)
    if compte is None:
        return False

    if identifiant != compte["identifiant"]:
        return False

    mot_de_passe_ok = check_password_hash(compte["mot_de_passe_hash"], mot_de_passe)
    return mot_de_passe_ok


@admin.route("/connexion", methods=["GET", "POST"])
def connexion():
    """Gabarit admin/connexion.html (aucune variable)."""
    if request.method == "POST":
        identifiant = request.form.get("identifiant", "").strip()
        mot_de_passe = request.form.get("mot_de_passe", "")

        if verifier_admin(identifiant, mot_de_passe):
            session["admin"] = identifiant
            flash("Bienvenue !", "succes")

            suivant = request.args.get("suivant", "")
            if suivant.startswith("/admin/"):
                return redirect(suivant)
            return redirect(url_for("admin.tableau"))

        flash("Identifiant ou mot de passe incorrect.", "erreur")
        return render_template("admin/connexion.html"), 401

    return render_template("admin/connexion.html")


@admin.route("/")
@login_requis
def tableau():
    """Gabarit admin/tableau.html ; variables : nb_publies, nb_brouillons, nb_non_lus."""
    nb_publies = db.compter_articles(publies_seulement=True)
    nb_total = db.compter_articles(publies_seulement=False)
    nb_brouillons = nb_total - nb_publies
    nb_non_lus = db.compter_messages_non_lus()

    return render_template(
        "admin/tableau.html",
        nb_publies=nb_publies,
        nb_brouillons=nb_brouillons,
        nb_non_lus=nb_non_lus,
    )


@admin.route("/articles")
@login_requis
def articles():
    """Gabarit admin/articles.html ; variable : articles (TOUS, brouillons compris)."""
    tous_les_articles = db.lister_articles(publies_seulement=False)

    return render_template(
        "admin/articles.html",
        articles=tous_les_articles,
    )


def lire_formulaire_article(formulaire):
    """Lit le formulaire d'article ; renvoie (valeurs, erreurs)."""
    titre = formulaire.get("titre", "").strip()
    contenu = formulaire.get("contenu", "").strip()
    est_publie = "publie" in formulaire

    valeurs = {
        "titre": titre,
        "contenu": contenu,
        "publie": est_publie,
    }

    erreurs = {}
    if titre == "":
        erreurs["titre"] = "Le titre est obligatoire."
    if contenu == "":
        erreurs["contenu"] = "Le contenu est obligatoire."

    return valeurs, erreurs


@admin.route("/articles/nouveau", methods=["GET", "POST"])
@login_requis
def nouvel_article():
    """Gabarit admin/article_form.html ; variables : valeurs, erreurs, article."""
    if request.method == "POST":
        valeurs, erreurs = lire_formulaire_article(request.form)
        if len(erreurs) > 0:
            return render_template(
                "admin/article_form.html",
                valeurs=valeurs,
                erreurs=erreurs,
                article=None,
            ), 400

        db.creer_article(valeurs["titre"], valeurs["contenu"], valeurs["publie"])
        flash("Article créé.", "succes")
        return redirect(url_for("admin.articles"))

    valeurs_vides = {"titre": "", "contenu": "", "publie": False}
    return render_template(
        "admin/article_form.html",
        valeurs=valeurs_vides,
        erreurs={},
        article=None,
    )


@admin.route("/articles/<int:id_article>/modifier", methods=["GET", "POST"])
@login_requis
def modifier_article(id_article):
    """Même gabarit que nouvel_article, avec article = l'article modifié."""
    art = db.article_par_id(id_article)
    if art is None:
        abort(404)

    if request.method == "POST":
        valeurs, erreurs = lire_formulaire_article(request.form)
        if len(erreurs) > 0:
            return render_template(
                "admin/article_form.html",
                valeurs=valeurs,
                erreurs=erreurs,
                article=art,
            ), 400

        db.modifier_article(id_article, valeurs["titre"], valeurs["contenu"], valeurs["publie"])
        flash("Article modifié.", "succes")
        return redirect(url_for("admin.articles"))

    valeurs = {
        "titre": art["titre"],
        "contenu": art["contenu"],
        "publie": bool(art["publie"]),
    }
    return render_template(
        "admin/article_form.html",
        valeurs=valeurs,
        erreurs={},
        article=art,
    )


@admin.route("/articles/<int:id_article>/supprimer", methods=["POST"])
@login_requis
def supprimer_article(id_article):
    """POST seulement. Article inconnu → 404 ; sinon supprime et redirige."""
    supprime = db.supprimer_article(id_article)
    if supprime == False:
        abort(404)

    flash("Article supprimé.", "succes")
    return redirect(url_for("admin.articles"))


@admin.route("/messages/<int:id_message>/lu", methods=["POST"])
@login_requis
def message_lu(id_message):
    """POST seulement. Message inconnu → 404 ; sinon marque comme lu."""
    modifie = db.marquer_lu(id_message)
    if modifie == False:
        abort(404)

    return redirect(url_for("admin.messages"))