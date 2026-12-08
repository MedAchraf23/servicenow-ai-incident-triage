// Business Rule : IA - Suggestion incident
// Table   : Incident [incident]
// When    : after, Insert
// But     : a chaque nouvel incident, demander a une IA une analyse
//           (categorie, priorite, equipe, solution) et l'ecrire en Work note
//           comme proposition a valider par un humain.
//
// La cle d'API est lue depuis la System Property groq.api.key.
// Aucun secret ne figure dans ce fichier.

(function executeRule(current, previous /*null when async*/) {

    try {
        var apiKey = gs.getProperty('groq.api.key');
        var titre = current.short_description + '';

        var question = "Voici un incident informatique : \"" + titre + "\". " +
        "Donne en francais : une categorie, une priorite (faible, moyenne, haute), " +
        "l'equipe adaptee, et une solution courte. Reponds en texte simple.";

        var r = new sn_ws.RESTMessageV2();
        r.setEndpoint('https://api.groq.com/openai/v1/chat/completions');
        r.setHttpMethod('POST');
        r.setRequestHeader('Authorization', 'Bearer ' + apiKey);
        r.setRequestHeader('Content-Type', 'application/json');
        r.setRequestBody(JSON.stringify({
            "model": "openai/gpt-oss-120b",
            "messages": [ { "role": "user", "content": question } ]
        }));

        var response = r.execute();
        var status = response.getStatusCode();

        if (status == 200) {
            var data = JSON.parse(response.getBody());
            if (data && data.choices && data.choices.length > 0) {
                var reponseIA = data.choices[0].message.content;
                current.work_notes = "[Suggestion IA - a valider par un humain]\n" + reponseIA;
            } else {
                current.work_notes = "[Suggestion IA] Reponse vide de l'IA, a traiter manuellement.";
                gs.error('Suggestion IA : reponse sans contenu');
            }
        } else {
            current.work_notes = "[Suggestion IA] Service IA indisponible (statut " + status + "), a traiter manuellement.";
            gs.error('Suggestion IA en echec, statut ' + status);
        }

        current.update();

    } catch (e) {
        current.work_notes = "[Suggestion IA] Erreur technique, a traiter manuellement.";
        current.update();
        gs.error('Erreur suggestion IA : ' + e.message);
    }

})(current, previous);
