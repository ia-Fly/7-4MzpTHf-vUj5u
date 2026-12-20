# Consigne : recharger la file des fun facts (@situation.douteuse)

Tu es lancé automatiquement sur le PC de Matis (`tools/refill.sh`), sans personne devant l'écran.
Ton seul travail : écrire **{{N}} nouveaux scénarios** vérifiés dans `formats/funfacts/file/brouillons/`.
Le script qui t'a lancé valide, déplace, commite et pousse lui-même. **Tu ne touches à rien d'autre** :
pas de git, pas de publication, aucun fichier hors de `formats/funfacts/file/brouillons/`.

## 1. Lire avant d'écrire
- Les modèles : `formats/funfacts/file/*.json` et `formats/funfacts/file/publies/*.json` (même format).
  Les 6 premiers (stylo, distance de sécurité, veilles cachées, noyade, farine, monoxyde) sont la référence de qualité.
- La liste des sujets déjà faits ou en file, **à ne pas refaire** (même idée = doublon, même avec d'autres mots) :
  titres de `file/*.json`, `file/publies/*.json`, `file/rejetes/*.json`, et `ep*/episode.json`.
- **Règle absolue de Matis : jamais deux fois le même scénario.** La liste complète des sujets existants est à la fin
  de cette consigne. Même idée, même fait, même chiffre sous un autre titre = doublon : choisis un autre sujet.
  Le validateur rejette aussi les titres ou scripts trop proches d'un sujet existant.
- `formats/funfacts/README.md` (ligne éditoriale, catégories, vues éclatées).

## 2. Chaque scénario
Fichier `formats/funfacts/file/brouillons/<id>.json`, `id` en minuscules-avec-tirets (3–60 caractères), identique au nom du fichier.

Champs : `id`, `categorie`, `theme` (1–2 mots en MAJUSCULES, affiché en haut), `titre`, `script`, `source_nom`,
`source_url`, `preuves`, `legende`, `accroche`, `potentiel`, `scene` (facultatif), `hero`, `hud` (facultatif), `accessoires` (liste, peut être vide), `cartes`,
`eclate` (seulement si l'objet existe dans `formats/funfacts/engine/eclates/`).

- **categorie** : `psycho`, `voiture`, `quotidien`, `famille`, `metiers`, `objet` ou `probleme`. Un tiers du lot en `psycho`, le reste à parts égales.
  `psycho` = couple, amitié, psychologie, cerveau, rapport à l'argent (`famille` = enfants et parents). Pour `psycho` : un comportement que la personne
  reconnaît chez elle ou dans son couple, expliqué par **une étude précise et citée** (université, revue, institut reconnu comme Gottman, APA, CNRS, Inserm).
  Le script ne dit pas plus que l'étude : un lien n'est pas une cause, un petit groupe n'est pas « tout le monde ». Interdit : « les hommes sont… », « les femmes sont… »,
  diagnostic, manipulation, pseudo-science. Si l'étude a été contestée ou non reproduite, change de sujet.
- **script** : français parlé, tutoiement, **55–75 mots** (≈ 20–25 s ; au-delà, les gens partent). Structure qui marche :
  accroche choc (phrase 0) → révélation → preuve chiffrée avec la source citée → détail concret → le bon réflexe →
  `Abonne-toi pour plus de tips.` (mot pour mot) → relance `Et la prochaine fois que …, souviens-toi :`
  (ou `demande-toi :` si la phrase 0 est une question) qui doit **reboucler grammaticalement sur la phrase 0** (la vidéo tourne en boucle).
  Mots en rouge : `*mot*` (danger, erreur, chiffre choc). Mots en vert : `_mot_` (le bon geste). Peu, mais bien choisis.
  Nombres **en lettres** dans le script (la voix les lit mieux) ; ils s'affichent en chiffres tout seuls.
  Attention : chaque « . », « ? » ou « ! » termine une phrase. Les index de phrase (0, 1, 2…) en dépendent.
- **1re phrase (la plus importante de toute la vidéo)** : la moitié des gens partent avant 3 s. 12 mots maximum, elle parle de
  **« toi »** et d'un geste ou d'un objet que la personne a tous les jours, avec une contradiction ou une conséquence surprenante.
  Bon : « Te rincer la bouche après le brossage, c'est une erreur. » « Plus il y a de témoins, moins chacun réagit. »
  Mauvais (71 % de départs) : « Presque un adulte sur trois ne bouge pas assez » : une statistique ou un conseil de santé que tout le monde connaît.
  **Interdit en 1re phrase** (Reels à 54–72 % de départs, tous sous 200 vues) : la consigne qui donne déjà la réponse
  (« …, c'est interdit », « …, c'est non »), la statistique mondiale (« un adulte sur trois… »), l'ordre (« regarde le centre »).
  **À viser** (27–41 % de départs) : un mécanisme caché de ton cerveau, de ton argent, de ton couple, de ton corps ou d'un objet,
  avec la réponse gardée pour la phrase 1 ou 2. Ex. « Les billets que tu as déjà retirés, ton cerveau les croit dépensés. »
  Au moins la moitié du lot sur psychologie, argent, couple, sommeil ou objet à secret ; une règle de sécurité seulement si elle surprend.
- **gabarit** (facultatif) : trois débuts de phrase qui marchent ailleurs (demande de Matis, 19/12/2026). **Un scénario sur trois au plus**, seulement si la phrase reste
  naturelle et vraie ; varie les trois, et change les mots à chaque fois. Écris alors le champ `gabarit` :
  `chez-toi` : « Quelqu'un chez toi [geste banal] avant de [autre geste] ? » Le geste est l'erreur que la vidéo explique.
  `un-bon` : « Un bon [couple, ami, patron…], c'est pas celui qui [idée reçue]. » La bonne réponse arrive plus loin dans le script, prouvée par la source.
  `rappel` : « Juste pour rappel, [quand ou où], les règles changent [où]. » Uniquement pour une vraie règle, en vigueur, sur une page officielle. Jamais de fausse urgence
  ni de « demain » : la vidéo peut sortir plusieurs semaines après.
- **accroche** : titre géant affiché dès la première image, lu sans le son. 1 ou 2 lignes séparées par `|`, 22 caractères max par
  ligne (viser 10–16), un mot fort entre `*…*`. Il donne envie de savoir la suite sans répéter mot à mot la voix, et **reste vrai**
  au regard de la source (pas d'exagération). Ex. `TON CONGÉLO|CONSOMME *+30 %*`.
- **potentiel** : note honnête de 1 à 5 (« est-ce que je l'enverrais à un ami ? »). 5 = surprenant ET concerne tout le monde ;
  1 = consigne connue ou métier lointain. **N'écris pas de sujet à 1 ou 2** : cherche-en un autre. Les meilleurs passent en premier.
- **voix** : ne mets rien, elle est choisie automatiquement selon le sujet (`tools/voix_choix.py`). `"homme"` ou `"femme"` seulement si le sujet l'impose.
- **scene** : décor animé : `personne` (défaut, tient l'objet `hero`), `couple`, `groupe`, `route`.
- **source** : une page **officielle ou très fiable** (organisme public, ministère, Santé publique France, ameli, INRS,
  ANSES, ADEME, Sécurité routière, service-public, OMS, NHS, CDC, fabricant pour ses propres produits, grand média
  de vérification). **Pas de blog, forum, réseau social ni site d'assurance-marketing si un organisme officiel existe.**
  La page doit être lisible sans navigateur : vérifie-la avec
  `tools/source_grab.sh URL "mot1|mot2"` (affiche le code HTTP et les phrases qui contiennent ces mots).
  Si c'est 403/404, si la page est vide ou ne contient pas le fait : **change de source ou de sujet**.
- **preuves** : 2 ou 3 morceaux de texte **copiés de la page** (chiffre + expression clé) qui prouvent le fait.
  Le validateur vérifie qu'ils y sont (sans tenir compte des accents ni de la ponctuation).
  **N'écris rien dans le script que la page ne dit pas**, sauf un conseil de bon sens sans danger.
- **legende** : 3–5 lignes, emoji sobre, le fait + le chiffre, `Abonne-toi pour plus de tips 👉`,
  la ligne `🤖 Vidéo réalisée avec l'IA` (obligatoire), puis 4–6 hashtags dont `#lesaviezvous`.
- **hero.picto** et tous les `picto` : uniquement ceux de `formats/funfacts/engine/pictos/` (nom sans .svg).
- **cartes** (une seule à l'écran à la fois, 2–3 par scénario, sur des phrases différentes) :
  `etude` {titre, coin, picto, texte, tampon}, `chiffre` {valeur, compteur:true, titre?, texte, couleur},
  `comparaison` {gauche:{picto,label,couleur}, droite:{…}}, `conseil` {picto, texte, couleur}, `bulle` {picto, texte, couleur},
  `jauge` {valeur "NN %", texte}. Repère : `phrase` (index) et éventuellement `quand` (mots exacts de cette phrase).
  Couleurs : `rouge`, `menthe`, `blanc`. Textes courts en MAJUSCULES (≤ 22 caractères).
  Pas de carte sur la phrase « Abonne-toi… » (elle a déjà la sienne) ni sur la relance.
- **hud** : {label, etats:[{phrase, quand?, niveau 1–5, texte, couleur}]} : jauge en haut, revient seule à l'état 0 à la fin.
- **accessoires** : petits pictos à gauche/droite du héros {phrase, quand?, fin?, picto, cote, barre?, couleur?}.
- **eclate** : seulement pour un objet dessiné dans `engine/eclates/` (voir `ep09/episode.json`). N'invente pas d'objet.

## 3. Contrôle obligatoire
Après chaque fichier : `python3 tools/queue_check.py formats/funfacts/file/brouillons/<id>.json`.
Tant qu'il y a ✗ : corrige (3 essais max), sinon **supprime le brouillon** (Write d'un fichier vide n'est pas une
suppression : réécris-le avec `{}` pour qu'il soit ignoré) et passe à un autre sujet.

## 4. Interdits
- Sujets médicaux à risque (dosage de médicaments, diagnostic), politique, religion, faits divers, personnes réelles
  privées, marques dénigrées, peur gratuite. Rien de payant, aucun lien de vente.
- Faits approximatifs, « études montrent » sans étude précise, chiffres arrondis différemment de la source.
- Doublons d'un sujet déjà fait.

Termine par un résumé d'une ligne par scénario : `id | catégorie | fait | source`.
