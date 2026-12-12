# PokéPlace – Wunschwerkstatt

Deine Pokémon. Deine kleine Welt.

PokéPlace ist ein lokales Plugin für [Pokeldn](https://github.com/Decryptu/pokeldn), das die Erstellung von Wunsch-Pokémon für Pokémon Schwert und Schild vereinfacht.

**Version 0.1.2 – Android-Hotfix**

## Funktionen

- Bis zu sechs Pokémon pro Durchlauf, mit Level, Spitzname, Wunsch-Item und Shiny-Option.
- Spielstil-Vorlagen für FP, perfekte DV und erweiterte Werteinstellungen.
- Trainerdaten aus Pokeldn, optionale Gigadynamax-Einstellungen.
- Pokémon-Erstellung und separate Legalitätsprüfung über den integrierten PKHeX-Dienst.
- Lokale PK8-Sammlung, optionaler Bankimport; kein automatischer Tausch.

## Installation

Pokeldn mit Plugin-API 1.8 oder höher und integriertem PKHeX wird benötigt. Trainerdaten für Schwert/Schild in Pokeldn konfigurieren. Ein ZIP-Archiv mit `plugin.toml`, `plugin.py`, `workshop.py` und `README.md` direkt im Archivstamm als `.pokeplugin` speichern. In Pokeldn unter Plugins → Add a plugin importieren, Sicherheitsdialog lesen und aktivieren. Dann Games → Sword & Shield → PokéPlace · Wunschwerkstatt.

## Bekannte Einschränkungen

Die Parser-Schnittstelle wurde korrigiert; Statuskarten werden durch Logausgaben ersetzt. Der optionale Bankimport kann weiterhin verweigert werden, die PK8 bleibt dann erhalten. Die erfolgreiche Pokémon-Prüfung wurde auf Android vom Nutzer bestätigt.

Englische Namen oder IDs werden aus dem Spielkatalog geprüft; die deutsche Aliasliste ist unvollständig. Die gleiche Konfiguration gilt für die gesamte Serie. Die Pokémon-Erstellung verwendet SERVICE.make und SERVICE.check. Nur positiv geprüfte Ergebnisse werden in die Plugin-Sammlung kopiert; der Host kann bereits vorher interne Dateien ablegen.

Keine eigenen Netzwerkverbindungen, kein Zugriff auf Konsolenschlüssel, keine Umgehung der Guardrails. Unsignierte Testversion; kein vollständiger automatisierter Android- oder PKHeX-Integrationstest.

## Entwicklung

Versionsnummer: [VERSION.md](VERSION.md). Änderungen und bekannte Fehler: [CHANGELOG.md](CHANGELOG.md). Weitere Änderungen werden über Pull Requests eingespielt.

Inoffizielles Fanprojekt, nicht mit Nintendo, Game Freak oder The Pokémon Company verbunden.
