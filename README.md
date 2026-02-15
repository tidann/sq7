# SQ7 – Contrôle des faders depuis l’ordinateur

Contrôle des faders motorisés Allen & Heath SQ7 depuis un Mac (USB MIDI), avec une **interface graphique** où chaque fader est affiché avec le **nom du canal**. Les noms et ID NRPN des faders sont définis en dur dans le code (aucune dépendance à la clé USB du SQ7).

Référence : [SQ MIDI Protocol Issue 5](SQ-MIDI-Protocol-Issue5.pdf).

## Installation

1. Brancher le SQ7 au Mac en **USB-B** (le SQ7 apparaît comme périphérique MIDI).
2. Créer un venv et installer les dépendances :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

**Lancer l’interface graphique :**

```bash
python sq7_fader_gui.py
```

Options :

- `--port "SQ"` — Port MIDI (défaut : auto-détection du SQ).
- `--faders 32` — Nombre de faders affichés (défaut 32).

**Noms et ID des faders :**  
Tout est défini dans **`sq7_faders.py`** : **`FADER_ORDER`** (liste ordonnée `(nom, id_nrpn)`) et **`FADER_NAME_TO_NRPN`** (dictionnaire nom → ID). Vous pouvez les modifier pour adapter à votre show.

**Lister les ports MIDI :**

```bash
python -c "from sq7_faders import list_ports; list_ports()"
```

## Fichiers

- **`sq7_fader_gui.py`** — Interface graphique (tkinter) : un slider par fader, envoi NRPN au SQ7.
- **`sq7_faders.py`** — Module commun : ports MIDI, envoi NRPN, dictionnaire et liste des faders (noms et ID NRPN en dur).
- **`requirements.txt`** — mido, python-rtmidi.
