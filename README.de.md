<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/dark_logo.png">
    <img src="images/logo.png" alt="Tonies Cloud" width="440">
  </picture>
</p>

<p align="center">
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS"></a>
  <a href="https://github.com/M-Rapske/ha-tonies-cloud/releases"><img src="https://img.shields.io/github/v/release/M-Rapske/ha-tonies-cloud" alt="Release"></a>
  <a href="https://github.com/M-Rapske/ha-tonies-cloud/actions/workflows/validate.yml"><img src="https://github.com/M-Rapske/ha-tonies-cloud/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT"></a>
</p>

**Deutsch** · [English](https://github.com/M-Rapske/ha-tonies-cloud/blob/main/README.md)

# Tonies Cloud

Tonieboxen, Kreativ-Tonies und die ganze Sammlung in Home Assistant, mit vier fertigen Karten. Die Integration nutzt dein Konto von my.tonies.com. An der Box änderst du nichts.

> Inoffizielles Community-Projekt. Nicht mit der tonies GmbH verbunden und nicht von ihr unterstützt. Die Schnittstelle ist nicht für Dritte freigegeben und kann sich jederzeit ändern.

![Übersicht](images/de/uebersicht.png)

![Kreativ-Tonie](images/de/kreativ-tonie.png)

![Sammlung](images/de/sammlung.png)

![Analyse](images/de/analyse.png)

![Toniebox 2](images/de/toniebox-2.png)

Alle Bilder zeigen erfundene Beispieldaten.

## Installation über HACS

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=M-Rapske&repository=ha-tonies-cloud&category=integration)

1. **HACS** öffnen und nach **Tonies Cloud** suchen.
2. Herunterladen und Home Assistant neu starten.

Noch nicht in der Suche? Dann füge `https://github.com/M-Rapske/ha-tonies-cloud` unter **HACS → ⋮ → Benutzerdefinierte Repositories** mit Typ **Integration** hinzu.

Ohne HACS: `custom_components/tonies_cloud` nach `/config/custom_components/` kopieren und neu starten.

### Einrichten

[![Setup](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tonies_cloud)

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Tonies Cloud**.
2. Mit E-Mail-Adresse und Passwort von my.tonies.com anmelden.
3. Die Karten sind sofort dabei. Eine Ressource musst du nicht eintragen. Lade nach der Installation die Seite einmal neu.

## Voraussetzungen

- Home Assistant 2026.8 oder neuer
- Für die Wachzeit einer Box der ersten Generation: ein Gerätetracker für die Box, zum Beispiel aus FRITZ!Box Tools, UniFi oder Nmap

## Funktionen

**Toniebox** (erste Generation)

- Höchste Lautstärke für Lautsprecher und Kopfhörer, LED, Klapsen und Kippen, Klapsrichtung, Name
- **Nachtruhe:** eigener Zeitplan für Lautstärke und LED. Nach einem Ausfall holt er den Wechsel nach. Was du von Hand änderst, bleibt bis zum nächsten Wechsel. Nach jedem Wechsel musst du an der Box ein Ohr drücken, siehe unten.
- **Wachzeit:** Minuten und Starts pro Tag, zuletzt wach
- Hinweis, solange die Box neue Einstellungen noch nicht abgeholt hat

**Toniebox 2** (noch nicht an einer echten Box getestet, siehe unten)

- **Player:** aufgestellter Tonie mit Bild, Kapitel und Position, dazu Wiedergabe, Pause, Kapitelwahl, Spulen und Lautstärke
- Akku, Ladezustand und Kopfhörer, dazu ein Ereignis beim Aufstellen und Abnehmen eines Tonies
- **Schlaftimer, Wecker und Schlafen legen**, Schlafenszeiten aus der App ein- und ausschalten, anlegen und löschen
- Lautstärke in Prozent, Lichtring, eigene Werte zur Schlafenszeit, Klapsen, Kippen und Altersstufe
- **Echte Spielzeit** pro Tag und die meistgehörten Tonies
- Einstellungen kommen sofort an, wenn die Box wach ist. Das Ohr musst du nicht drücken.

**Kreativ-Tonies**

- Dateien hochladen, auch mehrere auf einmal, oder direkt in der Karte aufnehmen
- Kapitel ordnen, umbenennen, löschen, sortieren und mischen
- Podcasts, Ordner aus der Mediathek und Sprachausgabe per Aktion
- Andere Formate wandelt FFmpeg vorher in MP3 um

**Sammlung**

- Alle Tonies mit Bild, Serie, Kapiteln und Spielzeit, dazu Suche und Zufallswahl
- Ereignis, wenn ein Tonie dazukommt oder verschwindet
- Tonies im Haushalt sperren, Tunes entfernen

### Was mit einer Box der ersten Generation nicht geht

Die Cloud verrät bei diesen Boxen nicht, welcher Tonie gerade steht, was läuft und wie voll der Akku ist. Fernsteuern lässt sich die Wiedergabe auch nicht. Dafür braucht es eine Toniebox 2 (siehe unten) oder [TeddyCloud](https://github.com/toniebox-reverse-engineering/teddycloud).

### Toniebox 2: Rückmeldungen gesucht

Ich habe selbst keine Toniebox 2. Die Unterstützung ist nach den Messungen anderer Projekte gebaut und nur mit einer nachgestellten Box geprüft, **nicht mit einer echten**. Es kann also etwas fehlen oder nicht funktionieren. Boxen der ersten Generation, Kreativ-Tonies und Sammlung sind davon nicht betroffen.

Du hast eine Toniebox 2? Dann hilft mir deine Rückmeldung sehr: [Issue öffnen](https://github.com/M-Rapske/ha-tonies-cloud/issues/new?title=Toniebox%202%3A%20) und kurz schreiben, was funktioniert und was fehlt. Am besten hängst du die Diagnosedatei an (**Geräte & Dienste → Tonies Cloud → ⋮ → Diagnose herunterladen**). Die Integration schreibt weder Passwort noch Namen oder MAC-Adressen hinein. Schau trotzdem kurz hinein, bevor du sie veröffentlichst.

## Karten

| Karte | Inhalt |
|---|---|
| `custom:tonies-cloud-card` | Übersicht, Sammlung und Analyse |
| `custom:tonies-box-card` | Eine oder alle Boxen |
| `custom:tonies-creative-card` | Ein Kreativ-Tonie |
| `custom:tonies-collection-card` | Sammlung |

```yaml
type: custom:tonies-cloud-card
```

| Option | Standard | Bedeutung |
|---|---|---|
| `title` | – | Überschrift |
| `view` | `overview` | Startansicht der großen Karte: `overview`, `collection` oder `analysis` |
| `collapsed` | `false` | `true`: Boxen und Abschnitte sind anfangs eingeklappt |
| `box` | alle | Geräte-ID der Box, nur `tonies-box-card` |
| `tonie` | erster | Geräte-ID des Kreativ-Tonies, nur `tonies-creative-card` |

Alles lässt sich im visuellen Editor einstellen.

**Einklappen:** Tippe auf den Pfeil an einer Box, an der Nachtruhe oder an einer Überschrift. Jeder Browser merkt sich das für sich. Muss an der Box ein Ohr gedrückt werden, bleibt der Hinweis auch eingeklappt sichtbar.

## Aktionen

| Aktion | Zweck |
|---|---|
| `add_audio` | Datei, Adresse, Medium oder Sprachausgabe auflegen |
| `load_podcast` | Folgen eines Podcasts laden |
| `load_folder` | Dateien eines Medienordners laden |
| `edit_chapters` | Mehrere Kapitel in einem Schritt ordnen, umbenennen, löschen |
| `remove_chapter`, `rename_chapter`, `move_chapter`, `sort_chapters`, `clear` | Einzelne Änderungen |
| `set_lock`, `remove_tune` | Tonies der Sammlung |
| `sleep_timer`, `set_alarm` | Schlaftimer und Wecker, nur Toniebox 2 |
| `save_bedtime`, `delete_bedtime` | Schlafenszeiten, nur Toniebox 2 |
| `get_collection` | Sammlung als Antwort |
| `read_messages`, `refresh` | Mitteilungen lesen, alles neu laden |

`load_podcast` und Internetadressen in `add_audio` dürfen nur Administratoren aufrufen, weil Home Assistant die Adresse selbst abruft. Automationen mit eigenem Auslöser sind davon nicht betroffen.

Beispiel: Jeden Morgen die drei neuesten Folgen eines Podcasts.

```yaml
triggers:
  - trigger: time
    at: "05:30:00"
actions:
  - action: tonies_cloud.load_podcast
    data:
      device_id: DEINE_GERAETE_ID
      feed_url: https://example.com/podcast.xml
      episodes: 3
```

### Aufs Handy erinnern lassen

Meldet sich, wenn die Box neue Einstellungen noch nicht hat, also auch nach dem Umschalten der Nachtruhe.

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.DEINE_BOX_einstellungen_ausstehend
    to: "on"
    for: "00:01:00"
actions:
  - action: notify.mobile_app_DEIN_HANDY
    data:
      message: "Bitte an der Toniebox ein Ohr 3 Sekunden drücken."
```

## Gut zu wissen

- **Änderungen auf die Box holen (erste Generation):** Halte ein Ohr etwa 3 Sekunden gedrückt, bis ein Ton kommt. Vorher gilt die alte Einstellung.
- **Nachtruhe braucht das Ohr (erste Generation):** Der Zeitplan ändert den Wert nur in der Cloud. Drücke nach Beginn der Nacht und morgens nach dem Umschalten ein Ohr, sonst behält die Box die alte Lautstärke. Die Karte weist darauf hin.
- **Toniebox 2 schläft?** Dann nimmt sie keine Befehle an. Wecken lässt sie sich nur an der Box selbst.
- **Wachzeit ist nicht Spielzeit (erste Generation).** Gezählt wird, wie lange die Box im WLAN ist. Der Router meldet eine schlafende Box oft erst einige Minuten später ab. Steht sie auf der Ladestation, kann sie wach bleiben.
- **Gerätetracker nicht gefunden?** Bei FRITZ!Box Tools ist er oft deaktiviert. Aktiviere die Entität und wähle sie bei Tonies Cloud über das **Zahnrad** aus.
- **Kreativ-Tonies** fassen 90 Minuten und 99 Kapitel.
- **Aufnehmen** braucht HTTPS und die Erlaubnis für das Mikrofon.
- **Passwort:** Home Assistant speichert es unverschlüsselt in `.storage`, wie bei vielen Integrationen. Nutze ein eigenes Passwort und verschlüssele deine Backups. Es geht nur an `login.tonies.com`. Nach einer Ablehnung versucht die Integration es nicht erneut, damit das Konto nicht gesperrt wird.
- **Netzwerk:** Die Integration spricht mit `login.tonies.com`, `api.prod.tcs.toys` und dem Speicher, den die Cloud für Uploads nennt. Mit einer Toniebox 2 kommt `ici.tonie.cloud` dazu, die Echtzeit-Verbindung der App. Dazu kommen Podcasts und Adressen, die du selbst angibst. Bilder lädt dein Browser direkt von tonies.

## Vorschau ohne Home Assistant

`index.html` zeigt die Karten mit Beispieldaten (`python3 -m http.server`).

## Dank

Welche Felder die Cloud liefert, war dank dieser Projekte nachvollziehbar: [HA-Toniebox](https://github.com/git4sim/HA-Toniebox), [tonies-ha](https://github.com/david120378/tonies-ha), [ha-storybox-plus](https://github.com/n-schilling/ha-storybox-plus) (Echtzeit-Verbindung der Toniebox 2) und [tonie-api](https://github.com/Wilhelmsson177/tonie-api).

## Übersetzungen

Deutsch, Englisch, Niederländisch, Französisch, Italienisch, Spanisch und Polnisch. Aktionen gibt es auf Deutsch und Englisch. Deutsch ist das Original, die übrigen Sprachen sind mit KI-Hilfe übersetzt. Verbesserungen sind willkommen.

## Lizenz

[MIT](LICENSE)
