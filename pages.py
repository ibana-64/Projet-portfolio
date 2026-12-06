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
from a_faire import AFaire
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
    """Gabarit cv.html ; variables : experiences (catégorie "pro"),
    formations (catégorie "formation"), competences (le dict de
    competences_par_categorie)."""
    # À FAIRE (étape 3)
    
    return render_template(
        "cv.html",
        experiences=db.lister_experiences("pro"),
        formations=db.lister_experiences("formation"),
        competences=db.competences_par_categorie(),
    )


@pages.route("/projets")
def projets():
    """Gabarit projets.html ; variables : projets, technologies (toutes,
    pour les boutons de filtre), techno (le filtre choisi, ou None).
    Le filtre arrive dans l'URL :  /projets?techno=Flask"""
    # À FAIRE (étape 3)
    # Indice : request.args.get("techno") renvoie la valeur, ou None si elle est absente.
    
    techno = request.args.get("techno")
    return render_template(
        "projets.html",
        projets=db.lister_projets(techno=techno),
        technologies=db.toutes_technologies(),
        techno=techno,
    )


@pages.route("/projets/<slug>")
def projet(slug):
    """Gabarit projet.html ; variable : projet. Projet inconnu → 404."""
    # À FAIRE (étape 3)
    # Indice : abort(404) interrompt la fonction et renvoie la page « introuvable ».
    
    element = db.projet_par_slug(slug)
    if element is None:
        abort(404)
    return render_template("projet.html", projet=element)


@pages.route("/blog")
def blog():
    """Gabarit blog.html ; variables : articles (ceux de la page), pagination
    (le dict de paginer). Seuls les articles PUBLIÉS apparaissent ; le nombre
    par page est current_app.config["ARTICLES_PAR_PAGE"]. La page arrive dans
    l'URL :  /blog?page=2  (page 1 si absente ou pas un nombre)."""
    # À FAIRE (étape 3)
    # Indice : request.args.get("page", 1, type=int) convertit en entier, et renvoie 1 en cas d'échec.
    #          Ordre : compter_articles() → paginer(...) → lister_articles(limite=..., decalage=...).
    
    page_demandee = request.args.get("page", 1, type=int)
    par_page = current_app.config["ARTICLES_PAR_PAGE"]
    total = db.compter_articles(publies_seulement=True)
    pagination = paginer(total, page_demandee, par_page)
    articles = db.lister_articles(
        publies_seulement=True,
        limite=par_page,
        decalage=pagination["decalage"],
    )
    return render_template(
        "blog.html",
        articles=articles,
        pagination=pagination,
    )


@pages.route("/blog/<slug>")
def article(slug):
    """Gabarit article.html ; variables : article, minutes (temps de lecture).
    Article inconnu OU brouillon → 404."""
    # À FAIRE (étape 3)
    
    art = db.article_par_slug(slug, publies_seulement=True)
    if art is None:
        abort(404)
    return render_template(
        "article.html",
        article=art,
        minutes=temps_de_lecture(art["contenu"]),
    )


@pages.route("/contact", methods=["GET", "POST"])
def contact():
    """Gabarit contact.html ; variables : erreurs (dict) et valeurs (ce que
    le visiteur a déjà tapé, pour ne pas lui faire tout retaper).

    GET  : formulaire vide (erreurs = {}, valeurs = {}).
    POST : valider_contact(request.form)
           - erreurs → on réaffiche le formulaire, avec le code HTTP 400 ;
           - sinon   → ajouter_message(...) avec les valeurs SANS les espaces
             autour, flash("Merci, votre message a bien été envoyé.", "succes"),
             puis redirect vers la page de contact (GET).
    Anti-robot : le formulaire contient un champ caché « site_web » qu'un
    humain ne voit pas. S'il est rempli, faites comme si tout allait bien
    (même flash, même redirection) mais N'ENREGISTREZ RIEN.
    """
    # À FAIRE (étape 4)
    # Indice : Une réponse avec un code : return render_template(...), 400
    #          Le motif « POST → redirect → GET » évite qu'un F5 renvoie le formulaire une 2e fois.
    
    if request.method == "POST":
        valeurs = {
            "nom": request.form.get("nom", "").strip(),
            "email": request.form.get("email", "").strip(),
            "sujet": request.form.get("sujet", "").strip(),
            "message": request.form.get("message", "").strip(),
        }
        erreurs = valider_contact(valeurs)
        if erreurs:
            return render_template("contact.html", erreurs=erreurs, valeurs=valeurs), 400

        honeypot = request.form.get("site_web", "").strip()
        if not honeypot:
            db.ajouter_message(
                valeurs["nom"],
                valeurs["email"],
                valeurs["sujet"],
                valeurs["message"],
            )

        flash("Merci, votre message a bien été envoyé.", "succes")
        return redirect(url_for("pages.contact"))

    return render_template("contact.html", erreurs={}, valeurs={})
