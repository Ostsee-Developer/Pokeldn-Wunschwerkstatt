from pokeldn.plugins import Field, Tool


def register(api):
    api.add_tool("swsh", Tool(
        "swsh-pokeplace-wishes", "PokéPlace · Wunschwerkstatt", "workshop.py",
        "Wähle deine Wunsch-Pokémon. Raphael prüft jedes Ergebnis, bevor es in deine Sammlung kommt.",
        ("Kein ESP32 nötig. Für Direkttausch müssen Smartphone und Switch im selben LAN sein.",
         "Wünsche einstellen und Start drücken. Bei Direkttausch: Auf der Switch LAN-Modus aktivieren und Link-Tausch starten."),
        radio=False,
        fixed=("--ot", "{ot}", "--tid", "{tid}", "--sid", "{sid}",
               "--language", "{language}", "--gender", "{gender}"),
        fields=(
            Field("--species", "Wunsch-Pokémon", default="Lucario", required=True,
                  help="Name (Englisch oder bekannte deutsche Namen) oder nationale Pokédex-Nummer. Bis zu 6, durch Kommas getrennt."),
            Field("--level", "Level", kind="number", default="100", bounds=(1,100)),
            Field("--role", "Spielstil", kind="choice", default="balanced", choices=(
                ("auto", "Natürlich · PKHeX entscheidet"), ("balanced", "Allrounder · ausgeglichen"),
                ("physical", "Nahkämpfer · Angriff"), ("special", "Magier · Spezial-Angriff"),
                ("tank", "Beschützer · Verteidigung"), ("wall", "Wächter · Spezial-Verteidigung"))),
            Field("--shiny", "Schillernd", kind="switch", default=False),
            Field("--nickname", "Spitzname (ein Pokémon)", default=""),
            Field("--item", "Wunsch-Item", default="", help="Englischer Name, gängiger deutscher Name oder Item-ID."),
            Field("--count", "Anzahl je Pokémon", kind="number", default="1", bounds=(1,6)),
            Field("--perfect", "Perfekte DV (6 × 31)", kind="switch", default=True),
            Field("--gmax", "Gigadynamax wünschen", kind="switch", default=False),
            Field("--trade", "Direkt tauschen (LAN)", kind="switch", default=True, help="Startet nach erfolgreicher Prüfung aller Wünsche den lokalen Tauschserver. Auf der Switch jeden Tausch bestätigen."),
            Field("--bank", "Zusätzlich in Pokémon-Bank speichern (optional)", kind="switch", default=False, help="Falls Pokeldn den Import verweigert, bleibt die PK8 in der PokePlace-Sammlung."),
            Field("--nature", "Wesen", kind="choice", hidden=True, default="auto", choices=(
                ("auto", "Automatisch"), ("0", "Robust"), ("1", "Solo"), ("2", "Mutig"), ("3", "Hart"), ("4", "Frech"),
                ("5", "Kühn"), ("6", "Sanft"), ("7", "Locker"), ("8", "Pfiffig"), ("9", "Lasch"),
                ("10", "Scheu"), ("11", "Hastig"), ("12", "Ernst"), ("13", "Froh"), ("14", "Naiv"),
                ("15", "Mäßig"), ("16", "Mild"), ("17", "Ruhig"), ("18", "Zaghaft"), ("19", "Hitzig"),
                ("20", "Still"), ("21", "Zart"), ("22", "Forsch"), ("23", "Sacht"), ("24", "Kauzig"))),
            Field("--ability", "Fähigkeits-ID (optional)", kind="number", hidden=True, default=""),
            Field("--form", "Form-ID (optional)", kind="number", hidden=True, default=""),
            Field("--moves", "Attacken (bis zu vier)", hidden=True, default="", help="Englische Namen oder Attacken-IDs, durch Kommas getrennt."),
            Field("--evs", "FP: KP/Ang/Vert/SpAng/SpVert/Init", hidden=True, default="", help="Sechs Zahlen mit / trennen; max. 252 je Wert, 510 gesamt."),
            Field("--ivs", "DV: KP/Ang/Vert/SpAng/SpVert/Init", hidden=True, default="", help="Sechs Zahlen von 0 bis 31, mit / trennen. Überschreibt perfekte DV."),
            Field("--friendship", "Freundschaft", kind="number", hidden=True, default="255", bounds=(0,255)),
            Field("--dynamax", "Dynamax-Level", kind="number", hidden=True, default="10", bounds=(0,10)),
            Field("--ball", "Ball-ID (optional)", kind="number", hidden=True, default=""),
            Field("--version", "Bevorzugte Herkunft", kind="choice", hidden=True, default="SW", choices=(("SW","Schwert"),("SH","Schild"),("auto","Automatisch"))),
        )))
