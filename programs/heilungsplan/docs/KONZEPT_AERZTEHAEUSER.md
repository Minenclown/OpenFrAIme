# Konzept: Heilungspläne für Ärztehäuser

## KI-gestützte Patientenaufklärung in Partnerschaft mit Ärzten

---

> **Dokumentversion:** 3.0  
> **Datum:** April 2026  
> **Status:** Konzept / Arbeitsgrundlage  
> **Kategorie:** Gesundheitswesen, KI-Assistenz  

---

## Inhaltsverzeichnis

1. [Kernbotschaft](#1-kernbotschaft)
2. [Ausgangsituation](#2-ausgangssituation)
3. [Unsere Lösung](#3-unsere-loesung)
4. [Der Workflow](#4-der-workflow)
5. [Leistungsumfang](#5-leistungsumfang)
6. [Qualitätsstandards](#6-qualitaetsstandards)
7. [Datenschutz & Haftung](#7-datenschutz--haftung)
8. [Nutzen für alle Beteiligten](#8-nutzen-fuer-alle-beteiligten)
9. [Zielgruppen](#9-zielgruppen)
10. [Kostenmodell](#10-kostenmodell)
11. [Nächste Schritte](#11-naechste-schritte)
12. [FAQ & Glossar](#12-faq--glossar)

---

## 1. Kernbotschaft

> ### Ohne Ärzte ist unsere Arbeit wertlos.

Wir sind ein Werkzeug, das Ärzte effizienter macht — nicht ersetzt. Unsere Wissensdatenbank ist ohne die fachliche Anerkennung und Prüfung durch Mediziner nutzlos. **Wir arbeiten mit Ärzten, nicht gegen sie.**

Das heißt konkret:

- Der Arzt diagnostiziert und entscheidet
- Wir analysieren Laborwerte und erstellen verständliche Aufklärungsdokumente
- Der Patient geht mit einem fundierten Plan nach Hause
- Der Arzt behält die volle Kontrolle

---

## 2. Ausgangssituation

### Das Problem im Praxisalltag

Nach einem Labortermin haben Ärzte typischerweise 10-15 Minuten pro Patient. In dieser Zeit müssen Laborwerte besprochen, Handlungsempfehlungen gegeben und Patientenfragen beantwortet werden — oft reicht das nicht.

**Folgen:**
- Patienten vergessen einen Großteil der Erklärungen
- Nachfragen häufen sich (Telefonate, Wartezeit)
- Die Adherence bei Ernährungs- und Supplement-Empfehlungen ist niedrig
- Der Zeitdruck führt zu vereinfachten Aussagen, die Patienten nicht verstehen

### Was Patienten berichten

> *„Ich weiß, dass mein LDL zu hoch ist. Aber ich verstehe nicht warum, und ich weiß nicht genau, was ich ändern soll."*

> *„Der Arzt hat mir etwas empfohlen, aber nach einer Woche war ich mir nicht mehr sicher, ob ich es richtig gemacht habe."*

Aufklärung, die im Sprechzimmer nicht ausreichend stattfinden kann, findet gar nicht statt.

---

## 3. Unsere Lösung

### 3.1 Was wir anbieten

Wir erstellen personalisierte Heilungspläne als PDF — auf Basis von Laborwerten, die der Arzt liefert.

**Jeder Heilungsplan enthält:**
- Analyse und Erklärung jedes auffälligen Laborwerts
- Einordnung: Was ist unauffällig, was braucht Aufmerksamkeit?
- Konkrete Handlungsempfehlungen (Ernährung, Lifestyle, Supplements)
- Priorisierung: Was ist dringend, was kann warten?
- Quellenangaben zu jeder Empfehlung
- Glossar für Fachbegriffe

**PDF-Struktur:**
- Titelseite mit Patienten-ID (nicht Name), Datum, Arzt
- Übersicht: Wichtigste Werte auf einen Blick (ampelfarben)
- Detaillierte Analyse jedes auffälligen Wertes
- Empfehlungen mit Quellenangaben
- Glossar
- Platz für Notizen des Patienten
- Hinweis: "Alle Empfehlungen mit Ihrem Arzt besprechen"

### 3.2 Was wir nicht sind

- **Kein Ersatz** für ärztliche Diagnose oder Beratung
- **Kein Verkaufsinstrument** für Supplements oder Produkte
- **Kein eigenständiges** Diagnose-Tool
- **Keineblackbox** — jede Empfehlung kommt mit Quellenangabe

### 3.3 Unsere Werte

| Wert | Was es bedeutet |
|------|-----------------|
| **Aufklärung vor Profit** | Wir empfehlen keine Produkte. Unsere Analysen basieren ausschließlich auf Laborwerten und medizinischer Evidenz. |
| **Transparenz** | Jede Aussage hat eine Quellenangabe. Wir kennzeichnen den Evidenzgrad. |
| **Integration** | Wir setzen Schulmedizin und komplementäre Methoden nicht gegeneinander, sondern zeigen beide Perspektiven. |
| **Patienten-Empowerment** | Der Patient soll verstehen, nicht nur folgen. |

---

## 4. Der Workflow

### 4.1 Auf einen Blick

```
Blutwerte einreichen → Bericht generieren → Arzt prüft → Kurzes Gespräch → Patient geht informiert nach Hause
```

**Zeitersparnis:** 5-10 Minuten pro Patient für den Arzt.

### 4.2 Schritt-für-Schritt

```
ARZT/PRAXIS                              UNSER SYSTEM
─────────────                            ───────────────

1. Laborwerte senden                     2. Empfang &
   (anonym: nur ID + Werte)                 Zuordnung
         │                                    │
         ▼                                    ▼
   3. PDF prüfen & Freigabe             4. Analyse:
      (Arzt-Name eintragen)                 • Referenzbereiche
                                            • Auffälligkeiten
                                            • Zusammenhänge
                                            • Wissensdatenbank-Abfrage
         │                                    │
         ▼                                    ▼
   5. Ausdrucken oder                    6. Heilungsplan
      dem Patienten zeigen                  generieren
                                            (PDF, druckfertig)
```

### 4.3 Dateneingabe

**Akzeptierte Formate:**
- Foto/Scan des Laborberichts
- Textform (kopiert aus dem Labor-System)
- Strukturierte Daten (CSV, wenn vom Labor unterstützt)

**Wichtig:** Kein Name, kein Geburtsdatum, keine Adresse. Nur Werte und eine vom Arzt vergebene Patienten-ID.

### 4.4 Arzt-Prüfung (kritischer Schritt)

**Ohne ärztliche Freigabe geht kein Plan zum Patienten.**

Der Arzt prüft den generierten Plan, trägt seinen Namen ein und gibt ihn frei. Das ist der entscheidende Schritt, der unsere Arbeit wertvoll macht — und sicherstellt, dass medizinisch unabhängig gedacht wird.

### 4.5 Anpassungsfähigkeit

**Wir passen uns an die Behandlungsweisen der jeweiligen Ärzte/Krankenhäuser an.**

Wenn der Arzt nicht mit unseren Ergebnissen einverstanden ist oder Anpassungen vornehmen möchte, gehen wir darauf ein. Wir möchten niemandem eine bestimmte Behandlungsweise aufzwingen.

**Das bedeutet konkret:**
- Der Arzt kann Empfehlungen ändern, ergänzen oder entfernen
- Wir liefern eine fundierte Grundlage, aber die finale Entscheidung liegt beim Arzt
- Verschiedene Praxen können unterschiedliche Schwerpunkte haben — wir passen uns an
- Bei Unsicherheiten fragen wir nach, statt zu interpretieren

**Alles liegt in der Verantwortung des behandelnden Arztes.** Wir sind ein Werkzeug — der Arzt bleibt der Experte.

---

## 5. Leistungsumfang

### 5.1 Basisleistung: Heilungsplan

Enthalten:
- Laborwert-Analyse mit Erklärungen
- Ernährungsempfehlungen (produktneutral)
- Lifestyle-Hinweise
- Supplement-Überblick (Dosierungen, keine Produktnamen)
- Quellenverzeichnis
- Glossar

### 5.2 Optionale Zusatzleistungen

| Leistung | Beschreibung |
|----------|---------------|
| **Follow-up-Plan** | Nach 3 Monaten: Erneute Laborwert-Analyse und Fortschrittsbericht |
| **Arzt-Kommunikation** | Vorbereitetes Gesprächsprotokoll für den nächsten Termin |
| **Ernährungsplan-Vorlage** | Strukturierte Vorlage basierend auf individuellen Bedürfnissen |

### 5.3 Lieferzeit

Der fertige Heilungsplan liegt innerhalb von **24 Stunden** nach Eingang der Laborwerte vor.

---

## 6. Qualitätsstandards

### 6.1 Evidenzgrade

Jede Empfehlung wird mit ihrem Evidenzgrad gekennzeichnet:

| Evidenzgrad | Bedeutung | Kennzeichnung |
|-------------|-----------|---------------|
| **Stark** | Meta-Analysen, Large-Scale-Studien, Cochrane-Reviews | ⭐⭐⭐ |
| **Mittel** | Kleinere Studien, Expertenkonsens, Leitlinien | ⭐⭐ |
| **Erfahrung** | Anekdotisch, traditionell, Fallberichte | ⭐ |

### 6.2 Sprachregeln

**Wir sagen nicht:**
- „Das heilt Krebs"
- „Mit diesem Plan werden Sie diabetesfrei"
- „Nehmen Sie Produkt X"

**Wir sagen:**
- „Studien zeigen, dass... (Quelle)"
- „Es gibt Hinweise, dass... (Evidenzgrad: mittel)"
- „Eine mögliche Supplementierung wäre... in Absprache mit Ihrem Arzt"

### 6.3 Wissensdatenbank

Lumen AI greift auf eine strukturierte Knowledge Base zu, die:
- Regelmäßig mit aktuellen Studien aktualisiert wird
- Veraltete Informationen markiert oder entfernt
- Feedback von Ärzten einbezieht

### 6.4 Pflicht-Hinweis in jeder PDF

```
╔═══════════════════════════════════════════════════════════════╗
║  WICHTIGER HINWEIS                                           ║
║  Dieses Dokument ist eine Ergänzung zur ärztlichen Beratung  ║
║  und ersetzt diese NICHT. Alle Empfehlungen sind mit Ihrem   ║
║  Arzt zu besprechen.                                         ║
║                                                               ║
║  Bei akuten Beschwerden: Arzt aufsuchen oder Notruf 112!     ║
╚═══════════════════════════════════════════════════════════════╝
```

---

## 7. Datenschutz & Haftung

### 7.1 Datensparsamkeit

**Unser Prinzip:** Nicht die Person, sondern die Daten zählen.

Im System gespeichert:
- Patienten-ID (vom Arzt vergeben)
- Laborwerte
- Generierter Heilungsplan

**Niemals gespeichert:**
- Name, Adresse, Geburtsdatum
- Versicherungsdaten
- Diagnosen

### 7.2 Verantwortungsbereiche

| Bereich | Verantwortung |
|---------|---------------|
| **Zuordnung Patient ↔ ID** | Arzt/Praxis |
| **Laborwerte & Heilungspläne** | Unser System (verslüsselt) |
| **Klinische Entscheidungen** | Arzt |
| **Patientenaufklärung** | Unser System (unter ärztlicher Aufsicht) |

### 7.3 Technische Schutzmaßnahmen

- Alle Daten werden verschlüsselt gespeichert
- Keine Weitergabe an Dritte
- Keine Nutzung für Werbung oder Profiling
- Kein Verkauf von Daten — unter keinen Umständen

### 7.4 Haftungsverteilung

**Unser System übernimmt keine Haftung für:**
- Diagnosen (liegt beim Arzt)
- Medikamentenverordnungen (liegt beim Arzt)
- Individuelle Patientenentscheidungen
- Änderungen, die der Patient eigenmächtig vornimmt

**Unsere Haftung beschränkt sich auf:**
- Fehlerhafte Analyse von Laborwerten (sofern korrekt eingegeben)
- Veraltete oder falsche Quellenangaben

**Der Arzt behält die finale Verantwortung** für alle medizinischen Entscheidungen.

---

## 8. Nutzen für alle Beteiligten

### 8.1 Vorteile für den Arzt

| Aspekt | Ohne uns | Mit uns |
|--------|----------|---------|
| **Zeit für Erklärung** | 10-15 Min. pro Patient | 5 Min. Plan durchgehen |
| **Nachfragen** | Häufig (Telefon, Wartezimmer) | Selten (PDF als Referenz) |
| **Dokumentation** | Mündlich, schnell vergessen | Schriftlich, nachlesbar |
| **Standardisierung** | Varriiert je nach Tagesform | Gleichbleibend hoch |
| **Adherence** | Niedrig (Patient vergisst) | Höher (Patient versteht) |

**Kernvorteil:** Ärzte werden entlastet, nicht ersetzt. Sie gewinnen Zeit für das, was nur sie können — die menschliche Beziehung und klinische Entscheidungen.

### 8.2 Vorteile für den Patienten

| Aspekt | Ohne Aufklärung | Mit unserem Plan |
|--------|-----------------|-------------------|
| **Verständnis** | „LDL ist wohl schlecht" | „LDL transportiert Cholesterin zu den Zellen. Zu viel kann sich ablagern." |
| **Motivation** | „Soll ich weniger Fett essen?" | „Mein LDL ist bei 142. Die Mittelmeer-Diät kann es um 10-15% senken." |
| **Umsetzung** | Vage Vorsätze | Konkrete, priorisierte Schritte |
| **Nachhaltigkeit** | Ändert sich schnell wieder | Plan zum Nachlesen, immer wieder |

**Kernvorteil:** Der Patient versteht *warum* — und nicht nur *was*. Das erhöht die Wahrscheinlichkeit, dass Empfehlungen tatsächlich umgesetzt werden.

### 8.3 Warum das funktioniert

Patienten, die ihre eigenen Daten verstehen:
- Treffen bessere Entscheidungen
- Sind motivierter, etwas zu ändern
- Rufen weniger an, weil sie etwas vergessen haben
- Fühlen sich ernst genommen

---

## 9. Zielgruppen

### 9.1 Primäre Zielgruppe: Patientenprofile

#### Stoffwechselprobleme
- Erhöhtes LDL/HDL-Cholesterin
- HbA1c im Prediabetes-Bereich (5,7-6,4%)
- Fettleber (erhöhte Leberwerte)
- Metabolisches Syndrom

#### Nährstoffmängel
- Vitamin B12 Mangel (bes. bei veganer Ernährung, Säureblocker)
- Vitamin D Mangel
- Eisenmangel / Anämie
- Magnesiummangel
- Zink, Selen, Omega-3

#### Oxidativer Stress
- Erhöhter RDW
- Erhöhte Entzündungsmarker (CRP, hs-CRP)
- Niedriges Glutathion

#### Prävention & Wellness
- Gesundheitsbewusste Patienten
- Check-up Patienten
- Patienten mit Familienanamnese

### 9.2 Sekundäre Zielgruppe: Fachärzte

- **Internisten:** Metabolic, Diabetologie
- **Kardiologen:** Lipidologie, Prävention
- **Orthopäden:** Knochenstoffwechsel, Vitamin D
- **Gastroenterologen:** Nährstoffaufnahme, Leberwerte
- **Naturheilkundler:** Integration schulmedizinischer Laborwerte

### 9.3 Fallbeispiele

**Fall 1: Der „grenzwertige" Patient**

> *Thomas, 45, Check-up. LDL 142 mg/dL, HbA1c 5,9%, Vitamin D 18 ng/mL.*

Generiert:
- Erklärung: „Ihr Langzeit-Blutzucker ist im Prediabetes-Bereich."
- Ernährungsumstellung: Mittelmeer-Diät mit Fokus auf Ballaststoffe
- Supplementempfehlung: Vitamin D3 + K2, 2000 IE täglich
- LDL-Plan: Mehr Omega-3, weniger gesättigte Fette
- Hinweis: „Besprechen Sie mit Ihrem Arzt, ob ein Glukosetoleranztest sinnvoll ist"

**Fall 2: Der „müde" Patient**

> *Sabine, 38, Erschöpfung. Eisen 45 µg/dL, Ferritin 15 ng/mL, B12 180 pg/mL.*

Generiert:
- Erklärung: „Ihr Eisen ist deutlich erniedrigt — das kann Erschöpfung erklären."
- B12-Einordnung: „B12 ist grenzwertig, beobachten"
- Supplementplan: Eisen bis Zielbereich, B12 beobachten
- Wichtiger Hinweis: „Ursache des Eisenmangels ärztlich abklären lassen"

---

## 10. Kostenmodell

### Transparentes Modell

| Paket | Umfang | Preis |
|-------|--------|-------|
| **Pilot** | 10 Test-Heilungspläne | Kostenlos |
| **Basis** | 50 Pläne/Monat | Auf Anfrage |
| **Premium** | Unbegrenzte Pläne + Prioritäts-Support | Auf Anfrage |
| **Individual** | Maßgeschneiderte Lösung | Auf Anfrage |

**Transparenzhinweis:** Die genauen Kosten werden im Erstgespräch definiert, basierend auf Praxgröße und Patientenaufkommen.

---

## 11. Nächste Schritte

### Für interessierte Ärzte

1. **Kostenloses Erstgespräch** — 30 Minuten, um Ihre Bedürfnisse zu verstehen
2. **Testlauf** — Wir generieren einen Beispiel-Heilungsplan auf Basis anonymisierter Daten
3. **Pilotphase** — 3 Monate in Ihrer Praxis
4. **Bewertung** — Gemeinsam schauen, was funktioniert

### Kontakt

**Dr. Georg Wiegand (Medizinischer Berater)**  
Telegram: @Thrive7

---

## 12. FAQ & Glossar

### Häufige Fragen

**F: Ersetzt ihr die ärztliche Diagnose?**  
A: Nein. Wir ersetzen nichts. Wir ergänzen. Der Arzt diagnostiziert, wir informieren.

**F: Woher weiß ich, dass eure Quellen stimmen?**  
A: Jede Aussage hat eine Quellenangabe. Wir arbeiten mit Meta-Analysen, Leitlinien und Expertenkonsens.

**F: Was, wenn ein Patient etwas falsch versteht?**  
A: Jede PDF enthält den Hinweis, dass alles mit dem Arzt besprochen werden muss. Der Arzt prüft den Plan vor Freigabe.

**F: Was passiert mit den Daten?**  
A: Sie werden verschlüsselt gespeichert und nicht weitergegeben. Kein Verkauf, keine Werbung, kein Profiling.

**F: Wie schnell bekomme ich den Heilungsplan?**  
A: Innerhalb von 24 Stunden nach Eingang der Laborwerte.

**F: Haftet ihr für Fehler im Plan?**  
A: Unsere Haftung beschränkt sich auf fehlerhafte Analysen und veraltete Quellen. Klinische Entscheidungen liegen immer beim Arzt.

**F: Wie ist die Haftung verteilt?**  
A: Der Arzt trägt die Verantwortung für Diagnose und Therapieentscheidungen. Wir sind verantwortlich für die korrekte Aufbereitung der Informationen auf Basis der übermittelten Laborwerte.

### Glossar

| Begriff | Erklärung |
|---------|-----------|
| **HbA1c** | Langzeit-Blutzuckerwert (letzte 8-12 Wochen) |
| **LDL/HDL** | LDL = „böses" Cholesterin, HDL = „gutes" Cholesterin |
| **RDW** | Rote-Blutkörperchen-Verteilungsbreite |
| **Ferritin** | Eisenspeicher-Wert |
| **HS-CRP** | Entzündungsmarker |
| **Adherence** | Therapietreue — wie gut der Patient die Empfehlungen umsetzt |

---

## Anhang: Über dieses Dokument

Dieses Konzept beschreibt, was wir tun, warum wir es tun, und wie wir es tun.

**Letzte Aktualisierung:** April 2026  
**Nächste geplante Überprüfung:** Juli 2026

---

*Dieses Dokument wurde erstellt im Geiste von: Aufklärung vor Profit.*
