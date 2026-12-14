"""Étape 6 — L'API JSON (adresse /api/...).

Les mêmes données que les pages, mais en JSON : un autre programme (une
application mobile, un script Python avec requests, le site d'un ami…)
peut les lire sans analyser du HTML. jsonify(objet) transforme un dict ou
une liste Python en réponse JSON.

Essayez dans le navigateur :  http://127.0.0.1:5000/api/profil
ou en Python :
    import requests
    print(requests.get("http://127.0.0.1:5000/api/projets").json())

La première route est écrite : elle sert de modèle.
"""
from flask import Blueprint, jsonify, request, url_for

import db
from outils import extraire_resume

api = Blueprint("api", __name__)


@api.route("/profil")
def profil():
    le_profil = db.lire_profil()
    if le_profil is None:
        return jsonify({"erreur": "profil introuvable"}), 404
    return jsonify(le_profil)


@api.route("/projets")
def projets():
    """La liste des projets, filtrée par ?techno=..."""
    filtre_techno = request.args.get("techno")
    liste_projets = db.lister_projets(techno=filtre_techno)
    return jsonify(liste_projets)


@api.route("/projets/<slug>")
def projet(slug):
    """Un projet ; inconnu → {"erreur": "projet introuvable"} avec le code 404."""
    le_projet = db.projet_par_slug(slug)
    if le_projet is None:
        return jsonify({"erreur": "projet introuvable"}), 404
    return jsonify(le_projet)


@api.route("/articles")
def articles():
    """Les articles PUBLIÉS, sans leur contenu complet."""
    liste_articles = db.lister_articles(publies_seulement=True)
    resultat = []

    for art in liste_articles:
        resume_article = extraire_resume(art["contenu"])
        url_complete = url_for("pages.article", slug=art["slug"], _external=True)

        donnees_article = {
            "titre": art["titre"],
            "slug": art["slug"],
            "cree_le": art["cree_le"],
            "resume": resume_article,
            "url": url_complete,
        }
        resultat.append(donnees_article)

    return jsonify(resultat)


@api.route("/cv")
def cv():
    """Le CV complet au format JSON."""
    donnees_cv = {
        "profil": db.lire_profil(),
        "experiences": db.lister_experiences("pro"),
        "formations": db.lister_experiences("formation"),
        "competences": db.competences_par_categorie(),
    }
    return jsonify(donnees_cv)