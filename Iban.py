"""Remplit la base avec le contenu du portfolio : À PERSONNALISER.

Une fois les champs "À REMPLIR" complétés, lance dans le terminal :

    flask --app app init-db       # recrée des tables vides
    python remplir.py             # les remplit

Ce script efface le contenu des tables avant de les remplir : tu peux
le relancer autant de fois que tu veux. Il n'efface PAS le compte
administrateur.
"""
import sqlite3

from config import Config

PROFIL = {
    "nom": "Iban ARREGUI",
    "titre": "Étudiant ingénieur en génie thermique, énergétique et environnement",
    "bio": (
        "Passionné et concerné par les enjeux énergétiques et environnementaux, "
        "j'ai dédié mes études à ce domaine. Mon objectif est "
        "de de participer à la transition énergétique, à travers la rénovation énergétique des bâtiments.\n\n"
        "je suis quelq'un d'autonome et proactif, j'aime travailler en équipe et partager mes connaissances.\n\n "
        "En dehors des études, je pratique le VTT, je m'intéresse "
        "aux sujets liés à l'écologie (livres, documentaires) et j'aime "
        "le cinéma de science-fiction."
    ),
    "email": "iban.arregui@insa-strasbourg.fr",
    "ville": "STRASBOURG",
    "github": "https://github.com/ibana-64/Projet-portfolio",
    "linkedin": None,
}

# (categorie, titre, organisation, lieu, debut, fin, description)
# Format des dates attendu : "AAAA-MM" (ex: "2024-09"), ou None si toujours en cours
EXPERIENCES = [
    (
        "pro",
        "Thermicien apprenti",
        "INGEDAIR",
        "Entzheim (67)",
        "2024-09",
        None,  # Remplace par None si l'apprentissage est toujours en cours
        "Réalisation d'études thermiques réglementaires pour des bâtiments résidentiels "
        "(copropriétés de 6 à 80 lots) : DPE, Audit énergétique, PPT, DTG.\n"
        "- Diagnostic technique : relevés sur site en autonomie et analyse des faiblesses "
        "thermiques.\n"
        "- Ingénierie de rénovation : modélisation thermique, pré-dimensionnement, "
        "élaboration de solutions techniques et chiffrage.\n"
        "- Relation client : rédaction des rapports techniques et présentation orale "
        "des scénarios auprès des syndics et copropriétaires.",
    ),
    (
        "pro",
        "Assistant technicien photovoltaïque (stage)",
        "Action 2E",
        "Argelès-sur-Mer (66)",
        "2024-02",
        "2024-03",
        "Stage de 1re année de BUT (15 jours) : pose, entretien et dépannage "
        "d'installations photovoltaïques.",
    ),
    (
        "pro",
        "Animateur BAFA",
        "COMMUNAUTÉ DES COMMUNES DES ALBÈRES",
        "Argelès-sur-Mer (66)",
        "2022-08",
        "2023-09",
        "Organisation d'activités dans un centre de loisirs pour des enfants de 3 à 5 ans.",
    ),
    (
        "pro",
        "Animateur VTT",
        "Cycloclub VILLELONGUAIS",
        "Villelongue-dels-Monts (66)",
        "2022-09",
        "2023-06",
        "Encadrement de pratiquants VTT.",
    ),
    (
        "formation",
        "Cycle ingénieur — Génie thermique, énergétique et environnement",
        "INSA",
        "Strasbourg (67)",
        "2024-09",
        None,  # None = en cours (mets "AAAA-MM" si terminé)
        "Spécialité Génie Thermique, Énergétique et Environnement.",
    ),
    (
        "formation",
        "BUT Métiers de la Transition et de l'Efficacité Énergétiques (MT2E)",
        "IUT de Haute-Alsace",
        "Colmar (68)",
        "2023-09",
        "2026-06",
        "Major de promotion sur 5 semestres (félicitations sur les deux premières années).",
    ),
    (
        "formation",
        "Baccalauréat STI2D — option Énergie et Environnement",
        "Lycée PICASSO",
        "Perpignan (66)",
        "2020-09",
        "2023-06",
        "Obtenu avec mention très bien.",
    ),
]

# (nom, categorie, niveau de 1 à 5)
COMPETENCES = [
    ("AutoCAD (Certification TOSA Expert)", "Logiciels", 4),
    ("Logiciels Perrenoud (études thermiques)", "Logiciels", 4),
    ("Ventilation, chauffage, ECS, climatisation", "Technique", 3),
    ("Réglementation thermique du bâti existant", "Technique", 5),
    ("Conception bâtiment passif (Formation Propassive CEPH)", "Technique", 2),
    ("Anglais — Bilingue (TOEIC C1, 8 ans en Nouvelle-Zélande)", "Langues", 5),
    ("Français — Langue maternelle", "Langues", 5),
    
]

# (titre, slug, resume, description, technologies, lien_code, lien_demo, date)
# Le "slug" sert à l'URL : uniquement minuscules, chiffres et tirets (sans accents ni espaces)
PROJETS = [
    (
        "Mon portfolio",
        "mon-portfolio",
        "Ce site : un portfolio écrit en Python avec Flask et SQLite.",
        "Le site que vous consultez actuellement. Le serveur est écrit en Python "
        "avec Flask et les données sont stockées dans une base SQLite.\n\n"
        "Il regroupe mon parcours en génie thermique et énergétique, mes compétences, "
        "mes projets, un blog et un formulaire de contact.",
        "Programmation",
        None,
        None,
        "2026-12",
    ),
    (
        "Audit énergétique d'une copropriété",
        "audit-energetique-copropriete",
        "Diagnostic complet, modélisation thermique et scénarios de rénovation pour une copropriété.",
        "Contexte : Copropriété DREISTEIN à Strasbourg construite en 1972, "
        "composée de 105 lots.\n\n"
        "Travail réalisé :\n"
        "- Relevés sur site en autonomie (enveloppe, menuiseries, chauffage, ventilation, ECS).\n"
        "- Modélisation thermique réglementaire et identification des principales déperditions.\n"
        "- Élaboration de plusieurs scénarios de travaux chiffrés (isolation extérieure, remplacement "
        "de la chaudière fioul, ventilation mécanique) permettant un gain énergétique estimé à À REMPLIR 57%.\n"
        "- Rédaction du rapport et présentation des résultats au syndic et aux copropriétaires.",
        "BatiAudit, Réglementation thermique",
        None,
        None,
        "2026-06",  # Format "AAAA-MM"
    ),
    (
        "Projet académique : conception d'un bâtiment performant RE2020",
        "conception-batiment-performant",
        "Étude thermique et dimensionnement des systèmes CVC sur un projet d'école.",
        "Contexte : projet réalisé dans le cadre de ma formation en BUT MT2E.\n\n"
        "Objectifs et livrables :\n"
        "- Conception de l'enveloppe thermique et traitement des ponts thermiques.\n"
        "- Pré-dimensionnement des équipements de chauffage, ventilation et ECS.\n"
        "- Plans techniques et synthèse des performances atteintes : À REMPLIR.",
        "Pléaiades, AutoCAD, Réglementation thermique",
        None,
        None,
        "2025-11",  # Format "AAAA-MM"
    ),
]

# (titre, slug, contenu, publie, cree_le)
# publie : 1 = visible sur le site, 0 = brouillon caché
ARTICLES = [
  (
        "Rénovation énergétique en copropriété : accompagnement et présentation de l'étude thermique",
        "renovation-energetique-copropriete",
        "Avant d'intégré un bureau d'étude thermqiue, je croyais que l'essentiel "
        "du métier se faisait devant un logiciel de modélisation. Lorsque j'ai commencer mon alternance, "
        "j'ai réalisé rapidement que le calcul n'est "
        "qu'une moitié du travail.\n\n"
        "En copropriété, la réussite d'une étude dépend surtout de "
        "l'adéquation entre le diagnostic technique, l'usage réel du bâti et la "
        "capacité des copropriétaires à voter les travaux.\n\n"
        "Sur le terrain, l'échange avec les occupants et le conseil syndical est "
        "indispensable pour caler l'étude : relevé des pathologies (humidité, "
        "courants d'air, inconfort)",
        2,
        "2026-12-18 17:30",
    ),
    (
"Retour sur ma formation Propassive CEPH",
        "retour-formation-propassive-ceph",
        "J'ai suivi la formation Propassive CEPH (Concepteur Européen Bâtiment "
        "Passif) afin de maîtriser la méthodologie Passivhaus et le logiciel de "
        "dimensionnement PHPP.\n\n"
        "Cet outil repose sur un bilan énergétique statique permettant de piloter "
        "la conception dès l'esquisse autour des quatre piliers du passif :\n"
        "- Enveloppe \n"
        "- Étanchéité à l'air \n"
        "- Apports solaires et masques\n"
        "- Ventilation double flux\n\n"
        "L'objectif : garantir un besoin de chauffage ≤ 15 kWh/(m²·an). Une approche rigoureuse, innovatif et chiffrée, "
        "exploitable dans la construction neuve et en rénovation "
        "énergétique.",
        0,
        "2025-12-11 09:00",
    ),
]


def remplir(chemin_bdd):
    bdd = sqlite3.connect(chemin_bdd)
    for table in ("profil", "experiences", "competences", "projets"):
        bdd.execute(f"DELETE FROM {table}")
    bdd.execute(
        "INSERT INTO profil (id, nom, titre, bio, email, ville, github, linkedin) "
        "VALUES (1, :nom, :titre, :bio, :email, :ville, :github, :linkedin)",
        PROFIL,
    )
    bdd.executemany(
        "INSERT INTO experiences (categorie, titre, organisation, lieu, debut, fin, description) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        EXPERIENCES,
    )
    bdd.executemany(
        "INSERT INTO competences (nom, categorie, niveau) VALUES (?, ?, ?)",
        COMPETENCES,
    )
    bdd.executemany(
        "INSERT INTO projets (titre, slug, resume, description, technologies, lien_code, "
        "lien_demo, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        PROJETS,
    )
    try:
        bdd.execute("DELETE FROM articles")
        bdd.executemany(
            "INSERT INTO articles (titre, slug, contenu, publie, cree_le) VALUES (?, ?, ?, ?, ?)",
            ARTICLES,
        )
    except sqlite3.OperationalError:
        print("Table articles absente (étape 2, schema.sql) : articles non insérés.")
    bdd.commit()
    bdd.close()


if __name__ == "__main__":
    remplir(Config.BASE_DE_DONNEES)
    print(f"Base remplie : {Config.BASE_DE_DONNEES}")