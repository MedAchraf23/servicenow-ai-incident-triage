# Assistant IA de tri d'incidents pour ServiceNow

POC qui ajoute un assistant IA a ServiceNow. A chaque nouvel incident, une IA
lit la demande, propose une categorie, une priorite, l'equipe adaptee et une
solution, puis ecrit cette proposition dans l'incident pour que le support la
valide.

## Objectif

Aider les equipes support a trier et resoudre les incidents plus vite, sans
remplacer l'humain. L'IA propose, l'humain decide.

## Fonctionnement

1. Un utilisateur cree un incident dans ServiceNow.
2. Une Business Rule se declenche automatiquement a la creation.
3. Elle envoie le titre de l'incident a un modele d'IA via une requete REST.
4. L'IA renvoie une analyse : categorie, priorite, equipe, solution.
5. L'analyse est ecrite dans les Work notes de l'incident, avec la mention
   "a valider par un humain".

## Stack technique

* ServiceNow (Personal Developer Instance)
* JavaScript cote serveur (GlideRecord, Business Rule)
* RESTMessageV2 pour l'appel sortant vers l'IA
* Modele de langage (LLM) via l'API Groq

## Securite et gouvernance

* L'IA ne modifie jamais l'incident toute seule. Elle ecrit une suggestion
  a valider par un humain (human in the loop).
* La suggestion est ecrite en Work note, interne au support, jamais en
  commentaire visible par le demandeur.
* La cle d'API n'est pas ecrite dans le code. Elle est stockee dans une
  System Property (`groq.api.key`).
* La gestion d'erreur garantit que l'incident n'est jamais bloque, meme si
  l'IA est indisponible : une note claire est ecrite dans tous les cas.
* Piste d'amelioration : utiliser le Credential store de ServiceNow pour un
  secret de production.

## Installation (pour reproduire)

1. Creer une instance developpeur gratuite ServiceNow (PDI).
2. Creer une System Property `groq.api.key` (type string) avec une cle Groq.
3. Creer une Business Rule sur la table Incident :
   * When : after, Insert
   * Advanced : coller le script `business-rule-ia-suggestion.js`
4. Creer un incident de test et verifier la suggestion dans les Work notes.

## Limites et suites possibles

* Rendre l'appel asynchrone pour ne pas ralentir la creation d'incident.
* Ecrire la suggestion dans des champs structures (categorie, priorite) en
  plus de la note.
* Extension innovation prevue : une version multi agents avec CrewAI (un agent
  classeur, un agent resolveur, un agent gardien securite).
* Comparer avec Now Assist, la solution IA native de ServiceNow.

## Auteur

Mohamed Achraf Hafdi
