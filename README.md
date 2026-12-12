# PokéPlace – Wunschwerkstatt

Deine Pokémon. Deine kleine Welt.

PokéPlace ist ein lokales Plugin für [Pokeldn](https://github.com/Decryptu/pokeldn), das die Erstellung von Wunsch-Pokémon für Pokémon Schwert und Schild vereinfacht.

**Version 0.4.0 – Pokédex und Item-Shop**

## Funktionen

- Bis zu sechs Pokémon pro Durchlauf, mit Level, Spitzname, Wunsch-Item und Shiny-Option.
- Spielstil-Vorlagen für FP, perfekte DV und erweiterte Werteinstellungen.
- Trainerdaten aus Pokeldn, optionale Gigadynamax-Einstellungen.
- Pokémon-Erstellung und separate Legalitätsprüfung über den integrierten PKHeX-Dienst.
- Lokale PK8-Sammlung, optionaler Bankimport und Direkttausch über LAN.

## Pokédex und Item-Shop

Gib beispielsweise `Luc`, `Evol` oder `Expert` ein und drücke Start. Exakte Namen und IDs werden direkt übernommen; bei Namensfragmenten öffnet PokéPlace eine Trefferliste mit Vor/Zurück und Abbrechen. Mehrere Pokémon können wie bisher durch Kommas getrennt werden. Alle Auswahlen müssen abgeschlossen sein, bevor die Erstellung beginnt. Der Expertenmodus verwendet nur exakte Namen oder IDs. Ein leeres Item-Feld wünscht kein Item.

Die Suchdaten kommen zur Laufzeit aus dem lokalen PKHeX-Katalog für Schwert/Schild, ohne eigene Netzwerkverbindung. Nur tragbare Items werden durchsucht. Deutsche Aliasse sind noch nicht vollständig. Die Plugin-API unterstützt keinen grafischen Live-Pokédex mit Sprites; die Suche nutzt native Dialoge nach Start. Wenn Dialoge nicht verfügbar sind, nutze exakte Namen oder IDs.

## Menüstruktur und Trainer

Fünf native Formulargruppen trennen Pokémon-Wünsche, Werte, Attacken und Extras, Trainerdaten und Speichern/Tauschen. Details öffnen sich über „Eigene Werte“. Standard setzt die betreffenden Detailwerte zurück. Beim eigenen Trainer werden die angezeigte sechsstellige TID und bis zu vierstellige SID in die internen IDs umgerechnet; Name, Geschlecht und Sprache sind individuell einstellbar. Der LAN-Host und die globalen Einstellungen bleiben unverändert. Keine echten Akkordeons in der derzeitigen API.

## Installation

Pokeldn mit Plugin-API 1.13 oder höher und integriertem PKHeX wird benötigt. Trainerdaten für Schwert/Schild in Pokeldn konfigurieren. Für den Direkttausch Smartphone und Switch in dasselbe LAN verbinden, auf der Switch LAN-Modus und Link-Tausch starten und jeden Tausch bestätigen. Alle Wünsche müssen zuvor legal sein; empfangene PK8 liegen in PokePlace/Empfangen. Der Launcher-Exitcode allein bestätigt keinen abgeschlossenen Tausch. Ein ZIP-Archiv mit `plugin.toml`, `plugin.py`, `workshop.py` und `README.md` direkt im Archivstamm als `.pokeplugin` speichern. In Pokeldn unter Plugins → Add a plugin importieren, Sicherheitsdialog lesen und aktivieren. Dann Games → Sword & Shield → PokéPlace · Wunschwerkstatt.

## Bekannte Einschränkungen

Die Parser-Schnittstelle wurde korrigiert; Statuskarten werden durch Logausgaben ersetzt. Der optionale Bankimport kann weiterhin verweigert werden, die PK8 bleibt dann erhalten. Die erfolgreiche Pokémon-Prüfung wurde auf Android vom Nutzer bestätigt.

Englische Namen oder IDs werden aus dem Spielkatalog geprüft; die deutsche Aliasliste ist unvollständig. Die gleiche Konfiguration gilt für die gesamte Serie. Die Pokémon-Erstellung verwendet SERVICE.make und SERVICE.check. Nur positiv geprüfte Ergebnisse werden in die Plugin-Sammlung kopiert; der Host kann bereits vorher interne Dateien ablegen.

Direkttausch nutzt ausschließlich den eingebauten Pokeldn-LAN-Host, kein Zugriff auf Konsolenschlüssel, keine Umgehung der Guardrails. Unsignierte Testversion; kein vollständiger automatisierter Android- oder PKHeX-Integrationstest.

## Entwicklung

Versionsnummer: [VERSION.md](VERSION.md). Änderungen und bekannte Fehler: [CHANGELOG.md](CHANGELOG.md). Weitere Änderungen werden über Pull Requests eingespielt.

Inoffizielles Fanprojekt, nicht mit Nintendo, Game Freak oder The Pokémon Company verbunden.
