# PokéPlace – Wunschwerkstatt

Deine Pokémon. Deine kleine Welt.

PokéPlace ist ein lokales Plugin für [Pokeldn](https://github.com/Decryptu/pokeldn), das die Erstellung von Wunsch-Pokémon für Pokémon Schwert und Schild vereinfacht.

**Version 0.4.1 – Echte Auswahllisten**

## Funktionen

- Bis zu sechs Pokémon pro Durchlauf, mit Level, Spitzname, Wunsch-Item und Shiny-Option.
- Spielstil-Vorlagen für FP, perfekte DV und erweiterte Werteinstellungen.
- Trainerdaten aus Pokeldn, optionale Gigadynamax-Einstellungen.
- Pokémon-Erstellung und separate Legalitätsprüfung über den integrierten PKHeX-Dienst.
- Lokale PK8-Sammlung, optionaler Bankimport und Direkttausch über LAN.

## Pokédex und Item-Shop

Standardmäßig gibt es zwei native Dropdowns direkt in der Wunschwerkstatt. Eine kleine deutsche Startauswahl ist sofort verfügbar. Für die vollständigen Schwert/Schild-Kataloge einmal das separate Werkzeug **PokéPlace · Katalog aktualisieren** starten. Danach Pokeldn vollständig schließen und neu öffnen. Die Kataloge werden ausschließlich aus dem lokalen PKHeX-Dienst gelesen, im eigenen Plugin-Datenordner gespeichert und bei der Registrierung geladen. Kein Pokémon wird beim Aktualisieren erzeugt oder getauscht.

Der Expertenmodus „manuell / mehrere Pokémon“ behält die Eingabe per Name, ID und optionaler Namensfragment-Suche nach Start. In der Standardliste sind ausgeblendete Freitextwerte wirkungslos. Alle gewählten IDs werden bei der Erstellung erneut gegen den aktuellen Spielkatalog geprüft. Ein leeres Item bzw. „Kein Wunsch-Item“ wünscht kein Item.

Native Dropdowns sind keine garantierten Live-Suchfelder und haben keine Sprites. Der vollständige Katalog enthält PKHeX-Namen; die enthaltenen deutschen Aliasse ergänzen diese, sind aber nicht vollständig. Falls die Katalogdatei fehlt oder beschädigt ist, wird die Startauswahl geladen.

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
