from fastapi import FastAPI, HTTPException, Query
from rdflib import Graph
import owlrl

app = FastAPI(
    title="API Web Sémantique - Gestion d'Assurance",
    description="Web Service REST interrogeant un graphe RDFS inféré via SPARQL.",
    version="1.0.0"
)

graphe = Graph()
graphe.parse("assurance.ttl", format="turtle")
owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(graphe)

PREFIXES = """
PREFIX assur: <urn:polytech:assurance:>
PREFIX dc: <urn:vocab:dc:>
PREFIX foaf: <urn:vocab:foaf:>
"""

@app.get("/", tags=["Accueil"])
def accueil():
    return {
        "message": "Bienvenue sur l'API Web Sémantique Assurance",
        "total_triplets_inferes": len(graphe),
        "documentation_interactive": "/docs"
    }

@app.get("/contrats", tags=["Contrats"])
def get_all_contrats(type_contrat: str = Query(None, description="Filtrer par 'ContratAuto' ou 'ContratHabitation'")):
    if type_contrat and type_contrat not in ["ContratAuto", "ContratHabitation"]:
        raise HTTPException(
            status_code=400,
            detail="Type invalide. Valeurs acceptées : 'ContratAuto' ou 'ContratHabitation'."
        )
    
    filtre_type = f"FILTER(?type = assur:{type_contrat})" if type_contrat else "FILTER(?type IN (assur:ContratAuto, assur:ContratHabitation))"
    
    query = PREFIXES + f"""
    SELECT DISTINCT ?num ?titre ?prime ?nomClient
    WHERE {{
        ?c a ?type ;
           assur:numeroContrat ?num ;
           dc:title ?titre ;
           assur:primeAnnuelle ?prime .
        ?client assur:souscritContrat ?c ;
                foaf:name ?nomClient .
    }}
    ORDER BY ?num
    """
    resultats = []
    for row in graphe.query(query):
        resultats.append({
            "numero_contrat": str(row.num),
            "titre": str(row.titre),
            "prime_annuelle_dt": float(row.prime),
            "client": str(row.nomClient)
        })
    return {"count": len(resultats), "contrats": resultats}

@app.get("/clients/{nom_client}/contrats", tags=["Clients"])
def get_contrats_by_client(nom_client: str):
    query = PREFIXES + f"""
    SELECT ?num ?titre ?prime
    WHERE {{
        ?client a assur:Client ;
                foaf:name ?nom ;
                assur:souscritContrat ?c .
        ?c assur:numeroContrat ?num ;
           dc:title ?titre ;
           assur:primeAnnuelle ?prime .
        FILTER(CONTAINS(LCASE(?nom), LCASE("{nom_client}")))
    }}
    """
    resultats = [
        {
            "numero_contrat": str(r.num),
            "titre": str(r.titre),
            "prime_annuelle_dt": float(r.prime)
        }
        for r in graphe.query(query)
    ]
    if not resultats:
        raise HTTPException(status_code=404, detail=f"Aucun client trouvé pour '{nom_client}'.")
    return {"recherche": nom_client, "contrats": resultats}

@app.get("/sinistres", tags=["Sinistres"])
def get_sinistres(montant_min: float = Query(0.0, ge=0, description="Montant minimum estimé en DT")):
    query = PREFIXES + f"""
    SELECT ?titre ?montant ?date ?statut ?nomExpert
    WHERE {{
        ?s a assur:Sinistre ;
           dc:title ?titre ;
           assur:montantEstime ?montant ;
           assur:dateSinistre ?date ;
           assur:statutSinistre ?statut ;
           assur:estEvaluePar ?expert .
        ?expert foaf:name ?nomExpert .
        FILTER(?montant >= {montant_min})
    }}
    ORDER BY DESC(?montant)
    """
    resultats = [
        {
            "titre": str(r.titre),
            "montant_estime_dt": float(r.montant),
            "date": str(r.date),
            "statut": str(r.statut),
            "expert_assigne": str(r.nomExpert)
        }
        for r in graphe.query(query)
    ]
    return {"montant_min_filtre": montant_min, "sinistres": resultats}

@app.get("/sinistres/urgents", tags=["Sinistres"])
def get_sinistres_urgents():
    query = PREFIXES + """
    SELECT ?titre ?montant ?nomExpert ?numContrat
    WHERE {
        ?s a assur:Sinistre ;
           dc:title ?titre ;
           assur:montantEstime ?montant ;
           assur:estEvalueEnUrgencePar ?expert ;
           assur:concerneContrat ?c .
        ?expert foaf:name ?nomExpert .
        ?c assur:numeroContrat ?numContrat .
    }
    """
    resultats = [
        {
            "titre": str(r.titre),
            "montant_estime_dt": float(r.montant),
            "expert_urgence": str(r.nomExpert),
            "numero_contrat": str(r.numContrat)
        }
        for r in graphe.query(query)
    ]
    return {"sinistres_urgents": resultats}

@app.get("/statistiques", tags=["Statistiques"])
def get_statistiques():
    query = PREFIXES + """
    SELECT ?typeContrat (COUNT(?c) AS ?nombre) (SUM(?prime) AS ?totalPrimes)
    WHERE {
        ?c a ?typeContrat ;
           assur:primeAnnuelle ?prime .
        FILTER(?typeContrat IN (assur:ContratAuto, assur:ContratHabitation))
    }
    GROUP BY ?typeContrat
    """
    stats = [
        {
            "type_contrat": str(r.typeContrat).split(":")[-1],
            "nombre_contrats": int(r.nombre),
            "chiffre_affaires_dt": float(r.totalPrimes)
        }
        for r in graphe.query(query)
    ]
    return {"statistiques_par_type": stats}
