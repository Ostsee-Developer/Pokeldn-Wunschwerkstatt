# Patchnotes / Changelog

## 0.4.1 – Echte Auswahllisten (2026-12-12)

### Behoben
- Pokémon und tragbare Items sind nun echte native Dropdowns (`Field(kind="choice")`) direkt im Formular.
- Sofort nutzbare kleine deutsche Startauswahl; separate Katalogaktualisierung lädt die vollständigen lokalen Schwert/Schild-Kataloge für den nächsten App-Start.
- Manuelle Mehrfachauswahl bleibt als Expertenmodus erhalten; ausgeblendete Freitextfelder werden im Listenmodus ignoriert.
- Keine PKHeX-Abfrage bei Plugin-Registrierung, keine Netzwerkabfrage, keine Änderungen an Guardrails.
- Offline-Tests für Feldtypen, Sichtbarkeitsregeln, Auswahlpriorität, Cache und Aktualisierung.

### Grenzen
- Nach Katalogaktualisierung ist ein vollständiger App-Neustart nötig.
- Keine garantierte Live-Suche im Dropdown und keine Sprites; deutsche Aliasse noch unvollständig.
- Android-Integrationstest steht aus.

## 0.4.0 – Pokédex und Item-Shop (2026-12-12)

### Hinzugefügt
- Pokédex- und Item-Shop-Suche über Namensfragmente, exakte Namen, bekannte deutsche Aliasse und IDs.
- Native Auswahldialoge mit bis zu fünf Treffern je Seite, Vor/Zurück und Abbrechen; keine automatische Wahl eines Teiltreffers.
- Auswahlmodus für die bisherige exakte Eingabe.
- Kataloge stammen aus dem integrierten PKHeX-Dienst für Schwert/Schild; der Item-Shop verwendet nur tragbare Items.
- Alle Suchentscheidungen erfolgen vor Erstellung, Speicherung oder Tausch; bei Abbruch kein Pokémon erzeugt.
- Offline-Regressionstests mit gemockter Plugin-API; PR-CI nur bei Versionsänderungen.

### Grenzen
- Kein Live-Suchfeld und keine Sprites: Die öffentliche Plugin-API bietet Textfelder und native Auswahldialoge nach Start.
- Deutsche Namensfragmente werden nur für vorhandene deutsche Aliasse oder lokalisiert gelieferte Katalognamen unterstützt.
- Android-Integration und vollständiger Konsolentausch noch offen.

## 0.3.0 – Wunschwerkstatt und Trainer (2026-12-12)

### Hinzugefügt
- Fünf native Formulargruppen mit bedingten Detailfeldern: Wunsch-Pokémon, Werte, Attacken/Extras, Trainer und Speichern/Tauschen.
- Wahl zwischen Pokeldn-Trainerdaten und eigenem Originaltrainer (Name, angezeigte TID/SID, Geschlecht, Sprache).
- Umrechnung und Validierung der angezeigten Trainer-IDs; LAN-Host behält seine eigenen Trainerdaten.
- Standardmodus setzt Detailwerte zurück; keine Änderungen an globalen Einstellungen.

### Grenzen
- Native Formularkarten statt echter Akkordeons. Vollständiger Android- und Tauschtest noch offen.

## 0.2.0 – Direkttausch (2026-12-12)

### Hinzugefügt
- Optionaler, standardmäßig aktiver Direkttausch über den offiziellen `run_launcher`-Aufruf; bis zu sechs geprüfte PK8.
- Empfangene Pokémon werden in PokePlace/Empfangen gespeichert; Host-Limit 900 Sekunden, Nachlauf 20 Sekunden.
- Tausch startet nur, wenn alle Wünsche erfolgreich geprüft und gespeichert wurden.
- Plugin-API 1.13 erforderlich.

### Teststatus
- Start des neuen Ablaufs vom Nutzer bestätigt; vollständiger Konsolentausch noch nicht bestätigt.

## 0.1.2 – Android-Hotfix (2026-12-12)

### Behoben
- Statuskarten und Dateianmerkungen durch normale Logausgaben ersetzt; Guardrails bleiben aktiv.
- Ein verweigerter optionaler Bankimport lässt die geprüfte PK8 erhalten und meldet einen Hinweis.

### Getestet
- Nutzer bestätigte die erfolgreiche Prüfung in Pokeldn. Kein vollständiger automatisierter Integrationstest.

## 0.1.1 – Parser-Hotfix (2026-12-12)

### Behoben
- Stellt die von Pokeldn erwartete `build_parser()`-Schnittstelle bereit; `parser` bleibt als Alias erhalten.

### Bekannt
- Statuskarten können weiterhin an Android-Guardrails scheitern. Historische Testversion.

## 0.1.0 – Initiale Testversion (2026-12-12)

### Hinzugefügt
- Wunschwerkstatt für Pokémon Schwert und Schild (Pokeldn Plugin-API 1.8).
- Generierung von bis zu sechs Pokémon mit gemeinsamen Einstellungen.
- Spielstilvorlagen, Shiny-Option, Wunsch-Items, Spitznamen, DV/FP, Wesen und erweiterte Einstellungen.
- Übernahme der Trainerdaten aus Pokeldn.
- Separate PKHeX-Legalitätsprüfung vor Ablage in der lokalen PK8-Sammlung.
- Optionaler Bankimport und Statuskarten.

### Bekannte Fehler
- Android-Start: `build_parser()` fehlt im Entry-Point (Hotfix 0.1.1 vorgesehen).
- Statuskarten können an Pokeldns Android-Guardrails scheitern (Hotfix 0.1.2 vorgesehen).
- Unsigniert; bisher kein vollständiger Android-/PKHeX-Integrationstest für 0.1.0.

### Grenzen
- Nur Schwert/Schild; noch kein Direkttausch.
- Native Pokeldn-Formulare, unvollständige deutsche Namens-Aliasse.
- Dieser historische Stand wird bewusst ohne spätere Änderungen eingecheckt.
