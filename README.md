# Philips TV (Titan OS) für Home Assistant

Custom-Integration `philips_titan` für Philips-Fernseher mit **Titan OS** (JointSPACE API v6). Sie basiert auf der Core-Integration [Philips TV (`philips_js`)](https://www.home-assistant.io/integrations/philips_js) und umgeht deren Probleme mit Titan OS. Die Core-Integration legt für diese Fernseher keine Entitäten an.

Getestet mit einem Philips 43PUS9000/12 (Titan OS, JointSPACE 6.1.0) und Home Assistant 2026.12.

## Funktionen

- **Senderwechsel** per `media_player.play_media` (Sendername, Platznummer oder ccid) und per Auswahlliste „Sender“. Der Fernseher bleibt dabei auf der eingestellten Senderliste (Standard: „Bevorzugte Satellitensender“).
- **Korrekte Senderanzeige**: Titan OS meldet einen falschen Sender, die Integration rechnet ihn um.
- **Quelle** „TV“ oder „HDMI“ anzeigen, Zurückschalten von HDMI auf TV.
- **Lautstärke** und Stummschalten, auch mit Soundbar per ARC (Option „Ton über Soundbar“).
- **Ambilight** inkl. Effekte, **Ausschalten**, Bildschirm an/aus, Fernbedienungstasten.
- Medienbrowser, Diagnose, Sensor „Integrationsversion“, Deutsch und Englisch.

## Einschränkungen von Titan OS

- Einschalten über die Schnittstelle ist nicht möglich (nur über eigene Automation, z. B. HDMI-CEC).
- Welcher HDMI-Anschluss aktiv ist, meldet der Fernseher nicht; auf HDMI umschalten lässt sich nicht per Befehl.
- Mit Soundbar per ARC ist kein exakter Lautstärkewert möglich, nur Lauter/Leiser.

## Installation

Siehe [INSTALL.md](INSTALL.md). Kurzfassung:

- **HACS (empfohlen):** HACS → ⋮ → Benutzerdefinierte Repositories → `https://github.com/budachst/ha-philips-titan-os`, Typ **Integration** → herunterladen → Home Assistant neu starten.
- **Manuell:** Ordner `custom_components/philips_titan/` nach `/config/custom_components/philips_titan/` kopieren, Home Assistant neu starten.

Danach Integration „Philips TV (Titan OS)“ hinzufügen, **API-Version 6** wählen und den PIN vom Fernseher eingeben.

## Änderungen

Siehe [CHANGELOG.md](CHANGELOG.md).

## Hinweis

Inoffizielles Projekt, nicht von Philips, TP Vision oder Titan OS. Markennamen gehören ihren Inhabern. Das Integrations-Icon ist nicht enthalten (siehe INSTALL.md, Abschnitt 5).
