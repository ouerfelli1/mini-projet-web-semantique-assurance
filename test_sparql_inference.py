from rdflib import Graph
import owlrl

g_brut = Graph()
g_brut.parse("assurance.ttl", format="turtle")

print(f"Nombre de triplets AVANT inférence : {len(g_brut)}")

PREFIXES = """
PREFIX assur: <urn:polytech:assurance:>
PREFIX dc: <urn:vocab:dc:>
PREFIX foaf: <urn:vocab:foaf:>
"""


requete_test_inference = PREFIXES + """
SELECT ?titreSinistre ?nomExpert ?titreContrat
WHERE {
    ?sinistre a assur:Sinistre ;
              dc:title ?titreSinistre ;
              assur:estEvaluePar ?expert ;
              assur:concerneContrat ?contrat .
    ?expert foaf:name ?nomExpert .
    ?contrat a assur:Contrat ;
             dc:title ?titreContrat .
}
"""

print("\n--- RÉSULTAT REQUÊTE TEST SANS INFÉRENCE ---")
res_avant = list(g_brut.query(requete_test_inference))
print(f"Nombre de résultats trouvés : {len(res_avant)}")

g_infere = Graph()
for triplet in g_brut:
    g_infere.add(triplet)

owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(g_infere)

print(f"\nNombre de triplets APRÈS inférence RDFS : {len(g_infere)}")

triplets_deduits = set(g_infere) - set(g_brut)
print(f"Nombre de nouveaux triplets générés : {len(triplets_deduits)}")
print("Exemples de triplets inférés (subClassOf et subPropertyOf) :")
for s, p, o in sorted(triplets_deduits):
    if "urn:polytech:assurance:" in str(s):
        print(f"  -> {str(s).split(':')[-1]} | {str(p).split('#')[-1]} | {str(o).split(':')[-1]}")

print("\n--- RÉSULTAT REQUÊTE TEST AVEC INFÉRENCE ---")
res_apres = list(g_infere.query(requete_test_inference))
print(f"Nombre de résultats trouvés : {len(res_apres)}")
for row in res_apres:
    print(f"  Sinistre: {row.titreSinistre} | Expert: {row.nomExpert} | Contrat: {row.titreContrat}")

print("\n==================== 5 REQUÊTES SPARQL ====================")

q1 = PREFIXES + """
SELECT ?nomClient (COUNT(?contrat) AS ?nbContrats)
WHERE {
    ?client a assur:Client ;
            foaf:name ?nomClient ;
            assur:souscritContrat ?contrat .
}
GROUP BY ?nomClient
ORDER BY DESC(?nbContrats)
"""
print("\n[Requête 1] Nombre de contrats par client :")
for r in g_infere.query(q1):
    print(f"  - {r.nomClient} : {r.nbContrats} contrat(s)")

q2 = PREFIXES + """
SELECT ?titre ?montant ?statut
WHERE {
    ?s a assur:Sinistre ;
       dc:title ?titre ;
       assur:montantEstime ?montant ;
       assur:statutSinistre ?statut .
    FILTER(?montant > 1000)
}
ORDER BY DESC(?montant)
"""
print("\n[Requête 2] Sinistres > 1000 DT :")
for r in g_infere.query(q2):
    print(f"  - {r.titre} : {r.montant} DT ({r.statut})")

q3 = PREFIXES + """
SELECT ?num ?titreContrat ?titreSinistre
WHERE {
    ?c a assur:Contrat ;
       assur:numeroContrat ?num ;
       dc:title ?titreContrat .
    OPTIONAL {
        ?s assur:concerneContrat ?c ;
           dc:title ?titreSinistre .
    }
}
"""
print("\n[Requête 3] Contrats avec sinistres optionnels :")
for r in g_infere.query(q3):
    sinistre = r.titreSinistre if r.titreSinistre else "Aucun sinistre"
    print(f"  - {r.num} ({r.titreContrat}) -> {sinistre}")

q4 = PREFIXES + """
SELECT ?typeContrat (SUM(?prime) AS ?totalPrimes)
WHERE {
    ?c a ?typeContrat ;
       assur:primeAnnuelle ?prime .
    FILTER(?typeContrat IN (assur:ContratAuto, assur:ContratHabitation))
}
GROUP BY ?typeContrat
"""
print("\n[Requête 4] Chiffre d'affaires par type de contrat :")
for r in g_infere.query(q4):
    print(f"  - {str(r.typeContrat).split(':')[-1]} : {r.totalPrimes} DT")

q5 = PREFIXES + """
ASK {
    ?s a assur:Sinistre ;
       assur:statutSinistre "En cours" .
}
"""
res_ask = g_infere.query(q5).askAnswer
print(f"\n[Requête 5 - ASK] Existe-t-il un sinistre 'En cours' ? -> {res_ask}")
