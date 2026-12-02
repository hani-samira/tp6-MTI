# TP6 - Design patterns structurels / comportementaux (Adapter, Facade, Proxy, Strategy, Observer)

Lancer le jeu : `py game_tp6.py`   (Python 3 + `pip install pygame`)
Tests : `py -m pip install pytest` puis `py -m pytest test_tp6.py`

Le TP4 (`tp4/`) et le TP5 (`tp5/`, `workshop/`, `game_tp5.py`) ne sont PAS modifies.
Tout le TP6 est dans `tp6/` (le plateau, le rendu et l'app du TP5 sont etendus) et `workshop6/`.

> Remarque : l'enonce `tpN6` parle de "MVC workshop", mais les pages 83-90 du livre sont le
> Workshop No. 6 (Adapter, Facade, Proxy, Strategy, Observer). C'est ce qui est fait ici.

## Workshop (livre p.83-90, + optionnel p.91)
| Fichier | Contenu |
|---|---|
| `workshop6/part1_adapter.py` | exemple Person/adapter + analyse/avantages + adapters de dates (YYYY/MM/DD -> MM/DD/YYYY, DD/MM/YYYY) |
| `workshop6/part2_facade.py` | exemple (CCP, eau, Sonelgaz) + facade du portail etudiant + Algerie Poste (guichet unique vs specialises, critique + simulation) |
| `workshop6/part3_proxy.py` | exemple + proxy pass sanitaire (stade) + proxy depot de visa (societe) |
| `workshop6/part4_strategy.py` | exemple + passage licence/master + credit avec/sans interets |
| `workshop6/part5_observer.py` | exemple + notifications du site du departement + calendrier avec rappels |
| `workshop6/part6_tourist_agency.py` | (optionnel) agence de tourisme : Facade + Strategy + Adapter + Singleton + Memento |

Chaque fichier se lance seul : `py workshop6/part1_adapter.py`

## Homework W6 DP (3 exigences choisies, page 133-134)
| Exigence | Pattern | Fichier |
|---|---|---|
| Changer la methode de tir (simple, rafale, rapide, circulaire) | **Strategy** | `tp6/shooting.py` |
| Reagir aux evenements de tir (son, munitions, panneau d'info) | **Observer** | `tp6/events.py` |
| Transformer un monstre en 2e joueur sans modifier `Monster` | **Adapter** | `tp6/ally.py` |

Integration au jeu (`tp6/board.py`, `tp6/render.py`, `tp6/app.py`) :
- `fire()` demande les projectiles a la strategie courante, puis **publie un `ShotEvent`** ; le son,
  l'eclair du canon, le compteur de munitions et le panneau d'info sont des **observateurs**.
- `MonsterPlayerAdapter` enveloppe un `RobotMonster` existant ; il expose l'interface joueur
  (`handle_input`, `hurt`, `tick`, `rect`, `center`...) et delegue au monstre. Il utilise le
  `PlayerManager` du TP5 en mode duo (`set_max_players(2)`), retour a 1 quand l'allie disparait.

### Touches
| Touche | Action |
|---|---|
| `TAB` | changer le mode de tir (Single / Burst / Rapid / Circular) |
| `F2` | recruter / renvoyer le monstre allie (joueur 2) |
| `I J K L` | deplacer le joueur 2 |
| `U` | tir du joueur 2 |
| (inchange) | WASD/fleches, ESPACE, Q/E ou 1-9 (arme), P pause, B boutique |

Ajouter un mode de tir : une classe `ShootingStrategy` + `volley()`. Ajouter un observateur : une
classe `Observer` + `update(event)` puis `board.shots.attach(...)`.
