// A executer dans Scripts - Background.
// But : lire un incident en JavaScript avec GlideRecord et afficher ses champs.
// Sert de point de depart pour comprendre comment lire une donnee ServiceNow.

var gr = new GlideRecord('incident');
gr.get('number', 'INC0010001');

gs.info('Titre : ' + gr.short_description);
gs.info('Demandeur : ' + gr.caller_id.getDisplayValue());
gs.info('Priorite : ' + gr.priority.getDisplayValue());
