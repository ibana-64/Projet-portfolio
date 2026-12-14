"""Étape 2 — Accès à la base de données SQLite.

Tout le SQL du site est dans ce fichier, et nulle part ailleurs : les
routes (pages.py, admin.py, api.py) appellent ces fonctions, sans jamais
écrire de requête elles-mêmes.

RÈGLE DE SÉCURITÉ, sans exception : une valeur venue de l'extérieur
(formulaire, URL) n'est JAMAIS collée dans le texte SQL avec + ou un
f-string. On écrit un « ? » et on passe la valeur à part :

    requete("SELECT * FROM projets WHERE slug = ?", (slug,), une=True)

sinon, n'importe quel visiteur peut faire exécuter son propre SQL
(« injection SQL »).

Chaque fonction RENVOIE des dict (ou une liste de dict), jamais des objets
sqlite3 : les pages et l'API JSON les utilisent directement.
"""
import sqlite3
from datetime import datetime

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash

from outils import liste_technologies, slugifier


# --------------------------------------------------------------------------
# Fourni : connexion, création des tables, commandes flask
# --------------------------------------------------------------------------
def connexion():
    """La connexion à la base, ouverte une fois par requête HTTP (dans g)."""
    if "bdd" not in g:
        g.bdd = sqlite3.connect(current_app.config["BASE_DE_DONNEES"])
        g.bdd.row_factory = sqlite3.Row
        g.bdd.execute("PRAGMA foreign_keys = ON")
    return g.bdd


def fermer_connexion(exception=None):
    bdd = g.pop("bdd", None)
    if bdd is not None:
        bdd.close()


def requete(sql, parametres=(), une=False):
    """Exécute un SELECT et renvoie une liste de dict (ou UN dict / None
    si une=True)."""
    curseur = connexion().execute(sql, parametres)
    lignes = curseur.fetchall()
    curseur.close()
    if une:
        return dict(lignes[0]) if lignes else None
    return [dict(ligne) for ligne in lignes]


def executer(sql, parametres=()):
    """Exécute un INSERT / UPDATE / DELETE, l'enregistre (commit), et
    renvoie le curseur : curseur.lastrowid est l'id de la ligne insérée,
    curseur.rowcount le nombre de lignes modifiées."""
    bdd = connexion()
    curseur = bdd.execute(sql, parametres)
    bdd.commit()
    return curseur


def maintenant():
    """Date et heure actuelles, au format « AAAA-MM-JJ HH:MM »."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def init_db():
    with current_app.open_resource("schema.sql") as fichier:
        connexion().executescript(fichier.read().decode("utf-8"))


def creer_admin(identifiant, mot_de_passe):
    executer("DELETE FROM admin")
    executer("INSERT INTO admin (id, identifiant, mot_de_passe_hash) VALUES (1, ?, ?)",
             (identifiant, generate_password_hash(mot_de_passe)))


@click.command("init-db")
def commande_init_db():
    """Efface et recrée toutes les tables."""
    init_db()
    click.echo("Base de données initialisée.")


@click.command("creer-admin")
@click.option("--identifiant", prompt=True)
@click.password_option("--mot-de-passe", prompt="Mot de passe")
def commande_creer_admin(identifiant, mot_de_passe):
    """Crée (ou remplace) le compte administrateur."""
    creer_admin(identifiant, mot_de_passe)
    click.echo(f"Administrateur « {identifiant} » enregistré.")


def init_app(app):
    app.teardown_appcontext(fermer_connexion)
    app.cli.add_command(commande_init_db)
    app.cli.add_command(commande_creer_admin)


# --------------------------------------------------------------------------
# Profil, CV — la première fonction est écrite (modèle)
# --------------------------------------------------------------------------
def lire_profil():
    """Le profil (un dict), ou None si la table est vide."""
    return requete("SELECT * FROM profil WHERE id = 1", une=True)


def lister_experiences(categorie):
    """Les expériences de la catégorie "pro" ou "formation", les plus
    récentes d'abord (tri sur la colonne debut, décroissant)."""
    sql = "SELECT * FROM experiences WHERE categorie = ? ORDER BY debut DESC, id DESC"
    return requete(sql, (categorie,))


def competences_par_categorie():
    """Les compétences regroupées par catégorie."""
    sql = "SELECT nom, categorie, niveau FROM competences ORDER BY categorie, niveau DESC, nom"
    lignes = requete(sql)

    resultat = {}
    for ligne in lignes:
        cat = ligne["categorie"]
        if cat not in resultat:
            resultat[cat] = []

        competence = {
            "nom": ligne["nom"],
            "niveau": ligne["niveau"]
        }
        resultat[cat].append(competence)

    return resultat


# --------------------------------------------------------------------------
# Projets
# --------------------------------------------------------------------------
def lister_projets(limite=None, techno=None):
    """Les projets, les plus récents d'abord."""
    projets = requete("SELECT * FROM projets ORDER BY date DESC, id DESC")
    resultat = []

    for projet in projets:
        techs = liste_technologies(projet["technologies"])
        projet["technologies"] = techs

        if techno is None:
            resultat.append(projet)
        else:
            trouve = False
            for t in techs:
                if t.lower() == techno.lower():
                    trouve = True
            if trouve:
                resultat.append(projet)

    if limite is not None:
        return resultat[:limite]
    return resultat


def projet_par_slug(slug):
    """Le projet dont le slug est donné (technologies en liste), ou None."""
    projet = requete("SELECT * FROM projets WHERE slug = ?", (slug,), une=True)
    if projet is None:
        return None

    projet["technologies"] = liste_technologies(projet["technologies"])
    return projet


def projet_par_id(id_projet):
    """Le projet dont l'id est donné (technologies en liste), ou None."""
    projet = requete("SELECT * FROM projets WHERE id = ?", (id_projet,), une=True)
    if projet is None:
        return None

    projet["technologies"] = liste_technologies(projet["technologies"])
    return projet


def toutes_technologies():
    """Toutes les technologies citées par au moins un projet, sans doublon."""
    deja_vues = []
    technologies = []

    for projet in lister_projets():
        for tech in projet["technologies"]:
            minuscule = tech.lower()
            if minuscule not in deja_vues:
                deja_vues.append(minuscule)
                technologies.append(tech)

    return sorted(technologies, key=str.lower)


def slug_projet_disponible(titre):
    """Un slug pour `titre` qu'aucun projet n'utilise encore."""
    base = slugifier(titre)
    candidat = base
    compteur = 2

    while requete("SELECT id FROM projets WHERE slug = ?", (candidat,), une=True) is not None:
        candidat = base + "-" + str(compteur)
        compteur = compteur + 1

    return candidat


def creer_projet(titre, resume, description, technologies, lien_code, lien_demo, date):
    """Insère un projet et renvoie son id."""
    slug = slug_projet_disponible(titre)
    if isinstance(technologies, list):
        technologies = ", ".join(technologies)

    sql = """INSERT INTO projets (titre, slug, resume, description, technologies, lien_code, lien_demo, date)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
    curseur = executer(
        sql,
        (titre, slug, resume, description, technologies, lien_code or None, lien_demo or None, date),
    )
    return curseur.lastrowid


def modifier_projet(id_projet, titre, resume, description, technologies, lien_code, lien_demo, date):
    """Met à jour un projet existant."""
    if isinstance(technologies, list):
        technologies = ", ".join(technologies)

    sql = """UPDATE projets
             SET titre = ?, resume = ?, description = ?, technologies = ?, lien_code = ?, lien_demo = ?, date = ?
             WHERE id = ?"""
    curseur = executer(
        sql,
        (titre, resume, description, technologies, lien_code or None, lien_demo or None, date, id_projet),
    )
    return curseur.rowcount > 0


def supprimer_projet(id_projet):
    """Supprime le projet. Renvoie True s'il existait, False sinon."""
    curseur = executer("DELETE FROM projets WHERE id = ?", (id_projet,))
    return curseur.rowcount > 0


# --------------------------------------------------------------------------
# Articles du blog
# --------------------------------------------------------------------------
def compter_articles(publies_seulement=True, recherche=None):
    """Nombre d'articles (seulement les publiés, ou tous, avec recherche optionnelle)."""
    conditions = []
    params = []

    if publies_seulement:
        conditions.append("publie = 1")
    if recherche:
        conditions.append("(titre LIKE ? OR contenu LIKE ?)")
        motif = f"%{recherche}%"
        params.extend([motif, motif])

    sql = "SELECT COUNT(*) AS n FROM articles"
    if conditions:
        sql = sql + " WHERE " + " AND ".join(conditions)

    ligne = requete(sql, tuple(params), une=True)
    if ligne is None:
        return 0
    return ligne["n"]


def lister_articles(publies_seulement=True, limite=None, decalage=0, recherche=None):
    """Les articles, du plus récent au plus ancien."""
    conditions = []
    params = []

    if publies_seulement:
        conditions.append("publie = 1")
    if recherche:
        conditions.append("(titre LIKE ? OR contenu LIKE ?)")
        motif = f"%{recherche}%"
        params.extend([motif, motif])

    sql = "SELECT * FROM articles"
    if conditions:
        sql = sql + " WHERE " + " AND ".join(conditions)

    sql = sql + " ORDER BY cree_le DESC, id DESC"

    if limite is not None:
        sql = sql + " LIMIT ? OFFSET ?"
        params.append(limite)
        params.append(decalage)

    return requete(sql, tuple(params))


def article_par_slug(slug, publies_seulement=True):
    """L'article dont le slug est donné, ou None."""
    if publies_seulement:
        sql = "SELECT * FROM articles WHERE slug = ? AND publie = 1"
    else:
        sql = "SELECT * FROM articles WHERE slug = ?"

    return requete(sql, (slug,), une=True)


def article_par_id(id_article):
    """L'article (publié ou non) dont l'id est donné, ou None."""
    return requete("SELECT * FROM articles WHERE id = ?", (id_article,), une=True)


def slug_disponible(titre):
    """Un slug pour `titre` qu'aucun article n'utilise encore."""
    base = slugifier(titre)
    candidat = base
    compteur = 2

    while requete("SELECT id FROM articles WHERE slug = ?", (candidat,), une=True) is not None:
        candidat = base + "-" + str(compteur)
        compteur = compteur + 1

    return candidat


def creer_article(titre, contenu, publie):
    """Insère un article et renvoie son id."""
    slug = slug_disponible(titre)
    date_creation = maintenant()

    if publie:
        est_publie = 1
    else:
        est_publie = 0

    sql = "INSERT INTO articles (titre, slug, contenu, publie, cree_le, modifie_le) VALUES (?, ?, ?, ?, ?, NULL)"
    curseur = executer(sql, (titre, slug, contenu, est_publie, date_creation))
    return curseur.lastrowid


def modifier_article(id_article, titre, contenu, publie):
    """Met à jour titre, contenu, publie et modifie_le."""
    date_modif = maintenant()

    if publie:
        est_publie = 1
    else:
        est_publie = 0

    sql = "UPDATE articles SET titre = ?, contenu = ?, publie = ?, modifie_le = ? WHERE id = ?"
    curseur = executer(sql, (titre, contenu, est_publie, date_modif, id_article))
    return curseur.rowcount > 0


def incrementer_vues(id_article):
    """Incrémente de 1 le compteur de vues d'un article."""
    curseur = executer("UPDATE articles SET vues = vues + 1 WHERE id = ?", (id_article,))
    return curseur.rowcount > 0


def supprimer_article(id_article):
    """Supprime l'article. Renvoie True s'il existait, False sinon."""
    curseur = executer("DELETE FROM articles WHERE id = ?", (id_article,))
    return curseur.rowcount > 0


# --------------------------------------------------------------------------
# Messages reçus par le formulaire de contact
# --------------------------------------------------------------------------
def ajouter_message(nom, email, sujet, contenu):
    """Enregistre un message ; renvoie son id."""
    date_reception = maintenant()
    sql = "INSERT INTO messages (nom, email, sujet, contenu, recu_le, lu) VALUES (?, ?, ?, ?, ?, 0)"
    curseur = executer(sql, (nom, email, sujet, contenu, date_reception))
    return curseur.lastrowid


def lister_messages():
    """Tous les messages, les non lus d'abord, puis du plus récent au plus ancien."""
    sql = "SELECT * FROM messages ORDER BY lu ASC, recu_le DESC, id DESC"
    return requete(sql)


def marquer_lu(id_message):
    """Marque le message comme lu. Renvoie True s'il existait."""
    curseur = executer("UPDATE messages SET lu = 1 WHERE id = ?", (id_message,))
    return curseur.rowcount > 0


def compter_messages_non_lus():
    """Nombre de messages dont lu vaut 0."""
    ligne = requete("SELECT COUNT(*) AS n FROM messages WHERE lu = 0", une=True)
    if ligne is None:
        return 0
    return ligne["n"]