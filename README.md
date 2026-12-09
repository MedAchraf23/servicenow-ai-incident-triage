# Assistant IA de tri d'incidents pour ServiceNow

**Démo vidéo :** https://www.loom.com/share/d37a8154ddae4480a0ef652e7d1c28a4

POC qui ajoute un assistant IA à ServiceNow. À chaque nouvel incident, une IA lit la demande, propose une catégorie, une priorité, l'équipe adaptée et une solution, puis écrit cette proposition dans l'incident pour que le support la valide.

## Objectif

Aider les équipes support à trier et résoudre les incidents plus vite, sans remplacer l'humain. L'IA propose, l'humain décide.

## Fonctionnement

1. Un utilisateur crée un incident dans ServiceNow.
2. Une Business Rule se déclenche automatiquement à la création.
3. Elle envoie le titre de l'incident à un modèle d'IA via une requête REST.
4. L'IA renvoie une analyse : catégorie, priorité, équipe, solution.
5. L'analyse est écrite dans les Work notes de l'incident, avec la mention "à valider par un humain".

## Stack technique

* ServiceNow (Personal Developer Instance)
* JavaScript côté serveur (GlideRecord, Business Rule)
* RESTMessageV2 pour l'appel sortant vers l'IA
* Modèle de langage (LLM) via l'API Groq

## Sécurité et gouvernance

* L'IA ne modifie jamais l'incident toute seule. Elle écrit une suggestion à valider par un humain (human in the loop).
* La suggestion est écrite en Work note, interne au support, jamais en commentaire visible par le demandeur.
* La clé d'API n'est pas écrite dans le code. Elle est stockée dans une System Property (`groq.api.key`).
* La gestion d'erreur garantit que l'incident n'est jamais bloqué, même si l'IA est indisponible : une note claire est écrite dans tous les cas.

## Installation (pour reproduire)

1. Créer une instance développeur gratuite ServiceNow (PDI).
2. Créer une System Property `groq.api.key` (type string) avec une clé Groq.
3. Créer une Business Rule sur la table Incident :
   * When : after, Insert
   * Advanced : coller le script `business-rule-ia-suggestion.js`
4. Créer un incident de test et vérifier la suggestion dans les Work notes.

## Module multi agents (CrewAI)

En complément de la partie native, un module en Python explore une approche multi agents avec CrewAI. Trois agents spécialisés traitent un incident : un Classeur (catégorie, priorité, équipe), un Résolveur (solution) et un Gardien sécurité (contrôle de la proposition, avec un avis VALIDE ou À REVOIR).

Fichiers :
* `multi_agents_crewai.py` : version autonome, qui traite un incident fourni dans le script.
* `multi_agents_crewai_servicenow.py` : version qui vise à lire et écrire directement dans ServiceNow via la Table API. Travail en cours : sur l'instance développeur utilisée, les appels REST authentifiés (authentification basique comme clé d'API) renvoient la page de connexion de l'instance, ce qui indique une configuration de sécurité bloquant l'authentification REST entrante. La lecture et l'écriture en direct étant déjà assurées par la Business Rule native, ce module est conservé en version autonome en attendant.

Les clés ne sont pas écrites dans le code. Elles sont lues depuis un fichier `.env` local, non versionné. Un fichier `.env.example` sert de modèle.

Lancer la version autonome :
1. `pip install crewai litellm python-dotenv`
2. Copier `.env.example` en `.env` et renseigner la clé Groq.
3. `python multi_agents_crewai.py`

## Auteur

Mohamed Achraf Hafdi
