# Rap Déclassifié

Le workflow **Rap Déclassifié** recherche tous les jours à 9 h 17 (Paris) des signaux de presse via Google Actualités. Le lundi, il ajoute une piste de fond. Les niveaux sont un prétri de titres, sans certification de vérité, sans accès direct aux listes X ni aux livres. La priorité va aux procédures judiciaires documentées dans tous les genres musicaux. Les récits s’adressent à un public familial francophone.

**Rap Déclassifié • Production** fonctionne sur GitHub Actions, le mardi, vendredi et dimanche à 4 h 37 heure de Paris. Ce sont des occasions de produire, sans quota. La production autonome ne demande ni PC, ni intervention de ChatGPT, ni dossier ZIP. Le flux Studio séparé permet une reprise manuelle facultative.

## Mise en route unique

1. Activer YouTube Data API v3 dans un projet Google adapté à la diffusion. Autoriser la bonne chaîne en OAuth hors ligne, avec le périmètre https://www.googleapis.com/auth/youtube. Utiliser un client de production et un projet autorisé à publier. Un compte en mode test ou un projet non vérifié peut empêcher la diffusion ou perdre l’accès.
2. Enregistrer dans Actions Secrets le secret YT_OAUTH contenant le JSON de l’utilisateur autorisé (client_id, client_secret, refresh_token et token_uri). Ne jamais le commettre. Le programme compare la chaîne connectée au handle @RapDeclassifie.
3. Définir la variable Actions RD_MODE sur PILOTE. Le premier couple de vidéos reste privé. Si une vidéo portant le préfixe de la chaîne existe déjà dans les 50 dernières, la production pilote s’arrête.
4. Après validation du premier épisode, régler RD_MODE sur AUTO. Seules les futures productions sont programmées. Le pilote reste privé. Supprimer la variable pour arrêter la production. La veille possède son propre bouton de désactivation. L’arrêt ne déprogramme pas les vidéos déjà transmises à YouTube.

## Circuit

Google Actualités → artistes cités → références de presse trouvées via Wikipédia → extraction d’éléments et preuves → narration originale et contrôle par le même modèle Qwen sur Ollama → voix Piper → FFmpeg → miniature et Short → envoi privé → programmation conditionnelle. Recherche d’archives en amont sur Wikimedia Commons avec licences et métadonnées. Les crédits et les liens accompagnent les exports.

Le Short reprend la première scène complète. Le premier créneau proposé est 18 h 30 et le Short le lendemain à 12 h 30. Les créneaux restent à mesurer. Le contrôle des sources ne garantit ni les faits, ni les licences, ni l’absence d’erreur. Les recherches portent sur les artistes et groupes de tous pays. Le modèle peut refuser tous les candidats. Un projet riche en photos mais pauvre en vidéos peut donner un montage répétitif. Les images sont illustratives, pas des preuves d’événements. Les limites des services, la disponibilité des sources, les ressources du serveur et les révocations OAuth peuvent interrompre le fonctionnement. Un envoi partiel peut laisser un seul fichier privé.

Ce dépôt est public. Aucun média, article intégral, jeton ou script privé ne doit être ajouté au suivi Git. Les étapes sont exécutées sur des machines éphémères.

## Médiathèque facultative

La variable RD_MEDIATHEQUE désigne un dépôt GitHub privé propriétaire/dépôt contenant les fichiers fournis par le créateur. RD_LECTURE est un secret GitHub limité à la lecture de ce dépôt. À la racine, catalogue.json contient une liste d’objets avec fichier, type, credit et autorise_youtube (booléen). Utiliser uniquement des fichiers dont les droits couvrent la diffusion et le montage.

- Le type extrait associe artiste, debut et duree en secondes. Les passages de deux à trois secondes sont réservés aux portraits et aux chapitres sur le parcours musical.
- Le type fond permet d’ajouter une piste avec une licence adaptée.
- Le type illustration associe artiste et contexte à une image ou vidéo de complément déjà générée. Le montage indique son origine à l’écran.

Les archives photographiques réelles restent prioritaires. Les éléments complémentaires sont sélectionnés selon le texte de la scène. Si la médiathèque est absente, la narration reste autonome.

### Choix du fond par chapitre

Chaque fond peut préciser un artiste, un ou plusieurs styles et une ou plusieurs ambiances. Le champ artiste réserve la piste à cet artiste. Le programme cherche les styles dans le titre, la description et les notes qui mentionnent l’artiste. Il détecte l’ambiance dans le texte du chapitre. Les deux critères utilisent des mots-clés. Exemples de champs pour une piste autorisée du catalogue :

```json
{"type":"fond","style":["rap","drill"],"ambiance":["portrait","ascension"]}
```

Ajouter les champs fichier, credit et autorise_youtube indiqués plus haut. Les valeurs d’ambiance sont portrait, ascension, enquete, justice, recueillement, conclusion et neutre. Pour un fond transversal, omettre style. Pour les passages judiciaires et les hommages, seuls les fonds portant une ambiance correspondante ou neutre sont admis. La sélection favorise la variété et applique des fondus. Sans piste compatible, la voix reste seule. Le Short reprend le mixage de la première scène.
