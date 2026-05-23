# Treechat CLI Refactoring Plan

**Erstellt:** 2026-04-02  
**Projekt:** `${OPENFRAIME_DATA_HOME}/workspace/treechat/`  
**Dateien analysiert:** `src/treechat/treechat.py` (2117 Zeilen), `src/treechat/client.py` (1111 Zeilen)

---

## Zusammenfassung

| Kategorie | Vorher | Nachher (Ziel) | Ersparnis |
|-----------|--------|----------------|-----------|
| treechat.py | 2117 Zeilen | ~1400 | ~700 (~33%) |
| client.py | 1111 Zeilen | ~750 | ~360 (~32%) |
| **Total** | **3228** | **~2150** | **~1078 (~33%)** |

---

## 1. STUB-Methoden in client.py entfernen

### Problem
~220 Zeilen Stub-Code für Features die das API nicht unterstützt:

| Stub-Bereich | Zeilen | Methoden |
|--------------|--------|----------|
| OAuth | 15 | 3 |
| 2FA | 18 | 4 |
| API Keys | 12 | 3 |
| Webhooks | 16 | 4 |
| Teams | 36 | 9 |
| Analytics | 12 | 3 |
| **Total** | **~109** | **26** |

### Lösung
**Stub-Methoden komplett entfernen.**

- Sind nie implementiert worden
- Werfen alle nur `ApiError("... not available")`
- Können bei Bedarf später aus der Git-History wiederhergestellt werden

### Vorher/Nachher
```
Vorher:  ~109 Zeilen (Stubs) + ~2 Zeilen pro Methode Docstring
Nachher: 0 Zeilen
Ersparnis: ~109 Zeilen
```

### Priorität: **HOCH** (Phase 1)
**Begründung:** Kein Risiko, sofortige Reduktion, diese Features existieren im echten API nicht.

---

## 2. Authenticated Command Decorator

### Problem
**41 Command-Handler** wiederholen identisches Pattern:

```python
@cli.command()
def some_command():
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)
    
    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)
        # ... do work ...
        client.close()
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
```

Das sind jeweils ~10 Zeilen Boilerplate pro Command × 41 Commands = **~410 Zeilen**.

### Lösung: Decorator

```python
def require_auth(f):
    """Decorator für authentifizierte Commands."""
    @click.pass_context
    def ctx_wrapper(ctx, *args, **kwargs):
        if not is_logged_in():
            click.echo("Not logged in. Run 'treechat login' first.")
            sys.exit(1)
        
        # Client als Context-Objekt verfügbar machen
        tokens = load_credentials()
        ctx.obj = TreechatClient(tokens)
        
        try:
            ctx.invoke(f, *args, **kwargs)
        except ApiError as e:
            handle_api_error(e)
            sys.exit(1)
        finally:
            if ctx.obj:
                ctx.obj.close()
    
    return ctx_wrapper
```

### Vorher/Nachher
```
Vorher:  ~10 Zeilen Boilerplate × 41 Commands = ~410 Zeilen
Nachher: 1 Zeile @require_auth × 41 = 41 Zeilen + ~30 Zeilen Decorator
Ersparnis: ~340 Zeilen
```

### Anmerkung
Nicht alle Commands sind gleich - einige haben zusätzliche Error-Handling-Logik:
- 404 → "Not found" Messages
- 403 → "Not authorized" Messages
- Pre-validation (z.B. `limit > 0`)

Dafür können **spezialisierte Error-Handler** oder **Template-Helper** verwendet werden.

### Priorität: **HOCH** (Phase 1)
**Begründung:** Größter Einzelgewinn, reduziert_maintenance_-Aufwand drastisch.

---

## 3. Error-Handling Helper konsolidieren

### Problem
Ähnliche Error-Messages und Error-Handling-Patterns sind überall dupliziert:

```python
except ApiError as e:
    err_msg = str(e)
    if "404" in err_msg:
        click.echo(f"Quest not found: {quest_id}", err=True)
    elif "403" in err_msg or "unauthorized" in err_msg.lower():
        click.echo(f"Error: Not authorized to edit this quest", err=True)
    else:
        click.echo(f"Error: {e}", err=True)
    sys.exit(1)
```

### Lösung: Fehler-Mapping

```python
# Zentrales Error-Handling
def handle_api_error(e, resource_type="Item", resource_id=None):
    """Konsistentes Error-Handling für API Errors."""
    err_msg = str(e)
    
    if "404" in err_msg:
        msg = f"{resource_type} not found"
        if resource_id:
            msg += f": {resource_id}"
        click.echo(msg, err=True)
    elif "401" in err_msg or "unauthorized" in err_msg.lower():
        click.echo("Unauthorized. Please login again.", err=True)
    elif "403" in err_msg or "forbidden" in err_msg.lower():
        msg = f"Not authorized to modify this {resource_type.lower()}"
        click.echo(msg, err=True)
    elif "insufficient" in err_msg.lower():
        click.echo("Insufficient balance", err=True)
    else:
        click.echo(f"Error: {e}", err=True)


def handle_not_found(resource_type, resource_id):
    """Spezifische 404-Meldung."""
    click.echo(f"{resource_type} not found: {resource_id}", err=True)


def require_positive(value, name="limit"):
    """Validierung für positive Integer."""
    try:
        val = int(value)
        if val <= 0:
            click.echo(f"Invalid value for --{name}: must be positive", err=True)
            sys.exit(1)
        return val
    except ValueError:
        click.echo(f"Invalid integer for --{name}", err=True)
        sys.exit(1)
```

### Vorher/Nachher
```
Vorher: ~15 Zeilen Error-Handling × ~25 Commands mit специфичным Error = ~375 Zeilen
Nachher: ~30 Zeilen Helper + ~2 Zeilen pro Command = ~80 Zeilen
Ersparnis: ~295 Zeilen
```

### Priorität: **MEDIUM** (Phase 2)
**Begründung:** Sauberere Struktur, konsistentere Fehlermeldungen.

---

## 4. Client-Kontext mit `@with_client` Decorator

### Problem
Manche Commands brauchen `tokens`, `client`, und `user` gleichzeitig:

```python
@cli.command()
@click.argument("quest_id")
@click.option("--content", "-c", help="Answer content")
def answer(quest_id, content):
    if not is_logged_in():
        click.echo("Not logged in...")
        sys.exit(1)
    
    try:
        tokens = load_credentials()
        user = load_user()
        
        if not user:
            click.echo("Error: Not logged in properly...", err=True)
            sys.exit(1)
        
        client = TreechatClient(tokens)
        # use user.user_id ...
```

### Lösung

```python
from contextlib import contextmanager

@contextmanager
def authenticated_client():
    """Kontext-Manager für authentifizierte API-Zugriffe."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)
    
    tokens = load_credentials()
    user = load_user()
    client = TreechatClient(tokens)
    
    try:
        yield tokens, client, user
    finally:
        client.close()


# Usage:
def answer(quest_id, content):
    with authenticated_client() as (tokens, client, user):
        if not user:
            click.echo("Error: Not logged in properly...", err=True)
            sys.exit(1)
        result = client.create_answer(quest_id, content.strip(), user.user_id)
        ...
```

Alternativ als Click-Option für Commands die einen User brauchen:

```python
@click.pass_obj
def answer(obj, quest_id, content):
    # obj enthält {"tokens": ..., "client": ..., "user": ...}
```

### Vorher/Nachher
```
Vorher: ~10 Zeilen Boilerplate pro Command mit User-Zugriff × ~8 Commands = ~80 Zeilen
Nachher: ~20 Zeilen Decorator + ~5 Zeilen pro Command = ~60 Zeilen
Ersparnis: ~20 Zeilen (gering, aber bessere Separation of Concerns)
```

### Priorität: **MEDIUM** (Phase 2)

---

## 5. Formatierungs-Helper für Output

### Problem
Wiederholte Output-Formatierung:

```python
click.echo(f"  [{q_id[:8]}...] {title}")
click.echo(f"    \"{content}...\"")
click.echo(f"    by @{author} • {answers} answers • {upvotes} upvotes • {created}")
click.echo()
```

### Lösung

```python
def format_quest_item(q, truncate_title=50, truncate_content=60):
    """Formatiere ein Quest-Element für Listen."""
    title = q.get('title', 'Untitled')[:truncate_title]
    content = q.get('content', '')[:truncate_content]
    author = q.get('username', 'unknown')
    answers = q.get('answers_count', 0)
    upvotes = q.get('upvotes_count', 0)
    created = time_ago(q.get('created_at', ''))
    q_id = q.get('id', '')
    
    lines = [
        f"  [{q_id[:8]}...] {title}",
        f"    \"{content}...\"",
        f"    by @{author} • {answers} answers • {upvotes} upvotes • {created}",
        ""
    ]
    return "\n".join(lines)


def format_user_item(u):
    """Formatiere ein User-Element für Listen."""
    username = u.get('username', 'unknown')
    name = u.get('name') or u.get('display_name', '')
    bio = u.get('bio', '')
    quests_count = u.get('quests_count', 0)
    u_id = u.get('id', '')
    
    lines = [f"  @{username} (ID: {u_id[:8]}...)"]
    if name:
        lines.append(f"    Name: {name}")
    if bio:
        bio_short = bio[:60] + "..." if len(bio) > 60 else bio
        lines.append(f"    Bio: {bio_short}")
    lines.append(f"    Quests: {quests_count}")
    return "\n".join(lines)
```

### Vorher/Nachher
```
Vorher: ~30 Zeilen Formatierung × ~6 Commands = ~180 Zeilen
Nachher: ~40 Zeilen Helper + ~5 Zeilen pro Usage = ~70 Zeilen
Ersparnis: ~110 Zeilen
```

### Priorität: **LOW** (Phase 3)
**Begründung:** Geringere Auswirkung, optionale Verbesserung.

---

## 6. API-Request-Methoden in client.py konsolidieren

### Problem
Die 4 HTTP-Methoden (`get`, `post`, `patch`, `delete`, `post_multipart`) haben identischen Error-Handling-Code:

```python
def get(self, path: str, retry_count: int = 0) -> dict:
    # ... url/headers ...
    try:
        response = self._client.get(url, headers=headers)
        if response.status_code == 401 and retry_count == 0:
            from .auth import refresh_token
            if refresh_token():
                self.tokens = load_credentials()
                headers = self._get_headers()
                response = self._client.get(url, headers=headers)
            else:
                from .credentials import delete_credentials
                delete_credentials()
                raise ApiError("Authentication expired...")
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException as e:
        raise ApiError(f"Request timed out...")
    except httpx.HTTPStatusError as e:
        raise ApiError(f"API error: {e.response.status_code}...")
    except httpx.RequestError as e:
        raise ApiError(f"Connection error: {e}")
```

### Lösung

```python
class TreechatClient:
    def _handle_response(self, response: httpx.Response, retry_auth: bool = True) -> dict:
        """Handle 401 retry and response parsing."""
        if response.status_code == 401 and retry_auth:
            from .auth import refresh_token
            if refresh_token():
                self.tokens = load_credentials()
                return None  # Signal caller to retry
            else:
                from .credentials import delete_credentials
                delete_credentials()
                raise ApiError("Authentication expired. Please login again.")
        
        response.raise_for_status()
        return response.json()
    
    def _handle_error(self, e: Exception) -> ApiError:
        """Convert httpx errors to ApiError."""
        if isinstance(e, httpx.TimeoutException):
            raise ApiError(f"Request timed out. Server not responding.")
        elif isinstance(e, httpx.HTTPStatusError):
            raise ApiError(f"API error: {e.response.status_code} - {e.response.text}")
        elif isinstance(e, httpx.RequestError):
            raise ApiError(f"Connection error: {e}")
        raise e  # Re-raise unknown errors
    
    def get(self, path: str, retry_count: int = 0) -> dict:
        url = f"{self.base_url}{path}"
        headers = self._get_headers()
        
        try:
            response = self._client.get(url, headers=headers)
            result = self._handle_response(response)
            if result is None and retry_count == 0:
                return self.get(path, retry_count=1)  # Retry after token refresh
            return result
        except httpx.TimeoutException:
            # Retry logic for feed endpoint
            ...
        except Exception as e:
            raise self._handle_error(e)
```

### Vorher/Nachher
```
Vorher: ~20 Zeilen Error-Handling × 5 Methoden = ~100 Zeilen dupliziert
Nachher: ~40 Zeilen zentralisiert
Ersparnis: ~60 Zeilen, plus bessere Wartbarkeit
```

### Priorität: **MEDIUM** (Phase 2)
**Begründung:** Verbessert Wartbarkeit, reduziert Copy-Paste Fehler.

---

## 7. Unbenutzte/Leere Command-Gruppen entfernen

### Problem
`answer` Command-Gruppe hat nur 2 Sub-Commands (`edit`, `delete`), aber `answer` ist auch ein eigenständiger Command. Außerdem gibt es eine leere `quest_draft` und `answer_draft` Gruppe die nur Draft-Funktionalität haben.

### Lösung
Prüfen welche Commands tatsächlich benutzt werden und ggf. konsolidieren/entfernen.

### Priorität: **LOW** (Phase 3)

---

## Priorisierte Umsetzungsreihenfolge

| Phase | Aufgabe | Ersparnis | Risiko |
|-------|---------|-----------|--------|
| **1** | Stub-Methoden entfernen | ~109 Zeilen | Keins |
| **1** | `@require_auth` Decorator | ~340 Zeilen | Niedrig |
| **2** | Error-Handling Helper | ~295 Zeilen | Niedrig |
| **2** | Client-Kontext Manager | ~20 Zeilen | Niedrig |
| **2** | API-Request Konsolidierung | ~60 Zeilen | Mittel |
| **3** | Formatierungs-Helper | ~110 Zeilen | Keins |
| **3** | Unbenutzte Commands bereinigen | ~20 Zeilen | Niedrig |

---

## Empfohlene Vorgehensweise

### Phase 1 (Sicher - kein Funktionsverlust)
1. **Stub-Methoden entfernen** in `client.py` Zeilen ~928-1050
2. **`@require_auth` Decorator** erstellen und auf alle Commands anwenden

### Phase 2 (Strukturelle Verbesserungen)
3. Error-Handling in zentrale Helper auslagern
4. API-Request-Methoden konsolidieren

### Phase 3 (Feinschliff)
5. Formatierungs-Helper für DRY Output
6. Unbenutzte Commands identifizieren und entfernen

### Wichtige Hinweise
- **Erst testen nach jeder Phase** - CLI muss funktional bleiben
- **Git-Branch für Refactoring** erstellen
- **Keine Funktionalität ändern** - nur Redundanz entfernen
- **Backup/Tag erstellen** vor größeren Änderungen

---

## Aufwandsschätzung

| Phase | Aufwand (Geschätzt) | Ertrag (Zeilen) | Ratio |
|-------|---------------------|-----------------|-------|
| 1 | 2-3 Stunden | ~450 | ~180/h |
| 2 | 3-4 Stunden | ~375 | ~100/h |
| 3 | 2-3 Stunden | ~130 | ~50/h |
| **Total** | **7-10 Stunden** | **~955** | **~110/h** |

---

## Dateien die geändert werden müssen

1. `src/treechat/treechat.py` - Hauptrefactoring
2. `src/treechat/client.py` - Stub-Entfernung, Request-Konsolidierung
3. `src/treechat/helpers.py` (neu) - Decorators, Error-Handling, Formatierung

---

## Nächste Schritte

1. **Review genehmigen lassen**
2. **Git-Branch erstellen:** `git checkout -b refactoring/dry-up`
3. **Phase 1 starten:**
   - Stub-Methoden aus `client.py` löschen
   - `helpers.py` mit `@require_auth` Decorator erstellen
   - Einen Command als Test umbauen
4. **Testen:** `python -m pytest tests/` (falls vorhanden) oder manuell testen
5. **Restliche Commands umbauen**

---

*Erstellt für das Treechat CLI Projekt - 2026-04-02*
