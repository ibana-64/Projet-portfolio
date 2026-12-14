"""Étape 10 — Tests des extensions (recherche, compteur de vues, gestion des projets)."""
import db


# --------------------------------------------------------------------------
# Extension 1 : Recherche d'articles sur le blog (/blog?q=...)
# --------------------------------------------------------------------------
def test_recherche_blog(client):
    # Recherche d'un article précis
    reponse = client.get("/blog?q=Article 2")
    assert reponse.status_code == 200
    html = reponse.get_data(as_text=True)
    assert "Article 2" in html
    assert "Article 1" not in html

    # Recherche qui ne donne aucun résultat
    reponse_vide = client.get("/blog?q=motintrouvablexyz")
    assert reponse_vide.status_code == 200
    html_vide = reponse_vide.get_data(as_text=True)
    assert "Aucun article trouvé" in html_vide


# --------------------------------------------------------------------------
# Extension 2 : Compteur de vues par article
# --------------------------------------------------------------------------
def test_compteur_vues(client, client_admin):
    article = db.article_par_slug("article-2")
    assert article["vues"] == 0

    # On consulte l'article deux fois
    client.get("/blog/article-2")
    client.get("/blog/article-2")

    article_apres = db.article_par_slug("article-2")
    assert article_apres["vues"] == 2

    # Vérifie que le compteur s'affiche dans l'administration
    html_admin = client_admin.get("/admin/articles").get_data(as_text=True)
    assert "<td>2</td>" in html_admin


# --------------------------------------------------------------------------
# Extension 3 : Gestion des projets dans l'administration
# --------------------------------------------------------------------------
def test_admin_projets_protege(client):
    reponse = client.get("/admin/projets")
    assert reponse.status_code == 302
    assert "/admin/connexion" in reponse.headers["Location"]


def test_nouveau_projet(client_admin):
    assert client_admin.get("/admin/projets").status_code == 200
    assert client_admin.get("/admin/projets/nouveau").status_code == 200

    # Envoi avec titre vide -> erreur 400
    reponse_erreur = client_admin.post("/admin/projets/nouveau", data={
        "titre": "",
        "resume": "Un résumé",
        "description": "Une description",
        "technologies": "Python, Flask",
        "date": "2026-12",
    })
    assert reponse_erreur.status_code == 400
    assert "Le titre est obligatoire." in reponse_erreur.get_data(as_text=True)

    # Envoi valide -> création et redirection
    reponse_ok = client_admin.post("/admin/projets/nouveau", data={
        "titre": "Robot autonome",
        "resume": "Un robot programmé en Python.",
        "description": "Description détaillée du robot.",
        "technologies": "Python, Raspberry Pi",
        "lien_code": "https://github.com/exemple/robot",
        "lien_demo": "",
        "date": "2026-12",
    })
    assert reponse_ok.status_code == 302
    assert reponse_ok.headers["Location"].endswith("/admin/projets")

    projet = db.projet_par_slug("robot-autonome")
    assert projet is not None
    assert projet["technologies"] == ["Python", "Raspberry Pi"]


def test_modifier_et_supprimer_projet(client_admin):
    id_projet = db.creer_projet(
        "Projet test",
        "Résumé initial",
        "Description initiale",
        "Python",
        None,
        None,
        "2026-10",
    )

    # Modification
    url_modif = f"/admin/projets/{id_projet}/modifier"
    assert client_admin.get(url_modif).status_code == 200
    reponse_modif = client_admin.post(url_modif, data={
        "titre": "Projet modifié",
        "resume": "Nouveau résumé",
        "description": "Nouvelle description",
        "technologies": "Python, SQLite",
        "lien_code": "",
        "lien_demo": "",
        "date": "2026-11",
    })
    assert reponse_modif.status_code == 302

    projet_modifie = db.projet_par_id(id_projet)
    assert projet_modifie["titre"] == "Projet modifié"
    assert projet_modifie["technologies"] == ["Python", "SQLite"]
    assert client_admin.get("/admin/projets/9999/modifier").status_code == 404

    # Suppression (POST uniquement)
    url_suppr = f"/admin/projets/{id_projet}/supprimer"
    assert client_admin.get(url_suppr).status_code == 405
    assert client_admin.post(url_suppr).status_code == 302
    assert db.projet_par_id(id_projet) is None
    assert client_admin.post(url_suppr).status_code == 404