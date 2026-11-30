# Fun fact 06 — le faux conseiller bancaire (30/11/2026, programmé 19:06 Paris, heure tirée par post_time.py, Metricool post 447681699)
- Sources : Banque de France, OSMP, communiqué du 07/09/2026 (banque-france.fr/system/files/2026-09/CP-OSMP-2026_20260907.pdf) :
  fraude par manipulation 516 M€ en 2025 (+34 %), 41,6 % de la fraude aux moyens de paiement ; « la forme la plus fréquente est la fraude au faux conseiller bancaire » ;
  « une banque n'a jamais besoin de demander à son client quelque manœuvre que ce soit pour arrêter un paiement suspecté d'être frauduleux ».
  INC-Conso avec Cybermalveillance.gouv.fr (inc-conso.fr/content/que-faire-en-cas-darnaque-au-faux-conseiller-bancaire-avec-cybermalveillance) :
  l'escroc « usurpe même le numéro de téléphone de votre banque » ; demande des codes reçus par SMS / de valider sur l'appli ;
  « un conseiller de votre banque ne vous demandera jamais votre mot de passe ou des codes de confirmation ». Rien d'autre (pas de « rappelle ta banque » : non lu dans une source).
- ElevenLabs (gratuit) : voix 474 crédits (flow taLxOU86SZk3BxeJed42, gen hGfgcA8wZgWIfiHU5OXQ, 27,1 s). Musique réutilisée (raa3nwek3AfIh8xt8w9h / DwgyqlWDtW3AclsBGs3i, 0 crédit).
  Bruitages tous synthétisés dans mix.py (sonnerie 2 tons, pops, compteur, verrou, clic) : 0 crédit. Reste : 10 000 − 8 675 = 1 325 caractères (remise à zéro le 15/12).
- Voix étirée à 29,0 s (CUTS). Musique -30 dBFS RMS avant ducking 80 %, -13,95 LUFS. Carte d'abonnement 24,26-26,05 s (clic 25,1 s).
  Boucle : le téléphone sonne (même phase) au début et à la fin, HUD RISQUE 2/5 « APPEL » au début et à la fin.
- ASR Whisper base : 0,88 voix seule / 0,89 mp4 (le modèle base entend « froide » pour « fraude » et « 56 » pour « 516 » ; la transcription par segments donne bien « 516 millions »).

## v2 (30/11, demande de Matis : montage plus rapide, voix plus rapide, plus de détails) — remplace la v1 dans Metricool (même uuid, nouvel id 447723321), toujours 19:06
- Script 638 caractères (script.txt) : scénario détaillé (numéro affiché, « paiement suspect », code SMS / validation = tu valides sa fraude), 516 M€ + « +34 % en un an »,
  « ta banque ne te demandera jamais un code », « raccroche », « déjà piégé ? alerte ta banque, fais opposition, change ton code » (INC-Conso/Cybermalveillance).
- Voix : flow taLxOU86SZk3BxeJed42, gen c6lKO8uFNvj9oySxiWjQ (34,6 s brut, 638 crédits) → pauses ramenées à ≤ 0,13 s (voice_tight.py) → atempo ×1,1 → 29,0 s. Vidéo 29,4 s.
- Montage plus nerveux : passages de plan en 0,22 s, coup de zoom à chaque sous-titre, flash rouge + euros qui filent à l'appui sur VALIDER, cartes en 0,06 s,
  écrans du téléphone (appel → alerte → SMS/appli → raccroché/verrou), checklist « tout de suite » cochée au rythme de la voix.
- -13,8 LUFS ; ASR base 0,85 voix seule / 0,86 mp4. Reste ElevenLabs : 10 000 − 9 313 = 687 caractères (remise à zéro le 15/12).
