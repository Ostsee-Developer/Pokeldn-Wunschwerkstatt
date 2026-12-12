from pokeldn.plugins import Field, Tool
from dataclasses import replace


def section(flag, title, group, help_text):
    return Field(flag, title, kind="choice", default="standard", group=group,
                 choices=(("standard", "Standard · geschlossen"), ("custom", "Eigene Werte · öffnen")),
                 help=help_text)


def detail(field, group, selector):
    return replace(field, group=group, hidden=False, when=(selector, "custom"))


def register(api):
    tool = Tool(
        "swsh-pokeplace-wishes", "PokéPlace · Wunschwerkstatt", "workshop.py",
        "Wähle deine Wunsch-Pokémon. Raphael prüft jedes Ergebnis, bevor es in deine Sammlung kommt.",
        ("Kein ESP32 nötig. Für Direkttausch müssen Smartphone und Switch im selben LAN sein.",
         "Wünsche einstellen und Start drücken. Bei Direkttausch: Auf der Switch LAN-Modus aktivieren und Link-Tausch starten."),
        radio=False,
        fixed=("--ot", "{ot}", "--tid", "{tid}", "--sid", "{sid}",
               "--language", "{language}", "--gender", "{gender}"),
        fields=(
            Field("--species", "Pokédex · Pokémon suchen", default="Lucario", required=True,
                  help="Name, Namensfragment oder nationale Pokédex-Nummer. Bis zu 6, durch Kommas getrennt. Treffer werden nach Start zur Auswahl angezeigt."),
            Field("--catalog-mode", "Auswahlmodus", kind="choice", default="search", choices=(
                ("search", "Pokédex · Suche und Auswahl"), ("exact", "Experte · Nur exakte Namen / IDs")),
                help="Exakte Treffer werden direkt übernommen. Namensfragmente öffnen einen Auswahldialog, bevor Pokémon erzeugt werden."),
            Field("--level", "Level", kind="number", default="100", bounds=(1,100)),
            Field("--role", "Spielstil", kind="choice", default="balanced", choices=(
                ("auto", "Natürlich · PKHeX entscheidet"), ("balanced", "Allrounder · ausgeglichen"),
                ("physical", "Nahkämpfer · Angriff"), ("special", "Magier · Spezial-Angriff"),
                ("tank", "Beschützer · Verteidigung"), ("wall", "Wächter · Spezial-Verteidigung"))),
            Field("--shiny", "Schillernd", kind="switch", default=False),
            Field("--nickname", "Spitzname (ein Pokémon)", default=""),
            Field("--item", "Item-Shop · Item suchen", default="", help="Name, Namensfragment oder Item-ID. Leer lassen für kein Wunsch-Item; die Suche nutzt nur tragbare Items."),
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
        ))

    fields = {f.flag: f for f in tool.fields}
    def grouped(names, group):
        return tuple(replace(fields["--" + n], group=group) for n in names)
    def details(names, group, selector):
        return tuple(detail(fields["--" + n], group, selector) for n in names)
    basics = grouped(("catalog-mode", "species", "count", "level", "nickname", "shiny", "item"), "1 · Wunsch-Pokémon")
    stats = grouped(("role", "perfect"), "2 · Spielstil und Werte") + (
        section("--stats-mode", "Werte im Detail", "2 · Spielstil und Werte", "Standard verwendet Spielstil und perfekte DV. Eigene Werte öffnen, um diese zu überschreiben."),
    ) + details(("nature", "evs", "ivs"), "2 · Spielstil und Werte", "--stats-mode")
    extra = grouped(("gmax",), "3 · Attacken und Extras") + (
        section("--extras-mode", "Weitere Wünsche", "3 · Attacken und Extras", "Standard: automatische Attacken, Fähigkeit, Form und Ball; Freundschaft 255, Dynamax 10, Herkunft Schwert."),
    ) + details(("ability", "form", "moves", "friendship", "dynamax", "ball", "version"), "3 · Attacken und Extras", "--extras-mode")
    tg = "4 · Trainer-Einstellungen"
    cond = {"group": tg, "when": ("--trainer-mode", "custom")}
    trainer = (
        Field("--trainer-mode", "Originaltrainer", kind="choice", default="settings", group=tg,
              choices=(("settings", "Aus Pokeldn übernehmen"), ("custom", "Eigenen Trainer eingeben · öffnen")),
              help="Eigene Angaben gelten nur für die erzeugten Pokémon, nicht für Pokeldns globale Einstellungen oder den LAN-Host. In Pokeldn Settings → Your trainer → Find mine kannst du deine Spielstandsdaten übernehmen."),
        Field("--custom-ot", "Trainername (OT)", **cond),
        Field("--custom-tid", "Trainer-ID (6 Stellen)", kind="number", bounds=(0,999999), **cond),
        Field("--custom-sid", "Secret-ID (bis 4 Stellen)", kind="number", bounds=(0,4294), **cond),
        Field("--custom-gender", "Trainergeschlecht", kind="choice", default="0", choices=(("0","Männlich"),("1","Weiblich")), **cond),
        Field("--custom-language", "Pokémon-Sprache", kind="choice", default="5", choices=(("1","Japanisch"),("2","Englisch"),("3","Französisch"),("4","Italienisch"),("5","Deutsch"),("7","Spanisch"),("8","Koreanisch"),("9","Chinesisch (vereinfacht)"),("10","Chinesisch (traditionell)")), **cond),
    )
    finish = grouped(("trade", "bank"), "5 · Speichern und Tauschen")
    api.add_tool("swsh", replace(tool, fields=basics + stats + extra + trainer + finish))
