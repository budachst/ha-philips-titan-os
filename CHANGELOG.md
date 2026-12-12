# Changelog

Alle nennenswerten Änderungen an der Integration `philips_titan`.
Versionen folgen [Semantic Versioning](https://semver.org/lang/de/): `MAJOR.MINOR.PATCH`.
Die Version steht in `custom_components/philips_titan/manifest.json`.

## [0.3.3] – 2026-12-12

### Geändert
- Repository-Struktur für HACS: Integration liegt jetzt unter `custom_components/philips_titan/`, dazu `hacs.json`. Installation als benutzerdefiniertes HACS-Repository möglich. Am Code der Integration hat sich nichts geändert.

## [0.3.2] – 2026-12-12

### Geändert
- `manifest.json`: Dokumentation, Issue-Tracker und Codeowner zeigen auf das GitHub-Repository.

## [0.3.1] – 2026-12-12

### Behoben
- Quellenauswahl „TV“: Titan OS lehnt die Taste `WatchTV` ab. Stattdessen wird der zuletzt gesehene Sender (sonst der erste der Standardliste) neu eingestellt.

## [0.3.0] – 2026-12-12

### Neu
- Media-Player zeigt die aktive Quelle „TV“ oder „HDMI“ (Titan OS meldet nicht, welcher HDMI-Anschluss). Bei HDMI ist „HDMI“ der Titel.
- Quellenauswahl „TV“ schaltet per Taste `WatchTV` zurück zum Tuner. „HDMI“ ist nicht auswählbar, Titan OS bietet dafür keine Schnittstelle.

## [0.2.1] – 2026-12-12

### Neu
- Diagnose fragt bei eingeschaltetem TV einige Endpunkte nur lesend ab (`sources`, `sources/current`, `activities/current`, `context`, `applications`, `input`, `inputs`, `menuitems/settings/structure`) und speichert Status und Antwort. Damit sollen die Quellen-IDs für den Eingangswechsel ermittelt werden.

## [0.2.0] – 2026-12-12

### Neu
- Senderwechsel über die Standard-Senderliste (Option „Standard-Senderliste“, Standard `favsat` = „Bevorzugte Satellitensender“); der TV bleibt auf dieser Liste.
- `media_player.play_media` akzeptiert Sendernamen, ccids, Platznummern und `<Liste>/<ccid>`; Liste pro Aufruf über `extra: {channel_list: …}`.
- Auswahlliste „Sender“ (`select`) mit den Sendern der Standardliste.
- Option „Ton über Soundbar (ARC)“: blendet Lautstärke-Schieber und -Wert aus, Lauter/Leiser bleiben (per CEC).
- Diagnose-Sensor „Integrationsversion“.
- Geräte-Trigger „Einschalten des Geräts wurde angefordert“.
- Übersetzungen Deutsch und Englisch.
- Diagnose enthält die Rohantwort von `activities/tv` und die zuletzt verwendete Senderliste.

### Behoben
- Kanalwechsel funktionierte nicht (Liste `all` gibt es auf Titan OS nicht).
- Falscher Sender in der Anzeige: Titan OS meldet die Position in der Senderliste statt der Platznummer; wird jetzt umgerechnet.
- Texte im Einrichtungsdialog und Entitätsnamen fehlten (Custom-Integrationen brauchen `translations/`).

### Entfernt
- WARNING-Log aller Kanallisten bei jedem Einschalten (Listen stehen in der Diagnose).

## [0.1.0] – 2026-12-11

- Erste Version: Kopie der Core-Integration `philips_js` mit Workaround für das ungültige JSON von `activities/tv`.
