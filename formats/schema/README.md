# Format SCHÉMAS ANIMÉS (Matis, 19/12/2026) — en plus des fun facts

Une question en titre, une petite simulation vraie, le calcul et deux courbes en direct. 10 à 16 s, boucle parfaite, sans voix, fond blanc.
**Cadence : 1 jour sur 2 vers 16 h, sauf le mardi (réservé au 8-bit, `formats/pixel`)** (15:45 + 0 à 30 min), automatique, première sortie le 31/12/2026 (`state.json > schema_auto`). TikTok et YouTube suivent.
**Sujets variés** : rotation de 8 thèmes (ville, cuisine, corps, transport, nature, maison, loisirs, objet).

- `sNN/` : `sujet.js` (simulation + dessin) et `episode.json` (source, preuves, calculs refaits, légende). Modèle : `s01`.
- `engine/` : `base.js` (outils de dessin), `cadre.js` (mise en page), `moteur.py` (rendu coupé du réseau), `son.py` (musique et bruitages synthétisés).
- Chaîne (`tools/schema_run.py prepare`, timer `schema-prepare`, 03:25, garde 3 vidéos prêtes) : Claude écrit (`ECRIRE.md`) → `tools/schema_check.py`
  → un second Claude relit (`RELIRE.md`) → 3 passages au plus, sinon `refuses/` → rendu → page d'aperçu.
- Retirer une vidéo prête : `python3 tools/schema_run.py refuse sNN`. Pause de la série : `touch ~/studio-local/schema/PAUSE`.
- Série exclue des comparaisons des fun facts dans `tools/bilan.py` (section à part).
