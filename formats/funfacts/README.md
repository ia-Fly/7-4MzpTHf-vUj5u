# Format FUN FACTS (depuis le 22/11/2026) — format principal, 1 vidéo tous les 2 jours à une heure aléatoire entre 18:00 et 20:00 (Paris)

Demande de Matis : vidéos style graphique « Omertà » (fond sombre quadrillé, pictos line-art blancs, HUD mono en haut,
gros sous-titres Barlow Condensed avec mot-clé rouge #FF4B2B, menthe #5EF5B4 pour le positif), sur des fun facts qui
apprennent quelque chose : couples, vie de tous les jours, choses importantes à savoir. Sujet cherché sur le web, source fiable.
~30 s, **la vidéo boucle** (dernière phrase qui s'enchaîne sur la première, dernière image = première image).
ElevenLabs pour voix, musique de fond, bruitages. **La voix doit dominer et être parfaitement compréhensible.**
FROMAGISTAN reste un bonus occasionnel.

## Choix figés
- Heure de publication (Matis, 28/11/2026) : **aléatoire entre 18:00 et 20:00 à Paris**, plus jamais 19:00 pile. `python3 tools/post_time.py` tire l'heure (minute au hasard) ; utilise ses champs `date` et `publicationDate` tels quels.
- Voix : **Lucas Doré — Casual Narrator** `ULDw9NhSQODAHXxn70tR`, modèle `eleven_v4`, 1 prise. (Matis l'a choisie le 22/11.)
- Compte ElevenLabs du connecteur = **gratuit** (10 000 caractères/mois). Script ≤ 480 caractères. Si « Free generations are busy » :
  ne pas relancer en boucle ; musique de repli = `ep01/score` (dans la banque : score.mp3, drone sombre) — à stocker dans assets.
- Rendu : `planches/style.css` + fonts de `assets/fonts` (Anton, Barlow Condensed, JetBrains Mono, Inter) ; `rf2.py URL video out.mp4 DUR t0 n_fin`
  (2 processus en parallèle, ~5 min pour 29 s). `LOCAL_ROOT=<dossier planches>`.
- Mixage : voix normalisée, musique ~ -30 dBFS RMS + ducking 45 % sous la voix, bruitages courts un à la fois, loudnorm -14 LUFS.
- Vérif : `tools/check_video.py` puis `tools/asr_check.py <mp4> "<texte>" --lang fr` → score ≥ 0,85.
- Publication : `tools/media.py add` → Metricool (brand 7631727) Instagram REEL isAiGenerated + TikTok isAigc, couverture = image à 0,5 s,
  1er commentaire = la source. Puis `media.py rm`.

## Sujets — rotation (Matis, 17/12/2026)
Varier les sujets ; jamais deux vidéos de la même catégorie à la suite, toutes les catégories passent sur un lot de 10.
1. **Voiture** — entretien, conduite, pièges, fonctionnement (frein, boîte, turbo, pneu…).
2. **Vie de tous les jours** — santé, argent, maison, sommeil, arnaques.
3. **Famille / couple** — relations, enfants, psychologie du quotidien.
4. **Métiers** — un métier différent à chaque fois : secret, chiffre ou geste que personne ne connaît.
5. **Objet inconnu** — présenter un objet que peu de gens connaissent (ou un objet courant dont on ignore l'usage caché).
6. **Problème méconnu** — un problème que presque personne ne connaît, avec la preuve et l'antidote.

**Vue éclatée** : dès que le sujet est un objet ou une mécanique, montrer son fonctionnement en **plan éclaté**
(pièces en line-art blanc qui s'écartent, légendes, la pièce clé en rouge #FF4B2B), puis les pièces se ré-assemblent
pour boucler. Toujours une source fiable, comme avant.
Cadence cible via API : 5 vidéos/jour au départ (Matis, 18/12/2026 ; vers 0 h, 5 h, 10 h, 15 h, 20 h + 0 à 60 min au hasard), +2 par lot de 10 si la moyenne de vues à 48 h baisse de moins de 15 %
(15–30 % = on garde, > 30 % = −2).

## Structure qui marche (ép. 01)
Accroche choc 0-3 s (« Le signe n°1… ce n'est pas X ») → révélation (carte rouge) → preuve/chiffre (carte étude) → exemples concrets animés
(gros plan) → message caché → antidote (menthe) → relance qui reboucle (« Alors la prochaine fois… souviens-toi : »).
Jauge HUD (« RISQUE… ») qui revient à l'état du début avant la fin.

## Épisodes
| N° | Date | Sujet | Source |
|---|---|---|---|
| 01 | 22/11/2026 | Le mépris, 1er prédicteur de rupture (Gottman) | gottman.com/blog/the-four-horsemen-contempt |
| 02 | 24/11/2026 | Moins de 6 h de sommeil = 4,2× plus de risques d'attraper un rhume (Prather, Sleep 2015) | cmu.edu/news/stories/archives/2015/august/sleep-and-sickness.html |
| 03 | 25/11/2026 | Liquide déjà retiré = compté comme déjà dépensé ; 6/10 ne savent pas où est passé leur retrait (Barclays) ; effet de dénomination 63 % vs 26 % (Raghubir & Srivastava 2009) | atmmarketplace.com (Barclays ATMnesia) ; doi 10.1086/599222 |
| 04 | 26/11/2026 | Effet du témoin : seul, 85 % donnent l'alerte avant la fin de la crise ; avec 4 autres témoins, 31 % ; antidote = désigner quelqu'un (Darley & Latané 1968) | doi.org/10.1037/h0025589 |
| 05 | 28/11/2026 | Ne pas se rincer la bouche après le brossage (l'eau emporte le fluor concentré) ; pas de bain de bouche juste après ; 2 min 2×/jour, recracher (NHS) | nhs.uk/live-well/healthy-teeth-and-gums/how-to-keep-your-teeth-clean |
| 06 | 30/11/2026 | (v2 : voix accélérée, montage rapide, plus de détails) Faux conseiller bancaire : 516 M€ (+34 % en un an) détournés par manipulation en 2025, forme n°1 ; numéro usurpé ; ta banque ne demande jamais un code SMS ni une validation (Banque de France OSMP ; INC-Conso/Cybermalveillance) | banque-france.fr/system/files/2026-09/CP-OSMP-2026_20260907.pdf |
| 07 | 03/12/2026 | (rattrapage du 02/12, SANS VOIX : crédits ElevenLabs épuisés) As-tu cligné des yeux ? Devant un écran on cligne d'⅓ à ½ moins ; règle 20-20-20 (AAO) — vidéo hypnotique en boucle, texte seul | aao.org/newsroom/news-releases/detail/protect-your-eyes-from-too-much-screen-time |
