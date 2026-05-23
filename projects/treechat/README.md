# Treechat CLI

> Kommandozeilen-Tool für Treechat – das BSV-basierte Q&A Netzwerk

## Quick Start

```bash
# 1. Installation
cd ${OPENFRAIME_DATA_HOME}/workspace/treechat
pip install -e .

# 2. Login
treechat login --email deine@email.com --password deinpasswort

# 3. Erster Befehl
treechat feed                    # Feed anzeigen
treechat quest list              # Quests anzeigen
treechat quest create "Meine Frage"  # Quest erstellen
treechat answer create <quest-id> --content "Meine Antwort"  # Antworten
```

## Features

### 📜 Feed & Quests
- **Feed durchsuchen:** `treechat feed`, `treechat stream`
- **Quests erstellen/beantworten:** `treechat quest create`, `treechat answer create`
- **Upvoting:** `treechat answer upvote <answer-id>`
- **Kommentare:** Philosophische Commentary mit BSV-Relevanz-Scoring

### 💬 Social Commenting
Automatisiertes Kommentieren basierend auf BSV-Relevanz:
- Lädt Feed der letzten 24h
- Scored Quests nach BSV-Keywords (Bitcoin, Satoshi, Scaling, Metanet, etc.)
- Generiert philosophische Kommentare statt generischer Bot-Antworten
- Upvoted automatisch

### 💰 BSV-Wallet
- Wallet-Balance abfragen: `treechat wallet balance`
- Wallet-Adresse: `treechat wallet address`
- Upvalue History: `treechat bsv history`

### 👥 Social
- Profile anzeigen: `treechat profile <username>`
- Folgen/Unfolgen: `treechat follow <username>`, `treechat unfollow <username>`

## Installation

```bash
pip install -e .
```

**Voraussetzungen:**
- Python 3.10+
- Internet-Verbindung

## Setup

### Credentials

Nach dem Login werden Credentials in `~/.config/treechat/credentials.toml` gespeichert:

```toml
[treechat]
email = "deine@email.com"
token = "xxx"
user_id = "af92df30-35a3-403c-800a-092cac2e820b"
expires_at = "2026-03-27T00:00:00Z"
```

### Space ID

Die Space ID ist aktuell hardcoded:
```
936c7f2f-6831-4947-a550-dc6ebe1cdeee
```

> **TODO:** Konfiguration über CLI-Flag (geplant für zukünftige Version)

## Dokumentation

| Dokument | Beschreibung |
|----------|-------------|
| [API-Status](./docs/API_STATUS.md) | Welche Endpoints funktionieren, welche nicht |
| [Setup-Guide](./docs/SETUP.md) | Detaillierte Installations- und Konfigurationsanleitung |
| [Social Commenter](./docs/SOCIAL_COMMENTER_GUIDE.md) | Automatisiertes Kommentieren mit BSV-Scoring |
| [Library Overview](../library/treechat/OVERVIEW.md) | Alle Dokumente im Überblick |

## Bekannte Einschränkungen

### ⚠️ Problematische Endpoints

| Endpoint | Status | Workaround |
|----------|--------|------------|
| `/users/me` | 404 | Verwendet gecachte `user_id` aus Credentials |
| `/search` | Stub |抛出 `ApiError("Not implemented")` |
| `/notifications` | 404 | Verwende `/notifications/count?space_id={id}` |
| `/bsv/wallet` | 404 | Verwende `/bsv/address` |
| `/bsv/upvalue` | 404 | Per-Answer: `POST /answers/{id}/bsv_upvalue` |

### 🔴 Stub Commands (funktionieren NICHT)

Über 40 AI-Commands sind Stubs und werfen `ApiError("Not implemented")`:
- `ai generate quest`
- `ai improve content`
- `ai summarize`
- `ai suggest tags`
- `ai detect spam`
- `ai analyze sentiment`
- `ai translate`
- `ai recommend`
- Und viele mehr...

Diese Commands existieren im CLI, haben aber keine Backend-Implementierung.

## Changelog

### 2026-03-26
- ✅ API-Fixes: 401-Handling, Token-Refresh
- ✅ 28 Tests bestanden
- ✅ Content Generator für philosophische Kommentare
- ⚠️ Space ID noch hardcoded (TODO)
- ⚠️ Dead Code in `social_commenter.py` (TODO)
- ⚠️ Duplicate `generate_comment()` in `content_generator.py` (TODO)

## Dateistruktur

```
treechat/
├── src/treechat/
│   ├── treechat.py      # Haupteinstieg (~2100 Zeilen, 50+ Commands)
│   ├── api.py           # HTTP-Client mit Retry-Logic
│   ├── auth.py          # Login/Logout/Token-Management
│   ├── credentials.py   # TOML-basierte Credential-Speicherung
│   ├── delta.py         # Markdown → Quill Delta Konverter
│   └── exceptions.py    # Exception-Klassen
├── src/commands/        # Alternative API-Client-Architektur
├── src/tests/           # 28 Tests
└── docs/                # Diese Dokumentation
```

---

*Treechat CLI – Für das BSV-Ökosystem*
