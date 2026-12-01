# KeepMouseMove

Fait bouger la souris en continu, comme le ferait une main humaine, pour
empêcher la mise en veille des écrans quand il n'y a plus d'activité.

Un seul fichier Python, aucune dépendance à installer.

## Fonctionnement

- La souris enchaîne des trajets légèrement courbes vers des points tirés au
  hasard, avec une accélération au départ et un freinage à l'arrivée.
- Chaque trajet a une vitesse moyenne tirée entre 500 et 1100 px/s, suivie
  d'une courte pause (0,05 à 0,4 s).
- Tous les écrans branchés sont parcourus, y compris ceux connectés après le
  lancement.
- Dès que vous bougez la souris vous-même, le programme vous laisse la main.
  Il reprend quand elle est immobile depuis 3 secondes.

Les mouvements sont envoyés par l'extension XTest du serveur X : ils sont vus
comme ceux d'une vraie souris et remettent à zéro le compteur d'inactivité.

## Prérequis

- Linux avec une session **X11** (Wayland n'est pas pris en charge)
- Python 3.8 ou plus récent
- Les bibliothèques `libX11`, `libXtst` et `libXinerama`

Ces bibliothèques sont présentes par défaut sur un Ubuntu de bureau. Si
besoin :

```bash
sudo apt install libx11-6 libxtst6 libxinerama1
```

Pour connaître le type de session :

```bash
echo $XDG_SESSION_TYPE
```

## Installation

```bash
git clone <URL du dépôt>
cd KeepMouseMove
```

## Utilisation

```bash
python3 KeepMouseMove.py
```

Arrêter avec `Ctrl+C`.

Pour le laisser tourner sans garder le terminal ouvert :

```bash
nohup python3 KeepMouseMove.py >/dev/null 2>&1 &
```

et pour l'arrêter ensuite :

```bash
pkill -f KeepMouseMove.py
```

## Exécutable autonome

Pour obtenir un binaire qui se lance sans Python :

```bash
./build.sh
```

Le script installe PyInstaller dans un environnement virtuel local
(`.build-venv`, il faut le paquet `python3-venv` et un accès à Internet), puis
crée `dist/KeepMouseMove` (environ 8 Mo).

```bash
./dist/KeepMouseMove
```

Pour pouvoir taper `KeepMouseMove` depuis n'importe où :

```bash
cp dist/KeepMouseMove ~/.local/bin/
```

Le binaire vaut pour Linux x86-64 avec une session X11, sur un système au
moins aussi récent que celui où il a été construit. Les réglages étant des
constantes du script, il faut relancer `./build.sh` après les avoir modifiés.

## Réglages

Les réglages sont des constantes en haut de `KeepMouseMove.py` :

| Constante   | Valeur par défaut | Rôle                                                        |
| ----------- | ----------------- | ----------------------------------------------------------- |
| `SPEED`     | `(500, 1100)`     | Vitesse moyenne d'un trajet, en px/s (tirée dans l'intervalle) |
| `PAUSE`     | `(0.05, 0.4)`     | Pause entre deux trajets, en secondes                       |
| `MARGIN`    | `40`              | Distance minimale entre une destination et le bord de l'écran |
| `EDGE`      | `5`               | Distance que la trajectoire garde avec les bords (coins actifs) |
| `USER_IDLE` | `3.0`             | Secondes d'immobilité avant que le programme reprenne la main |
| `HZ`        | `100`             | Nombre de positions envoyées par seconde                    |

## Limites

- X11 uniquement : sous Wayland, le programme s'arrête avec un message.
- Seule la souris est surveillée : elle continue de bouger pendant que vous
  tapez au clavier.
- Le programme ne clique jamais, mais le survol peut déclencher des infobulles
  ou des menus qui s'ouvrent au passage de la souris.
