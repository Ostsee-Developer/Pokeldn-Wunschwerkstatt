from pokeldn.plugins import Field, Tool
from dataclasses import replace
import json
from pathlib import Path

# Small offline starter catalog. Full game catalogs are loaded explicitly by
# the refresh tool, never by starting PKHeX during plugin registration.
SEED_SPECIES = [
  {
    "id": 93,
    "name": "Alpollo"
  },
  {
    "id": 134,
    "name": "Aquana"
  },
  {
    "id": 3,
    "name": "Bisaflor"
  },
  {
    "id": 135,
    "name": "Blitza"
  },
  {
    "id": 373,
    "name": "Brutalanda"
  },
  {
    "id": 891,
    "name": "Dakuma"
  },
  {
    "id": 248,
    "name": "Despotar"
  },
  {
    "id": 149,
    "name": "Dragoran"
  },
  {
    "id": 890,
    "name": "Endynalos"
  },
  {
    "id": 133,
    "name": "Evoli"
  },
  {
    "id": 700,
    "name": "Feelinara"
  },
  {
    "id": 136,
    "name": "Flamara"
  },
  {
    "id": 470,
    "name": "Folipurba"
  },
  {
    "id": 130,
    "name": "Garados"
  },
  {
    "id": 94,
    "name": "Gengar"
  },
  {
    "id": 471,
    "name": "Glaziola"
  },
  {
    "id": 6,
    "name": "Glurak"
  },
  {
    "id": 812,
    "name": "Gortrom"
  },
  {
    "id": 818,
    "name": "Intelleon"
  },
  {
    "id": 129,
    "name": "Karpador"
  },
  {
    "id": 887,
    "name": "Katapuldra"
  },
  {
    "id": 445,
    "name": "Knakrack"
  },
  {
    "id": 815,
    "name": "Liberlo"
  },
  {
    "id": 448,
    "name": "Lucario"
  },
  {
    "id": 376,
    "name": "Metagross"
  },
  {
    "id": 150,
    "name": "Mewtu"
  },
  {
    "id": 197,
    "name": "Nachtara"
  },
  {
    "id": 92,
    "name": "Nebulak"
  },
  {
    "id": 25,
    "name": "Pikachu"
  },
  {
    "id": 196,
    "name": "Psiana"
  },
  {
    "id": 819,
    "name": "Raffel"
  },
  {
    "id": 384,
    "name": "Rayquaza"
  },
  {
    "id": 143,
    "name": "Relaxo"
  },
  {
    "id": 447,
    "name": "Riolu"
  },
  {
    "id": 479,
    "name": "Rotom"
  },
  {
    "id": 7,
    "name": "Schiggy"
  },
  {
    "id": 598,
    "name": "Tentantel"
  },
  {
    "id": 468,
    "name": "Togekiss"
  },
  {
    "id": 9,
    "name": "Turtok"
  },
  {
    "id": 892,
    "name": "Wulaosu"
  },
  {
    "id": 888,
    "name": "Zacian"
  },
  {
    "id": 889,
    "name": "Zamazenta"
  }
]
SEED_ITEMS = [
  {
    "id": 540,
    "name": "Beulenhelm"
  },
  {
    "id": 268,
    "name": "Expertengurt"
  },
  {
    "id": 275,
    "name": "Fokusgurt"
  },
  {
    "id": 236,
    "name": "Kugelblitz"
  },
  {
    "id": 270,
    "name": "Leben-Orb"
  },
  {
    "id": 1,
    "name": "Meisterball"
  },
  {
    "id": 640,
    "name": "Offensivweste"
  },
  {
    "id": 1104,
    "name": "Rostiger Schild"
  },
  {
    "id": 1103,
    "name": "Rostiges Schwert"
  },
  {
    "id": 214,
    "name": "Schlohkraut"
  },
  {
    "id": 50,
    "name": "Sonderbonbon"
  },
  {
    "id": 158,
    "name": "Tsitrubeere"
  },
  {
    "id": 234,
    "name": "Überreste"
  }
]


def catalog_choices(rows):
    by_id = {}
    if not isinstance(rows, list) or not rows or len(rows) > 5000:
        raise ValueError("Invalid catalog")
    for row in rows:
        ident, name = row["id"], row["name"]
        if type(ident) is not int or not 1 <= ident <= 65535:
            raise ValueError("Invalid catalog ID")
        if not isinstance(name, str) or not name.strip() or len(name) > 160 or any(ord(c) < 32 for c in name):
            raise ValueError("Invalid catalog name")
        by_id.setdefault(ident, name)
    return tuple((str(ident), f"{name} · #{ident}")
                 for ident, name in sorted(by_id.items(), key=lambda entry: (entry[1].casefold(), entry[0])))


def load_choices(api):
    try:
        path = Path(api.data) / "catalog-swsh-v1.json"
        if path.stat().st_size > 2_000_000:
            raise ValueError("Catalog too large")
        cache = json.loads(path.read_text(encoding="utf-8"))
        if cache["schema"] != 1 or cache["game"] != "swsh":
            raise ValueError("Invalid catalog version")
        return catalog_choices(cache["species"]), catalog_choices(cache["items"])
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return catalog_choices(SEED_SPECIES), catalog_choices(SEED_ITEMS)


def section(flag, title, group, help_text):
    return Field(flag, title, kind="choice", default="standard", group=group,
                 choices=(("standard", "Standard · geschlossen"), ("custom", "Eigene Werte · öffnen")),
                 help=help_text)


def detail(field, group, selector):
    return replace(field, group=group, hidden=False, when=(selector, "custom"))


def register(api):
    species_choices, item_choices = load_choices(api)
    tool = Tool(
        "swsh-pokeplace-wishes", "PokéPlace · Wunschwerkstatt", "workshop.py",
        "Wähle deine Wunsch-Pokémon. Raphael prüft jedes Ergebnis, bevor es in deine Sammlung kommt.",
        ("Kein ESP32 nötig. Für Direkttausch müssen Smartphone und Switch im selben LAN sein.",
         "Wünsche einstellen und Start drücken. Bei Direkttausch: Auf der Switch LAN-Modus aktivieren und Link-Tausch starten."),
        radio=False,
        fixed=("--ot", "{ot}", "--tid", "{tid}", "--sid", "{sid}",
               "--language", "{language}", "--gender", "{gender}"),
        fields=(
            Field("--input-mode", "Eingabe", kind="choice", default="list", choices=(
                ("list", "Pokédex und Item-Liste"), ("manual", "Experte · manuell / mehrere Pokémon"))),
            Field("--species-choice", "Pokédex · Pokémon auswählen", kind="choice", choices=species_choices,
                  default="448" if any(v == "448" for v, _ in species_choices) else species_choices[0][0],
                  when=("--input-mode", "list"), help="Pokémon direkt auswählen. Für die vollständigen Listen einmal Katalog aktualisieren starten und Pokeldn neu öffnen."),
            Field("--species", "Pokémon (manuell)", default="Lucario",
                  when=("--input-mode", "manual"), help="Name oder ID; bis zu 6 durch Kommas getrennt."),
            Field("--catalog-mode", "Manuelle Suche", kind="choice", default="exact", choices=(
                ("search", "Namensfragmente nach Start auswählen"), ("exact", "Nur exakte Namen / IDs")),
                when=("--input-mode", "manual")),
            Field("--level", "Level", kind="number", default="100", bounds=(1,100)),
            Field("--role", "Spielstil", kind="choice", default="balanced", choices=(
                ("auto", "Natürlich · PKHeX entscheidet"), ("balanced", "Allrounder · ausgeglichen"),
                ("physical", "Nahkämpfer · Angriff"), ("special", "Magier · Spezial-Angriff"),
                ("tank", "Beschützer · Verteidigung"), ("wall", "Wächter · Spezial-Verteidigung"))),
            Field("--shiny", "Schillernd", kind="switch", default=False),
            Field("--nickname", "Spitzname (ein Pokémon)", default=""),
            Field("--item-choice", "Item-Shop · Item auswählen", kind="choice", default="none",
                  choices=(("none", "Kein Wunsch-Item"),) + item_choices, when=("--input-mode", "list")),
            Field("--item", "Item (manuell)", default="", when=("--input-mode", "manual"), help="Name oder ID; leer für kein Wunsch-Item."),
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
    basics = grouped(("input-mode", "species-choice", "species", "catalog-mode", "count", "level", "nickname", "shiny", "item-choice", "item"), "1 · Wunsch-Pokémon")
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
    api.add_tool("swsh", Tool(
        "swsh-pokeplace-catalog", "PokéPlace · Katalog aktualisieren", "workshop.py",
        "Lädt die vollständigen Pokémon- und tragbaren Item-Listen aus dem lokalen PKHeX-Katalog.",
        ("Start drücken. Danach Pokeldn vollständig schließen und neu öffnen.",
         "Kein Pokémon wird erstellt, kein Tausch gestartet."),
        radio=False, fields=(),
        fixed=("--refresh-catalog", "--ot", "Catalog", "--tid", "0", "--sid", "0",
               "--language", "5", "--gender", "0"),
    ))
