# Consigne : écrire UNE vidéo 8-bit « comment ça marche » (@situation.douteuse)

Tu es lancé automatiquement (`tools/schema_run.py --serie pixel`), sans personne devant l'écran. Tu écris **un seul** sujet dans `formats/pixel/brouillons/{{ID}}/` :
`sujet.js` et `episode.json`. Rien d'autre : pas de git, pas de publication, aucun autre fichier.

**Thème imposé : {{THEME}}** (maison, bureau, cuisine, voiture, loisirs, outils). {{SUJET}}

## Le format
Vidéo muette de 12 à 16 s en boucle parfaite, pixel art 3D : un objet du quotidien fonctionne vite (2,5 s), puis on ralentit et on ouvre l'objet en 3 ou 4 étapes, puis retour au début.
Lis d'abord le modèle `formats/pixel/p01/` (sujet.js + episode.json), `formats/pixel/engine/base.js` (outils, police, matières, fonctions GLSL) et `formats/pixel/engine/cadre.js` (moteur).

## Le sujet
- Un objet que tout le monde a eu en main, dont le mécanisme **caché** est malin et se voit bien en coupe (pièces qui bougent, 3 à 6 pièces). Reconnaissable en une seconde, vu de l'extérieur ou en coupe.
- Interdit : arme, danger à reproduire, contournement de sécurité, marque ou logo. Aucun sujet de la liste en bas.

## Pistes (facultatif)
Objets qui ont percé ailleurs (`NICHE.md`), à prendre seulement s'ils vont avec le thème imposé et ne sont pas déjà faits. Reprends l'idée, jamais le dessin, le titre ou le texte d'un autre compte : cuisine = machine à capsules, lave-vaisselle ; maison = bouilloire qui s'arrête seule ; bureau = agrafeuse, ôte-agrafes ; voiture = ceinture qui se bloque ; loisirs = billard de bar qui rend la boule blanche ; outils = marteau-piqueur, collier de serrage.
Les bruits collent exactement à l'action : c'est ce qui remplace la voix.

## La source
Page officielle, universitaire, d'un fabricant ou d'une encyclopédie, lisible sans navigateur. Vérifie-la : `tools/source_grab.sh URL "mot1|mot2"`.
`preuves` : 1 à 3 extraits **copiés** de la page (12 caractères min) qui prouvent le mécanisme.

## sujet.js
Définit `const SUJET={duree,titre,ralenti,etapes,etat,uniformes,glsl,vues,cles,dessus,sons}` comme dans p01.
- `etat(t)` : positions de toutes les pièces, fonction pure de t, **continue et identique à t=0 et t=duree**. Les pièces se poussent vraiment : calcule les contacts, aucune ne traverse une autre. Contient des nombres simples pour `verifs`.
- `glsl` : `vec2 map(vec3 p)` (distance, matière) et `float matiere(float id, vec3 p, vec3 n)` (rend id, ou id + 10 pour une face coupée). Matières 1 bleu acier, 2 laiton, 3 rouge, 4 menthe, 5 chrome, 6 argent, 7 bois, 8 noir, 9 violet. Une couleur par pièce, la pièce clé en rouge. Moins de 25 primitives (rendu sans carte graphique). Déclare tes uniformes ; noms interdits : C_ R_ U_ D_ e_. Constantes toujours avec un point (1. et pas 1).
- Coupe l'objet en deux (`max(d, p.z)`) pour montrer l'intérieur. L'objet remplit 60 à 95 % de la largeur dans chaque vue, entre y = 110 et y = 385 (image de 270x480, centre de la vue à y = 250).
- `vues` / `cles` : la caméra change à chaque étape, en douceur ; première et dernière vues identiques.
- `titre` : 2 lignes, 20 caractères max chacune, en MAJUSCULES. `etapes` : [début, fin, TEXTE de 20 caractères max, 1 si rouge]. La première commence à `ralenti[1]`, elles se suivent, la dernière finit 0,5 à 1 s avant la fin.
- `dessus(S,t,K)` : 1 ou 2 étiquettes par étape (`etiquette`), au-dessus de y = 130 ou entre y = 385 et 400, jamais superposées, qui pointent la bonne pièce.
- `sons` : 4 à 20 bruitages {type,t,d?,f?,g?,n?} calés sur l'action ; types : moteur ding pas clac souffle eau bip grave.
- Ça bouge dès la première seconde. Interdit dans le code : réseau, window, document, Date, Math.random, setTimeout, import…

## episode.json
Mêmes champs que p01. `verifs` : au moins 4 {t, mesure (champ numérique de etat), calcul (nombres seulement)} refaits à la main.
`legende` : la question, l'explication en 2 ou 3 phrases simples, une question pour les commentaires, `🤖 Vidéo réalisée avec l'IA`, 4 à 6 hashtags dont `#lesaviezvous` et `#pixelart`.

## Contrôle obligatoire
`python3 tools/schema_check.py formats/pixel/brouillons/{{ID}}` jusqu'à ✓, puis **regarde** `build/planche.png` et `build/grand_0.png`, `grand_1.png`, `grand_2.png` avec Read.
Corrige tout ce qui est moche, trop petit, vide, coupé, illisible ou mécaniquement faux, puis relance le contrôle. Fais au moins un tour d'amélioration visuelle.
Un relecteur exigeant passera derrière toi. Termine par une ligne : `id | question | mécanisme | source`.
