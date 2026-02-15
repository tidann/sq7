"""
Allen & Heath SQ7 – MIDI NRPN fader control (SQ MIDI Protocol Issue 5).

Contrôle des faders physiques via NRPN sur le canal 1 (CC 99, 98, 6, 38).
Utilisé par l’interface graphique sq7_fader_gui.py.
Aucune dépendance aux fichiers USB : noms et ID sont en dur ci‑dessous.
"""

import sys

try:
    import mido
except ImportError:
    mido = None  # type: ignore

# Canal MIDI SQ (mix, niveaux NRPN) = canal utilisateur 1
SQ_MIDI_CHANNEL = 0  # 0-based

# Liste ordonnée (nom d’affichage, ID NRPN) pour les 32 faders — hardcodé (show Broadway).
# ID = param NRPN (MSB*128+LSB) ; 8204–8215, 8216–8227, 10113–10120.
FADER_ORDER: list[tuple[str, int]] = [
    ("DrmKck", 8204),
    ("DrmSnr", 8205),
    ("Basse", 8206),
    ("Timb1", 8207),
    ("Timb2", 8208),
    ("Glock", 8209),
    ("Vibra", 8210),
    ("Fader 8", 8211),
    ("Fader 9", 8212),
    ("DrmOH1", 8213),
    ("DrmPad", 8214),
    ("DrmOH2", 8215),
    ("Chapel", 8216),
    ("Fader 14", 8217),
    ("Lapin", 8218),
    ("Alice", 8219),
    ("Chat", 8220),
    ("MST6", 8221),
    ("MST7", 8222),
    ("MSTV8", 8223),
    ("MST9", 8224),
    ("MST10", 8225),
    ("MSTV6", 8226),
    ("MST11", 8227),
    ("Choeur", 10113),
    ("Fader 26", 10114),
    ("Nord", 10115),
    ("Cello", 10116),
    ("Alto", 10117),
    ("Violo1", 10118),
    ("Violo2", 10119),
    ("Violo3", 10120),
]

# Dictionnaire nom → ID NRPN (accès direct par nom de fader).
FADER_NAME_TO_NRPN: dict[str, int] = dict(FADER_ORDER)


def get_fader_list(num_faders: int = 32) -> list[tuple[str, int]]:
    """Retourne [(label, nrpn_id), ...] pour l’interface graphique (ordre d’affichage)."""
    return FADER_ORDER[: min(num_faders, len(FADER_ORDER))]


def require_mido() -> None:
    if mido is None:
        print("Install mido and python-rtmidi: pip install mido python-rtmidi")
        sys.exit(1)


def list_ports() -> None:
    require_mido()
    names = mido.get_output_names()
    if not names:
        print("Aucun port MIDI de sortie. Branchez le SQ7 en USB.")
        return
    print("Ports MIDI de sortie :")
    for i, name in enumerate(names):
        print(f"  [{i}] {name}")


def resolve_port(port_name: str | None) -> str:
    """Retourne le nom du port à utiliser. Auto-détection SQ si port_name est None."""
    require_mido()
    names = mido.get_output_names()
    if not names:
        print("Aucun port MIDI. Branchez le SQ7 et réessayez.")
        sys.exit(1)
    if not port_name:
        for name in names:
            if "SQ" in name.upper() or "Allen" in name or "Heath" in name:
                return name
        return names[0]
    match = next((n for n in names if port_name.upper() in n.upper()), None)
    return match if match else port_name


def open_output(port_name: str):
    """Ouvre le port MIDI de sortie. Lève OSError en cas d’échec."""
    require_mido()
    return mido.open_output(port_name)


def send_nrpn(
    out,
    channel_0based: int,
    param_14bit: int,
    value_14bit: int,
    verbose: bool = False,
) -> None:
    """Envoie un message NRPN. param_14bit = MSB*128+LSB, value_14bit = 0–16383."""
    param_14bit = max(0, min(16383, param_14bit))
    value_14bit = max(0, min(16383, value_14bit))
    msb = (param_14bit >> 7) & 0x7F
    lsb = param_14bit & 0x7F
    vc = (value_14bit >> 7) & 0x7F
    vf = value_14bit & 0x7F
    for (cc, val) in [(99, msb), (98, lsb), (6, vc), (38, vf)]:
        msg = mido.Message("control_change", channel=channel_0based, control=cc, value=val)
        if verbose:
            print(f"  NRPN CC ch={channel_0based + 1} cc={cc} value={val}  ({msg.hex()})")
        out.send(msg)
