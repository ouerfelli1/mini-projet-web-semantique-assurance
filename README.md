# Mini-Projet Web Sémantique : Gestion d'Assurance et de Sinistres

Projet réalisé dans le cadre du module **Web Sémantique** (POLYTECH INTL).
L'objectif est de modéliser une base de connaissances en **RDFS**, d'appliquer un raisonneur d'**inférence logique**, d'interroger le graphe avec **SPARQL** et d'exposer les résultats en **JSON** via une **API REST**.

## Contenu du dépôt
* `assurance.ttl` : Ontologie RDFS (6 classes, 9 propriétés, hiérarchies `subClassOf` et `subPropertyOf`, réutilisation des vocabulaires `FOAF` et `Dublin Core`) et jeu de données.
* `test_sparql_inference.py` : Script Python démontrant l'inférence RDFS (`owlrl`) avec comparaison Avant/Après et exécution des 5 requêtes SPARQL.
* `main.py` : Web Service REST développé avec **FastAPI** exposant 5 endpoints paramétrés avec gestion des erreurs HTTP (`400`, `404`).
* `requirements.txt` : Dépendances Python du projet (`rdflib`, `owlrl`, `fastapi`, `uvicorn`).
* `schema_rdfs.png` : Représentation graphique du modèle RDFS.

## Installation et exécution

1. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```

2. Lancer le test d'inférence RDFS et des 5 requêtes SPARQL :
   ```bash
   python test_sparql_inference.py
   ```

3. Démarrer le serveur Web Service REST :
   ```bash
   uvicorn main:app --reload
   ```
   Documentation interactive Swagger UI : `http://localhost:8000/docs`
