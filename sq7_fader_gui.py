#!/usr/bin/env python3
"""
Interface graphique pour contrôler les faders SQ7 depuis l’ordinateur.

Chaque fader est affiché avec son nom (noms et ID NRPN définis en dur dans sq7_faders).
Connexion SQ7 en USB requise pour le MIDI.

Lancer: python sq7_fader_gui.py [--port "SQ"] [--faders 32]
"""

import argparse
import sys
import tkinter as tk
from tkinter import ttk, messagebox

from sq7_faders import (
    SQ_MIDI_CHANNEL,
    get_fader_list,
    list_ports,
    open_output,
    resolve_port,
    send_nrpn,
)


def percent_to_14bit(p: float) -> int:
    """Convert 0–100% to 14-bit NRPN value (0–16383)."""
    return max(0, min(16383, int(p / 100.0 * 16383)))


def run_gui(port_name: str, num_faders: int = 32) -> None:
    try:
        out = open_output(port_name)
    except OSError as e:
        root = tk.Tk()
        root.withdraw()
        list_ports()
        messagebox.showerror("Erreur MIDI", f"Impossible d'ouvrir le port '{port_name}'.\n\n{e}")
        sys.exit(1)

    labels_params = get_fader_list(num_faders=num_faders)

    root = tk.Tk()
    root.title(f"SQ7 Faders — {port_name}")
    root.minsize(400, 320)

    main = ttk.Frame(root, padding=8)
    main.pack(fill=tk.BOTH, expand=True)

    ttk.Label(main, text=f"Faders SQ7 — {len(labels_params)} canaux", font=("", 12, "bold")).pack(anchor=tk.W)

    # Cadre scrollable pour les faders
    canvas = tk.Canvas(main, highlightthickness=0)
    scrollbar = ttk.Scrollbar(main, orient=tk.HORIZONTAL, command=canvas.xview)
    scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
    canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    canvas.configure(xscrollcommand=scrollbar.set)

    inner = ttk.Frame(canvas)
    canvas_window = canvas.create_window((0, 0), window=inner, anchor=tk.NW)

    def _on_frame_configure(_=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def _on_canvas_configure(_=None):
        canvas.itemconfigure(canvas_window, width=canvas.winfo_width())

    inner.bind("<Configure>", _on_frame_configure)
    canvas.bind("<Configure>", _on_canvas_configure)

    fader_height = 220
    fader_width = 52
    sliders: list[tk.Scale] = []

    for i, (label, param) in enumerate(labels_params):
        col = ttk.Frame(inner, padding=2)
        col.grid(row=0, column=i, padx=1, sticky=tk.NSEW)
        ttk.Label(col, text=label[:10], font=("", 8), anchor=tk.CENTER).pack(fill=tk.X)
        scale = tk.Scale(
            col,
            from_=100,
            to=0,
            resolution=1,
            length=fader_height,
            width=14,
            orient=tk.VERTICAL,
            showvalue=1,
            command=lambda v, p=param: send_nrpn(out, SQ_MIDI_CHANNEL, p, percent_to_14bit(float(v))),
        )
        scale.set(0)  # -inf au démarrage
        scale.pack(padx=2, pady=2)
        sliders.append(scale)

    root.protocol("WM_DELETE_WINDOW", lambda: (out.close(), root.destroy()))
    root.mainloop()
    try:
        out.close()
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser(description="Interface faders SQ7 (noms et ID en dur dans le code).")
    ap.add_argument("--port", "-p", default=None, help="Port MIDI (défaut: auto SQ).")
    ap.add_argument("--faders", "-n", type=int, default=32, help="Nombre de faders (défaut 32).")
    args = ap.parse_args()

    port_name = resolve_port(args.port)
    num_faders = max(1, min(32, args.faders))
    run_gui(port_name, num_faders=num_faders)


if __name__ == "__main__":
    main()
