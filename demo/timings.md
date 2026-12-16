# Temps mesurés

Machine : RTX 3060 12 Go, 32 Go de RAM, Ubuntu 26.04. Scène *truck* (Tanks and Temples, `tandt_db`), 251 photos.
Toutes les valeurs ci-dessous ont été mesurées sur cette machine. Elles ne viennent pas de l'article.

## Entraînement (`./demo.sh prepare`, fait avant l'exposé)

| Réglage | Résolution | Itérations | Durée | Gaussiennes finales | RAM max |
|---|---|---|---|---|---|
| Essai `-r 2` | 489 × 273 | 3 000 | 67 s (≈ 33 it/s), 78 s au total | 764 216 | ≈ 4 Go |
| **Modèle de la démo** `-r 1` | 979 × 546 | 30 000 | **2 733,6 s = 45 min 34 s** | 2 058 688 | 8,2 Go |

## Courbe (19 instantanés enregistrés)

Loss = 0,8 · L1 + 0,2 · (1 − SSIM) (éq. 7 de Kerbl et al.), calculée sur **une** photo d'entraînement, celle du milieu de la liste.

| Itération | Gaussiennes | Loss |
|---|---|---|
| 1 | 136 029 | 0,293 |
| 100 | 136 029 | 0,194 |
| 500 | 136 029 | 0,115 |
| 1 000 | 204 940 | 0,102 |
| 2 000 | 650 620 | 0,092 |
| 5 000 | 1 486 286 | 0,087 |
| 15 000 | 2 058 688 | 0,084 |
| 30 000 | 2 058 688 | 0,086 |

Les 19 points sont dans `slides/media/courbe.json`. La densification s'arrête à 15 000 itérations, comme le prévoit le réglage par défaut du code officiel.

## Visionneuse (`./demo.sh`)

| Mesure | Valeur |
|---|---|
| Démarrage, cache `viewer_cache.pt` présent | 5 à 6,6 s (6 essais) |
| Premier démarrage (création du cache, lecture des 19 `.ply`) | ≈ 3 min |
| Mémoire GPU (nvidia-smi), un instantané chargé | ≈ 7,9 Go |
| Lecture « Rejouer la construction » | 45 s |

### Résolution de la visionneuse (`HEIGHT`, `QUALITY`), mesurée le 16/12/2026 sur le modèle final

Une image 16:9, modèle de 2 058 688 gaussiennes, RTX 3060.

| Réglage | Rendu | Encodage JPEG | Poids d'une image |
|---|---|---|---|
| 960 × 540, qualité 85 (défaut, tunnel SSH) | 14 ms | 22 ms | 104 Ko |
| 1920 × 1080, qualité 95 (écran sur le PC) | 26 ms | 34 ms | 561 Ko |
| 2560 × 1440, qualité 95 | 38 ms | 58 ms | 883 Ko |

Démarrage avec `HEIGHT=1080 QUALITY=95` : 6 s, HTTP 200.

## Préparation des supports

| Étape | Durée |
|---|---|
| `tools/make_media.py` (images, orbite, vidéo de secours) | 22 s |
| `tools/export.sh` (HTML, vérification, PDF, PPTX) | 25 s |

## Répétitions

| Date | Démarrage visionneuse | Tunnel SSH | Remarque |
|---|---|---|---|
| 15/12/2026, essai 1 | 5,6 s, HTTP 200 | non (test local) | 2e lancement refusé proprement, port libéré à l'arrêt |
| 15/12/2026, essai 2 | 5,0 s, HTTP 200 | non (test local) | idem |
| 15/12/2026, essai 3 | 5,1 s, HTTP 200 | non (test local) | idem |
| [À COMPLÉTER] depuis le portable | | eduroam ou Tailscale | à faire avant le jour J |
