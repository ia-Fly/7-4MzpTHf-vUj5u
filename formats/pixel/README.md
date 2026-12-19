# Format 8-BIT (Matis, 19/12/2026) — le mardi vers 16 h

Un objet du quotidien ouvert en pixel art 3D : il fonctionne, on ralentit, on regarde dedans en 3 ou 4 étapes. 12 à 16 s, boucle parfaite, sans voix, musique de console.
**Le mardi, il prend le créneau de 16 h des schémas** (qui reprennent le lendemain si c'était leur tour). Première sortie le 05/01/2027 (`state.json > pixel_auto`).

- `pNN/` : `sujet.js` (mécanisme, objet 3D en GLSL, caméras, étapes) et `episode.json`. Modèle : `p01` (serrure).
- `engine/` : `base.js` (police, matières, fonctions), `cadre.js` (lancer de rayons 270x480, palette, tramage). Rendu, son et contrôles communs avec `formats/schema/engine` et `tools/schema_check.py`.
- Même pilote que les schémas avec `--serie pixel` : `python3 tools/schema_run.py --serie pixel status | prepare | refuse pNN`. Garde 2 vidéos prêtes. Pause : `touch ~/studio-local/pixel/PAUSE`.
