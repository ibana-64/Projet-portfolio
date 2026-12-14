"""Étape 1 — Fonctions utilitaires « pures ».

Aucune de ces fonctions ne touche au web ni à la base de données : elles
reçoivent des valeurs et RENVOIENT un résultat (elles n'affichent rien).
On les teste donc sans lancer le site :

    python -m pytest tests/test_etape1_outils.py

Les deux premières fonctions sont écrites : elles servent de modèle.
"""
import math
import unicodedata

from a_faire import AFaire

MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
        "juil.", "août", "sept.", "oct.", "nov.", "déc."]


# --------------------------------------------------------------------------
# Écrites pour vous (modèles)
# --------------------------------------------------------------------------
def temps_de_lecture(texte, mots_par_minute=200):
    """Nombre de minutes pour lire `texte`, arrondi au-dessus, au moins 1.

    >>> temps_de_lecture("un deux trois")
    1
    >>> temps_de_lecture("mot " * 401)
    3
    """
    nb_mots = len(texte.split())
    return max(1, math.ceil(nb_mots / mots_par_minute))


def liste_technologies(chaine):
    """Découpe « Python, Flask ,  SQLite, » en ["Python", "Flask", "SQLite"].

    Les espaces autour des noms et les morceaux vides sont retirés.
    """
    return [morceau.strip() for morceau in chaine.split(",") if morceau.strip()]


# --------------------------------------------------------------------------
# À écrire
# --------------------------------------------------------------------------
def slugifier(titre):
    """Transforme un titre en « slug », le morceau d'URL qui l'identifie."""
    sans_accents = unicodedata.normalize("NFKD", titre).encode("ascii", "ignore").decode()
    texte_min = sans_accents.lower()

    resultat = ""
    for c in texte_min:
        if c.isalnum():
            resultat = resultat + c
        else:
            if len(resultat) > 0 and resultat[-1] != "-":
                resultat = resultat + "-"

    resultat = resultat.strip("-")

    if resultat == "":
        return "sans-titre"
    return resultat


def email_valide(email):
    """Vérification SIMPLE d'une adresse électronique."""
    if " " in email:
        return False

    if email.count("@") != 1:
        return False

    parties = email.split("@")
    avant = parties[0]
    apres = parties[1]

    if len(avant) == 0:
        return False

    if "." not in apres:
        return False

    if apres.startswith(".") or apres.endswith("."):
        return False

    return True


def valider_contact(formulaire):
    """Vérifie le formulaire de contact ; renvoie un dict {champ: message}."""
    erreurs = {}

    nom = formulaire.get("nom", "").strip()
    email = formulaire.get("email", "").strip()
    sujet = formulaire.get("sujet", "").strip()
    message = formulaire.get("message", "").strip()

    if len(nom) < 2 or len(nom) > 100:
        erreurs["nom"] = "Indiquez votre nom (2 à 100 caractères)."

    if not email_valide(email):
        erreurs["email"] = "Adresse électronique invalide."

    if len(sujet) > 150:
        erreurs["sujet"] = "Le sujet ne doit pas dépasser 150 caractères."

    if len(message) < 10 or len(message) > 2000:
        erreurs["message"] = "Le message doit faire entre 10 et 2000 caractères."

    return erreurs


def formater_periode(debut, fin):
    """Met en forme une période « AAAA-MM » → texte lisible."""
    def formater_une_date(date_str):
        morceaux = date_str.split("-")
        annee = morceaux[0]
        numero_mois = int(morceaux[1])
        nom_mois = MOIS[numero_mois - 1]
        return nom_mois + " " + annee

    texte_debut = formater_une_date(debut)

    if fin is None:
        texte_fin = "aujourd'hui"
    else:
        texte_fin = formater_une_date(fin)

    return texte_debut + " – " + texte_fin


def duree(debut, fin, aujourdhui):
    """Durée d'une période, en texte : "8 mois", "1 an", "2 ans 3 mois"."""
    d_parts = debut.split("-")
    annee_debut = int(d_parts[0])
    mois_debut = int(d_parts[1])

    if fin is None:
        f_parts = aujourdhui.split("-")
    else:
        f_parts = fin.split("-")

    annee_fin = int(f_parts[0])
    mois_fin = int(f_parts[1])

    total_mois = (annee_fin - annee_debut) * 12 + (mois_fin - mois_debut) + 1
    ans = total_mois // 12
    mois = total_mois % 12

    morceaux = []
    if ans == 1:
        morceaux.append("1 an")
    elif ans > 1:
        morceaux.append(str(ans) + " ans")

    if mois > 0:
        morceaux.append(str(mois) + " mois")

    return " ".join(morceaux)


def decouper_paragraphes(texte):
    """Découpe un texte en paragraphes (séparés par au moins une ligne vide)."""
    paragraphes = []
    paragraphe_courant = []

    for ligne in texte.splitlines():
        if ligne.strip() == "":
            if len(paragraphe_courant) > 0:
                paragraphes.append(" ".join(paragraphe_courant))
                paragraphe_courant = []
        else:
            paragraphe_courant.append(ligne.strip())

    if len(paragraphe_courant) > 0:
        paragraphes.append(" ".join(paragraphe_courant))

    return paragraphes


def extraire_resume(texte, longueur=160):
    """Début du texte, pour les listes d'articles."""
    texte_propre = " ".join(texte.split())

    if len(texte_propre) <= longueur:
        return texte_propre

    mots = texte_propre.split(" ")
    resume = ""

    for mot in mots:
        if resume == "":
            candidat = mot
        else:
            candidat = resume + " " + mot

        if len(candidat) <= longueur:
            resume = candidat
        else:
            break

    return resume + "…"


def paginer(nb_elements, page, par_page):
    """Calcule la pagination d'une liste de `nb_elements` éléments."""
    nb_pages = max(1, math.ceil(nb_elements / par_page))

    page_affichee = max(1, min(page, nb_pages))
    decalage = (page_affichee - 1) * par_page

    if page_affichee > 1:
        precedente = page_affichee - 1
    else:
        precedente = None

    if page_affichee < nb_pages:
        suivante = page_affichee + 1
    else:
        suivante = None

    return {
        "page": page_affichee,
        "nb_pages": nb_pages,
        "decalage": decalage,
        "precedente": precedente,
        "suivante": suivante,
    }