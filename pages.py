"""Étapes 3 et 4 — Les pages publiques du portfolio.

Une route = une URL + une fonction qui RENVOIE la réponse. Ici, presque
toujours : render_template("gabarit.html", variable=valeur, ...).
Le gabarit (dossier templates/) est fourni : il attend des variables
précises, listées en tête de chaque fichier HTML et dans le sujet.

La route accueil() est écrite : elle sert de modèle.
"""
from flask import (Blueprint, abort, current_app, flash, redirect,
                   render_template, request, url_for)

import db
from outils import paginer, temps_de_lecture, valider_contact

pages = Blueprint("pages", __name__)


@pages.route("/")
def accueil():
    return render_template(
        "accueil.html",
        projets=db.lister_projets(limite=3),
        articles=db.lister_articles(limite=3),
    )


@pages.route("/cv")
def cv():
    """Gabarit cv.html ; variables : experiences, formations, competences."""
    liste_experiences = db.lister_experiences("pro")
    liste_formations = db.lister_experiences("formation")
    dict_competences = db.competences_par_categorie()

    return render_template(
        "cv.html",
        experiences=liste_experiences,
        formations=liste_formations,
        competences=dict_competences,
    )


@pages.route("/projets")
def projets():
    """Gabarit projets.html ; variables : projets, technologies, techno."""
    filtre_techno = request.args.get("techno")
    liste_projets = db.lister_projets(techno=filtre_techno)
    liste_technologies = db.toutes_technologies()

    return render_template(
        "projets.html",
        projets=liste_projets,
        technologies=liste_technologies,
        techno=filtre_techno,
    )


@pages.route("/projets/<slug>")
def projet(slug):
    """Gabarit projet.html ; variable : projet. Projet inconnu → 404."""
    le_projet = db.projet_par_slug(slug)
    if le_projet is None:
        abort(404)

    return render_template("projet.html", projet=le_projet)


@pages.route("/blog")
def blog():
    """Gabarit blog.html ; variables : articles, pagination, q."""
    page_demandee = request.args.get("page", 1, type=int)
    recherche = request.args.get("q", "").strip()
    if recherche == "":
        recherche = None

    par_page = current_app.config["ARTICLES_PAR_PAGE"]

    total_articles = db.compter_articles(publies_seulement=True, recherche=recherche)
    infos_pagination = paginer(total_articles, page_demandee, par_page)
    liste_articles = db.lister_articles(
        publies_seulement=True,
        limite=par_page,
        decalage=infos_pagination["decalage"],
        recherche=recherche,
    )

    return render_template(
        "blog.html",
        articles=liste_articles,
        pagination=infos_pagination,
        q=recherche,
    )


@pages.route("/blog/<slug>")
def article(slug):
    """Gabarit article.html ; variables : article, minutes."""
    l_article = db.article_par_slug(slug, publies_seulement=True)
    if l_article is None:
        abort(404)

    db.incrementer_vues(l_article["id"])
    temps_lecture = temps_de_lecture(l_article["contenu"])

    return render_template(
        "article.html",
        article=l_article,
        minutes=temps_lecture,
    )


@pages.route("/contact", methods=["GET", "POST"])
def contact():
    """Gabarit contact.html ; variables : erreurs et valeurs."""
    if request.method == "POST":
        valeurs = {
            "nom": request.form.get("nom", "").strip(),
            "email": request.form.get("email", "").strip(),
            "sujet": request.form.get("sujet", "").strip(),
            "message": request.form.get("message", "").strip(),
        }

        erreurs = valider_contact(valeurs)
        if len(erreurs) > 0:
            return render_template("contact.html", erreurs=erreurs, valeurs=valeurs), 400

        champ_piege = request.form.get("site_web", "").strip()
        if champ_piege == "":
            db.ajouter_message(
                valeurs["nom"],
                valeurs["email"],
                valeurs["sujet"],
                valeurs["message"],
            )

        flash("Merci, votre message a bien été envoyé.", "succes")
        return redirect(url_for("pages.contact"))

    return render_template("contact.html", erreurs={}, valeurs={})