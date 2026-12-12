# PokéPlace – Wunschwerkstatt

Deine Pokémon. Deine kleine Welt.

PokéPlace ist ein lokales Plugin für [Pokeldn](https://github.com/Decryptu/pokeldn), das die Erstellung von Wunsch-Pokémon für Pokémon Schwert und Schild vereinfacht.

**Version 0.1.0 – ursprüngliche Testversion**

## Funktionen

- Bis zu sechs Pokémon pro Durchlauf, mit Level, Spitzname, Wunsch-Item und Shiny-Option.
- Spielstil-Vorlagen für FP, perfekte DV und erweiterte Werteinstellungen.
- Trainerdaten aus Pokeldn, optionale Gigadynamax-Einstellungen.
- Pokémon-Erstellung und separate Legalitätsprüfung über den integrierten PKHeX-Dienst.
- Lokale PK8-Sammlung, optionaler Bankimport; kein automatischer Tausch.

## Installation

Pokeldn mit Plugin-API 1.8 oder höher und integriertem PKHeX wird benötigt. Trainerdaten für Schwert/Schild in Pokeldn konfigurieren. Ein ZIP-Archiv mit `plugin.toml`, `plugin.py`, `workshop.py` und `README.md` direkt im Archivstamm als `.pokeplugin` speichern. In Pokeldn unter Plugins → Add a plugin importieren, Sicherheitsdialog lesen und aktivieren. Dann Games → Sword & Shield → PokéPlace · Wunschwerkstatt.

## Bekannte Einschränkungen

Dieser historische Initialstand ist absichtlich unverändert: Der Android-Start scheitert an der fehlenden `build_parser()`-Schnittstelle. Zusätzlich kann die Panel-API unter Android durch Pokeldns Guardrails blockiert werden. Die Korrekturen folgen als separate PRs. Nicht als stabile Version verwenden.

Englische Namen oder IDs werden aus dem Spielkatalog geprüft; die deutsche Aliasliste ist unvollständig. Die gleiche Konfiguration gilt für die gesamte Serie. Die Pokémon-Erstellung verwendet SERVICE.make und SERVICE.check. Nur positiv geprüfte Ergebnisse werden in die Plugin-Sammlung kopiert; der Host kann bereits vorher interne Dateien ablegen.

Keine eigenen Netzwerkverbindungen, kein Zugriff auf Konsolenschlüssel, keine Umgehung der Guardrails. Unsigned development build; kein vollständiger Android- oder PKHeX-Test für diesen Stand.

## Entwicklung

Versionsnummer: [VERSION.md](VERSION.md). Änderungen und bekannte Fehler: [CHANGELOG.md](CHANGELOG.md). Weitere Änderungen werden über Pull Requests eingespielt.

Inoffizielles Fanprojekt, nicht mit Nintendo, Game Freak oder The Pokémon Company verbunden.
