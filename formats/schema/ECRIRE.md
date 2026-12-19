# Consigne : écrire UN schéma animé (@situation.douteuse)

Tu es lancé automatiquement (`tools/schema_run.py`), sans personne devant l'écran. Tu écris **un seul** sujet dans `formats/schema/brouillons/{{ID}}/` :
`sujet.js` et `episode.json`. Rien d'autre : pas de git, pas de publication, aucun autre fichier.

**Thème imposé : {{THEME}}** (ville, cuisine, corps, transport, nature, maison, loisirs, objet). {{SUJET}}

## Le format
Vidéo muette de 10 à 16 s en boucle parfaite : une question en titre, une petite simulation vraie, le calcul et deux courbes en direct. Fond blanc, trait noir.
Lis d'abord le modèle `formats/schema/s01/` (sujet.js + episode.json), la boîte à outils `formats/schema/engine/base.js` et la mise en page `formats/schema/engine/cadre.js`.

## Le sujet
- Quelque chose que tout le monde a vu ou utilisé, avec une **réponse qui surprend**. Le titre est une vraie question à 2 réponses possibles, en « tu » ou très concrète, 2 lignes de 34 caractères max. La réponse se comprend en regardant, sans lire la légende.
- Le phénomène doit se voir bouger et se mesurer (force, pression, température, débit, vitesse, énergie…). Sujets variés : pas toujours de la mécanique.
- Interdit : danger à reproduire, médicament, diagnostic, politique, religion, marque dénigrée, personne réelle. Aucun sujet de la liste en bas.

## Pistes (facultatif)
Sujets qui ont percé ailleurs (`NICHE.md`), à prendre seulement s'ils vont avec le thème imposé et ne sont pas déjà faits. Reprends l'idée, jamais le dessin, le titre ou le texte d'un autre compte : transport = à vélo, on braque un instant à gauche pour tourner à droite ; aiguillage de train ; objet = languette de canette (levier) ; pourquoi 5 pieds à une chaise de bureau ; ville = rideau d'air à l'entrée des magasins ; maison = palan et poulies ; loisirs = corde rallongée d'un mètre.

## La source
Page officielle, universitaire, d'un fabricant ou d'une encyclopédie sérieuse, lisible sans navigateur. Vérifie-la : `tools/source_grab.sh URL "mot1|mot2"`.
`preuves` : 2 ou 3 extraits **copiés** de la page (12 caractères min) qui prouvent le mécanisme ou la réponse. Les valeurs choisies par toi sont réalistes et annoncées dans `hypotheses` et `infos`.

## sujet.js
Définit `const SUJET={duree,titre,infos,etat,scene,calcul,phrase,detail,courbes,sons}` comme dans s01.
- `etat(t)` : toute la physique, fonction pure de t, **continue et identique à t=0 et t=duree**. Les nombres affichés viennent tous de là. Le dessin suit `etat` (même position, même sens).
- `scene(s,t)` : zone x 40–1040, y 320–1110 (le décor peut sortir à gauche et à droite). Objets grands, reconnaissables, détaillés, légendés. Remplis la zone : pas de grand vide, pas d'icône seule.
- `calcul(s,t)` : morceaux [texte, couleur, options] sur une ligne, 960 px max. `phrase(s,t)` : une ligne courte (62 caractères max) qui explique le moment.
- `detail(s,t)` : gros plan du mécanisme, x 50–520, y 1290–1725. `courbes` : exactement 2, {titre, f(s), min?, max, reperes, dec?, couleur}.
- `sons` : 3 à 20 bruitages {type,t,d?,f?,g?,n?} calés sur l'action ; types : moteur ding pas clac souffle eau bip grave.
- Ça bouge dès la première seconde. Textes ≥ 23 px, jamais superposés, espace insécable inutile, virgule décimale (`fr(x,1)`).
- Interdit dans le code : réseau, window, document, Date, Math.random, setTimeout, import… Pour du faux hasard : `alea(n)`.
- N'invente pas de logo ni de marque.

## episode.json
Mêmes champs que s01. `id` = minuscules-et-tirets, décrit le sujet. `verifs` : au moins 4 calculs {t, mesure (champ de etat), calcul (expression avec des nombres seulement)}, refaits à la main depuis la formule de physique et non recopiés du code.
`legende` : question, réponse expliquée simplement en 2 ou 3 phrases, appel au commentaire, mention des simplifications, `🤖 Vidéo réalisée avec l'IA`, 4 à 6 hashtags dont `#lesaviezvous`.

## Contrôle obligatoire
`python3 tools/schema_check.py formats/schema/brouillons/{{ID}}` jusqu'à ✓, puis **regarde** `build/planche.png` et `build/grand_0.png`, `grand_1.png`, `grand_2.png` avec Read.
Corrige tout ce qui est moche, vide, illisible, mal aligné ou physiquement faux (un objet qui traverse un autre, une flèche dans le mauvais sens…), puis relance le contrôle. Fais au moins un tour d'amélioration visuelle.
Un relecteur exigeant passera derrière toi. Termine par une ligne : `id | question | réponse | source`.
