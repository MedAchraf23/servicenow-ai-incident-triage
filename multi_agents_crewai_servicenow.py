# Module multi agents (CrewAI) connecte a ServiceNow -- TRAVAIL EN COURS
#
# Objectif : lire un incident reel dans ServiceNow via la Table API, le faire
# traiter par les trois agents, puis reecrire le resultat dans l'incident.
#
# Statut : non finalise sur l'instance developpeur utilisee. Les appels REST
# authentifies (authentification basique comme cle d'API) renvoient la page de
# connexion de l'instance, ce qui indique une configuration de securite de
# l'instance qui bloque l'authentification REST entrante. La lecture et
# l'ecriture en direct sont deja assurees par la Business Rule native
# (voir business-rule-ia-suggestion.js), donc ce module reste une piste a finaliser.
#
# Les secrets sont lus depuis un fichier .env local (non versionne).
# Copier .env.example en .env et y renseigner les valeurs.

import os
import requests
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()

# --- Configuration ServiceNow ---
INSTANCE = os.environ["SN_INSTANCE"]          # ex : https://devXXXXXX.service-now.com
SN_API_KEY = os.environ["SN_API_KEY"]
INCIDENT_NUMBER = os.environ.get("INCIDENT_NUMBER", "INC0010001")

# --- Configuration IA ---
GROQ_API_KEY = os.environ["GROQ_API_KEY"]
MODELE = "groq/openai/gpt-oss-120b"

# En-tetes ServiceNow (authentification par cle d'API)
SN_HEADERS = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "x-sn-apikey": SN_API_KEY
}

# --- 1. Lire l'incident depuis ServiceNow ---
url = INSTANCE + "/api/now/table/incident"
params = {"sysparm_query": "number=" + INCIDENT_NUMBER, "sysparm_limit": 1}
resp = requests.get(url, headers=SN_HEADERS, params=params)
incident = resp.json()["result"][0]
sys_id = incident["sys_id"]
INCIDENT = incident["short_description"]
print("Incident lu :", INCIDENT)

# --- 2. Les agents ---
llm = LLM(model=MODELE, api_key=GROQ_API_KEY)

classeur = Agent(role="Classeur d'incidents",
    goal="Donner la categorie, la priorite et l'equipe adaptee pour un incident",
    backstory="Tu es un expert du support IT qui trie les incidents avec precision.",
    llm=llm, verbose=True)

resolveur = Agent(role="Resolveur d'incidents",
    goal="Proposer une solution claire et courte pour resoudre l'incident",
    backstory="Tu es un technicien support experimente qui propose des solutions concretes.",
    llm=llm, verbose=True)

gardien = Agent(role="Gardien securite",
    goal="Verifier la proposition et signaler tout risque de securite",
    backstory="Tu es un expert cybersecurite qui controle les suggestions avant application.",
    llm=llm, verbose=True)

# --- 3. Les taches ---
tache_classer = Task(
    description="Analyse cet incident et donne la categorie, la priorite (faible, moyenne, haute) et l'equipe adaptee.\n\nIncident : " + INCIDENT,
    expected_output="Categorie, priorite et equipe.", agent=classeur)

tache_resoudre = Task(
    description="A partir de l'incident et de sa classification, propose une solution courte et concrete.",
    expected_output="Une solution en quelques etapes.", agent=resolveur)

tache_verifier = Task(
    description="Relis l'incident et la solution. Signale tout risque de securite (phishing, manipulation, action dangereuse). Termine par VALIDE ou A REVOIR, avec une raison.",
    expected_output="Un avis securite, puis VALIDE ou A REVOIR.", agent=gardien)

# --- 4. Le crew ---
crew = Crew(agents=[classeur, resolveur, gardien],
    tasks=[tache_classer, tache_resoudre, tache_verifier],
    process=Process.sequential, verbose=True)

resultat = crew.kickoff()

# --- 5. Recomposer la note et la renvoyer dans ServiceNow ---
sorties = resultat.tasks_output
note = ("[Suggestion multi-agents IA - a valider par un humain]\n\n"
        "== Classification ==\n" + sorties[0].raw + "\n\n"
        "== Solution proposee ==\n" + sorties[1].raw + "\n\n"
        "== Controle securite ==\n" + sorties[2].raw)

patch_url = INSTANCE + "/api/now/table/incident/" + sys_id
patch_resp = requests.patch(patch_url, headers=SN_HEADERS, json={"work_notes": note})

print("\nStatut ecriture ServiceNow :", patch_resp.status_code)
print("\n=== Note ecrite dans", INCIDENT_NUMBER, "===\n")
print(note)
