"""Remplit la base avec le contenu du portfolio : À PERSONNALISER.

Les données ci-dessous sont celles d'une personne FICTIVE, Camille Martin.
Remplacez-les par les vôtres (votre CV, vos vrais projets), puis :

    flask --app app init-db       # recrée des tables vides
    python remplir.py             # les remplit

Ce script efface le contenu des tables avant de les remplir : vous pouvez
le relancer autant de fois que vous voulez. Il n'efface PAS le compte
administrateur.

Fichier fourni, mais c'est VOTRE contenu : modifiez-le librement.
"""
import sqlite3

from config import Config

PROFIL = {
    "nom": "Baptiste CHAUMONT",
    "titre": "Étudiante ingénieure — Génie thermique et énergie",
    "bio": "Je suis étudiant en 3e année à l'INSA Strasbourg, spécialisé en génie thermique et énergie."
           "Je recherche une alterance de trois ans à partir de septembre 2026 dans le domaine"
           "du génie climatique et énergétique.",
    "email": "baptiste.chaumont@insa-strasbourg.fr",
    "ville": "Strasbourg",
    "github": "https://github.com/exemple",
    "linkedin": None,
}

# (categorie, titre, organisation, lieu, debut, fin, description)
EXPERIENCES = [
    ("pro", "Alternant Chargé d'affaire", "Clauger",
     "Schiltigheim", "2026-09", None,
     "Gestion de projets de reffroidissement industriels, relation client/fournisseur."),
    ("pro", "Alternant techncien fluide", "Territoire Habitat",
     "Belfort", "2024-09", "2025-08", "Gestion des chaufferies, études de faisabilité pour des réhabiliations de chaufferies, suivies de consommation d'énergie."),
    ("formation", "Cycle ingénieur", "INSA Strasbourg", "Strasbourg",
     "2026-09", None, "Spécalité Génie Thermique, Enerégtique et environnement."),
    ("formation", "3e Année BUT Métiers de la Transition et de l'Efficacité Énergétiques", "IUT Nord Franche-Comté", "Belfort",
      "2025-09", "2026-06", "Spécialité Optimisation énergétique des bâtiments et des systèmes."),
    ("formation", "BTS Fluide Energie Domotique", "Lycée Louis Aragon", "Héricourt",
      "2023-09", "2025-06", "Spécialité Génie Climatique et fluidique."),
    ("formation", "Baccalauréat technologique", "Lycée Raoul Follereau", "Belfort",
     "2021-09", "2022-06", "Spécialité Energie et Environnement."),
]

# (nom, categorie, niveau de 1 à 5)
COMPETENCES = [
    ("Python", "Langages", 1), ("Autocad", "Outils", 4), ("Excel", "Outils", 4),
    ("Git", "Outils", 3), ("Perrenoud", "Outils", 5), ("BâtiAudit", "Outils", 5),
    ("Anglais", "Langues", 4), ("Allemand", "Langues", 1),
]

# (titre, slug, resume, description, technologies, lien_code, lien_demo, date)
PROJETS = [
    ("Mon portfolio", "mon-portfolio",
     "Ce site : un portfolio écrit en Python avec Flask et SQLite.",
     "Le site que vous lisez. Le serveur est écrit en Python avec Flask ; "
     "les données sont rangées dans une base SQLite.\n\n"
     "Il comporte un blog, un formulaire de contact, un espace "
     "d'administration protégé par mot de passe et une API JSON.",
     "Python, Flask, SQLite, HTML, CSS", None, None, "2026-12"),

    ("Audit énergétique résidentiel", "audit-energetique-residentiel",
     "Audit énergétique d'une copropriété de 12 logements et scénarios de rénovation.",
     "Visite sur site et analyse de l'enveloppe d'une copropriété de 12 logements "
     "(chaudières gaz, PAC air/air, chauffage électrique), suivies d'une modélisation "
     "sous BATIAudit pour déterminer l'étiquette énergétique.\n\n"
     "Élaboration de plusieurs scénarios de rénovation et estimation des économies "
     "d'énergie et financières par logement à l'aide du logiciel OREBAT.",
     "BATIAudit, OREBAT, Audit énergétique", None, None, "2025-12"),

    ("Dimensionnement d'une chaufferie et d'un réseau de radiateurs", "dimensionnement-chaufferie-radiateurs",
     "Dimensionnement complet de la chaufferie et du circuit radiateurs d'une maison de services au public.",
     "Dimensionnement et sélection des équipements de la chaufferie selon le CCTP "
     "et la réglementation (chaudière, canalisations, bouteille de découplage, vase "
     "d'expansion, circulateurs) avec schémas de principe sous AutoCAD.\n\n"
     "Calcul des déperditions par pièce, dimensionnement des radiateurs et collecteurs "
     "de zones, équilibrage du réseau et sélection de la vanne 3 voies de régulation.",
     "AutoCAD, Génie climatique, Chauffage", None, None, "2025-09"),

    ("Ventilation simple flux et production ECS d'un gymnase", "ventilation-ecs-gymnase",
     "Dimensionnement de la VMC simple flux et de la production d'eau chaude sanitaire d'un campus.",
     "Calcul des débits réglementaires, implantation des bouches d'extraction, "
     "dimensionnement des réseaux de gaines, calcul des pertes de charge et sélection "
     "du caisson de ventilation pour les sanitaires d'un gymnase.\n\n"
     "Évaluation des besoins en eau chaude sanitaire, choix du ballon avec appoint "
     "électrique, dimensionnement du réseau de distribution et du bouclage ECS "
     "sous Revit avec devis estimatif.",
     "Revit, Ventilation, ECS, Génie climatique", None, None, "2025-05"),
]

# (titre, slug, contenu, publie, cree_le)
ARTICLES = [
    ("Pourquoi un portfolio ?", "pourquoi-un-portfolio",
     "Un CV tient sur une page. Un portfolio montre ce que l'on sait faire.\n\n"
     "Dans cet article, j'explique comment j'ai conçu ce site, et pourquoi "
     "j'ai choisi d'écrire moi-même le serveur plutôt que d'utiliser un "
     "générateur de site tout prêt.", 1, "2026-10-20 18:30"),
    ("Ce que j'ai appris sur SQL", "appris-sur-sql",
     "SELECT, INSERT, UPDATE, DELETE : quatre mots suffisent pour commencer.\n\n"
     "Le plus important : ne jamais coller une valeur dans une requête, "
     "toujours utiliser des paramètres.", 1, "2026-10-27 09:15"),
    ("Brouillon : mon stage", "brouillon-stage",
     "Article pas encore terminé.", 0, "2026-11-02 10:00"),
]


def remplir(chemin_bdd):
    bdd = sqlite3.connect(chemin_bdd)
    for table in ("profil", "experiences", "competences", "projets"):
        bdd.execute(f"DELETE FROM {table}")
    bdd.execute(
        "INSERT INTO profil (id, nom, titre, bio, email, ville, github, linkedin) "
        "VALUES (1, :nom, :titre, :bio, :email, :ville, :github, :linkedin)", PROFIL)
    bdd.executemany(
        "INSERT INTO experiences (categorie, titre, organisation, lieu, debut, fin, description) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)", EXPERIENCES)
    bdd.executemany("INSERT INTO competences (nom, categorie, niveau) VALUES (?, ?, ?)",
                    COMPETENCES)
    bdd.executemany(
        "INSERT INTO projets (titre, slug, resume, description, technologies, lien_code, "
        "lien_demo, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", PROJETS)
    try:
        bdd.execute("DELETE FROM articles")
        bdd.executemany(
            "INSERT INTO articles (titre, slug, contenu, publie, cree_le) VALUES (?, ?, ?, ?, ?)",
            ARTICLES)
    except sqlite3.OperationalError:
        print("Table articles absente (étape 2, schema.sql) : articles non insérés.")
    bdd.commit()
    bdd.close()


if __name__ == "__main__":
    remplir(Config.BASE_DE_DONNEES)
    print(f"Base remplie : {Config.BASE_DE_DONNEES}")
