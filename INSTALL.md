# Installation und Konfiguration: Philips TV (Titan OS)

Diese Anleitung beschreibt, wie du die Custom-Integration `philips_titan` in Home Assistant installierst und einrichtest.

## Voraussetzungen

- Home Assistant **2026.3 oder neuer** (für das Integrations-Icon; die Integration selbst braucht eine aktuelle Version mit Python 3.14).
- Philips-Fernseher mit **Titan OS** (getestet: 43PUS9000/12, JointSPACE v6.1.0).
- Fernseher und Home Assistant im selben Netzwerk.
- Feste IP-Adresse für den Fernseher (DHCP-Reservierung im Router), damit die Verbindung nach einem Neustart des Routers erhalten bleibt.
- Zugriff auf den Ordner `/config` von Home Assistant, z. B. über das Add-on **Samba share**, **Studio Code Server** oder **Terminal & SSH**.

## 1. Installieren

### Variante A: über HACS (empfohlen)

Voraussetzung: [HACS](https://hacs.xyz) ist installiert.

1. HACS öffnen → oben rechts **⋮** → **Benutzerdefinierte Repositories**.
2. Repository: `https://github.com/budachst/ha-philips-titan-os`, Typ: **Integration** → **Hinzufügen**.
3. In HACS nach **„Philips TV (Titan OS)“** suchen → öffnen → **Herunterladen** (neueste Version).
4. Home Assistant **neu starten**.

HACS meldet danach neue Versionen selbst und aktualisiert auf Knopfdruck.

### Variante B: manuell

1. Lege in Home Assistant den Ordner `/config/custom_components/philips_titan/` an (`custom_components` gibt es eventuell schon). Zugriff z. B. über das Add-on **Samba share**, **Studio Code Server** oder **Terminal & SSH**.
2. Kopiere den **gesamten Inhalt** von `custom_components/philips_titan/` aus diesem Repository dorthin, einschließlich `translations/`.

   ```text
   /config/custom_components/philips_titan/
   ├── __init__.py
   ├── manifest.json
   ├── media_player.py
   ├── titan_api.py
   ├── … (weitere .py- und .json-Dateien)
   ├── translations/
   │   ├── de.json
   │   └── en.json
   └── brand/            (optional, siehe Abschnitt 5)
   ```

3. Home Assistant **neu starten** (Einstellungen → System → oben rechts ⏻ → Home Assistant neu starten).

Beim ersten Start lädt Home Assistant die Bibliothek `ha-philipsjs` automatisch nach. Das kann ein bis zwei Minuten dauern.

### Von manueller Installation auf HACS umstellen

Die Einrichtung (Kopplung, Optionen, Entitäten) bleibt erhalten, weil der Ordner und der Name `philips_titan` gleich bleiben.

1. Variante A, Schritte 1–3 ausführen. HACS überschreibt dabei die Dateien in `/config/custom_components/philips_titan/`. Die Integration in Home Assistant **nicht** löschen.
2. Home Assistant neu starten.
3. Prüfen: Der Sensor „Integrationsversion“ zeigt die installierte Version.
4. Icon ggf. wieder hineinkopieren (Abschnitt 5).

> **Hinweis:** Ist der Fernseher bereits über die Core-Integration „Philips TV“ (`philips_js`) eingebunden, entferne diesen Eintrag vorher. Sonst existiert das Gerät doppelt. Die Core-Integration legt für Titan-OS-Fernseher ohnehin keine Entitäten an.

## 2. Integration einrichten

1. **Fernseher einschalten.** Er muss während der Einrichtung laufen, weil er einen PIN anzeigt.
2. Einstellungen → Geräte & Dienste → **Integration hinzufügen** → nach **„Philips TV (Titan OS)“** suchen.
3. Felder ausfüllen:
   - **Host:** IP-Adresse des Fernsehers, z. B. `192.168.1.50`.
   - **API-Version:** **`6`** auswählen. Vorbelegt ist `1`, das funktioniert bei Titan OS nicht.
4. **Absenden.** Der Fernseher zeigt jetzt einen vierstelligen PIN an.
5. PIN im Feld **PIN-Code** eingeben und absenden.
6. Gerät einem Bereich zuordnen, fertig.

Eine automatische Erkennung im Netzwerk gibt es nicht; der Fernseher muss immer wie oben von Hand hinzugefügt werden.

**Wenn es nicht klappt:**

| Meldung | Ursache / Lösung |
|---|---|
| Verbindung fehlgeschlagen | Fernseher aus oder im Standby, falsche IP, oder API-Version nicht `6`. |
| Ungültige PIN | PIN vertippt oder abgelaufen. Einrichtung neu starten, der Fernseher zeigt einen neuen PIN. |
| Kopplung fehlgeschlagen | Einrichtung erneut starten. Hilft das nicht, Fernseher neu starten (Netzstecker kurz ziehen). |

## 3. Optionen

Einstellungen → Geräte & Dienste → Philips TV (Titan OS) → **Konfigurieren**:

| Option | Standard | Bedeutung |
|---|---|---|
| Benachrichtigungsdienst erlauben | aus | Nutzt Push-Meldungen des Fernsehers statt regelmäßiger Abfragen. Bei manchen Fernsehern führt das zu Hängern. **Empfehlung: aus lassen.** |
| Standard-Senderliste | `favsat` | Senderliste für Senderwechsel und für die Auswahlliste „Sender“. `favsat` = „Bevorzugte Satellitensender“, `allsat` = „Alle Satellitensender“. Der Fernseher bleibt beim Umschalten auf dieser Liste. |
| Ton über Soundbar (ARC) | aus | Einschalten, wenn der Ton über eine Soundbar per ARC/eARC läuft. Dann werden Lautstärke-Schieber und -Wert ausgeblendet, weil sie nur für die TV-Lautsprecher gelten. Lauter/Leiser und Stummschalten funktionieren weiter (per CEC). |

Nach dem Speichern lädt die Integration automatisch neu.

## 4. Was danach zur Verfügung steht

| Entität | Funktion |
|---|---|
| Media-Player | Ein/Aus (Ausschalten; Einschalten nur über eigene Automation, siehe unten), Lautstärke, Senderwechsel, Quelle „TV“/„HDMI“, Medienbrowser mit den Sendern der Standardliste |
| Auswahl „Sender“ | Dropdown mit den Sendern der Standardliste |
| Licht | Ambilight inkl. Effekte |
| Fernbedienung | Tastenbefehle (`remote.send_command`) |
| Schalter | Bildschirm an/aus |
| Sensor „Integrationsversion“ | Installierte Version (unter „Diagnose“) |

**Senderwechsel per Aktion:**

```yaml
action: media_player.play_media
target:
  entity_id: media_player.DEIN_FERNSEHER
data:
  media_content_id: "ZDF HD"     # Sendername, Platznummer oder ccid
  media_content_type: channel
```

Optional mit anderer Liste für diesen einen Aufruf:

```yaml
  extra:
    channel_list: allsat
```

**Quelle:** Der Media-Player zeigt „TV“ oder „HDMI“. Titan OS meldet nicht, welcher HDMI-Anschluss aktiv ist, und bietet keinen Befehl zum Umschalten auf HDMI. Die Auswahl „TV“ schaltet von HDMI zurück zum Fernsehen. Auf HDMI schaltet der Fernseher meist von selbst (HDMI-CEC), wenn das angeschlossene Gerät eingeschaltet wird.

**Einschalten:** Titan OS lässt sich über die Schnittstelle nicht einschalten. Für „Einschalten“ in Home Assistant eine Automation mit dem Geräte-Auslöser **„Einschalten des Geräts wurde angefordert“** anlegen, die den Fernseher anders weckt (z. B. per HDMI-CEC, IR-Sender oder Wake-on-LAN, falls unterstützt).

## 5. Icon (optional)

Das Integrations-Icon ist **nicht im Repository enthalten** und muss ggf. selbst hinzugefügt werden. Ohne Icon zeigt Home Assistant ein Platzhalter-Symbol; die Integration funktioniert trotzdem.

1. Zwei quadratische PNG-Dateien mit transparentem Hintergrund erstellen:
   - `icon.png` mit 256 × 256 Pixeln
   - `icon@2x.png` mit 512 × 512 Pixeln
2. Beide nach `/config/custom_components/philips_titan/brand/` kopieren.
3. Home Assistant neu starten.
4. Browser-Cache leeren (Strg+F5 bzw. Cmd+Shift+R). In der Companion-App hilft ein Neustart der App oder das Zurücksetzen des Frontend-Caches in den App-Einstellungen.

## 6. Aktualisieren

- **HACS:** Bei einer neuen Version erscheint unter Einstellungen eine Update-Meldung. **Aktualisieren** → Home Assistant neu starten.
- **Manuell:** Neue Dateien aus `custom_components/philips_titan/` über die alten kopieren (den Ordner `brand/` dabei behalten) → Home Assistant neu starten.

Danach prüfen: Der Sensor „Integrationsversion“ zeigt die neue Version. Änderungen stehen in `CHANGELOG.md`. Die Einrichtung (Kopplung, Optionen) bleibt beim Aktualisieren erhalten.

> **Icon nach HACS-Update:** HACS ersetzt beim Aktualisieren den Integrationsordner. Ein selbst hinzugefügter Ordner `brand/` kann dabei verloren gehen; dann die Icons erneut hineinkopieren.

## 7. Entfernen

1. Einstellungen → Geräte & Dienste → Philips TV (Titan OS) → ⋮ → **Löschen**.
2. Bei HACS: In HACS die Integration öffnen → ⋮ → **Entfernen**. Manuell: Ordner `/config/custom_components/philips_titan/` löschen.
3. Home Assistant neu starten.

## 8. Fehlersuche

- **Diagnose:** Einstellungen → Geräte & Dienste → Philips TV (Titan OS) → Gerät → ⋮ → **Diagnose herunterladen**. Zugangsdaten und Seriennummer sind darin geschwärzt.
- **Ausführliches Log** vorübergehend in `configuration.yaml` einschalten (danach wieder entfernen):

  ```yaml
  logger:
    default: warning
    logs:
      custom_components.philips_titan: debug
      haphilipsjs: debug
  ```

- **Integration taucht nach dem Kopieren nicht auf:** Ordnername muss genau `philips_titan` sein, `manifest.json` muss direkt darin liegen, Home Assistant neu gestartet?
- **Texte fehlen oder sind englisch:** Ordner `translations/` wurde nicht mitkopiert.
