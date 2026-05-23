"""Treechat CLI - Main CLI entry point."""

import sys
import click
from datetime import datetime, timezone

from . import __version__
from .auth import login, logout, get_current_user, is_logged_in
from .credentials import load_credentials, load_user, Tokens
from .config import get_credentials_path
from .exceptions import AuthError, ConfigError, ApiError
from .client import TreechatClient
from .config import get_space_id


SPACE_ID = get_space_id()  # Configurable via TREECHAT_SPACE_ID env var


def time_ago(dt_str: str) -> str:
    """Convert ISO datetime to human-readable time ago."""
    try:
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        diff = now - dt
        seconds = diff.total_seconds()
        if seconds < 60:
            return "just now"
        minutes = int(seconds / 60)
        if minutes < 60:
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        hours = int(minutes / 60)
        if hours < 24:
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        days = int(hours / 24)
        return f"{days} day{'s' if days != 1 else ''} ago"
    except Exception:
        return dt_str


def format_sats(value: int) -> str:
    """Format sats value with commas."""
    return f"{value:,}"


@click.group()
@click.version_option(version=__version__)
def cli():
    """Treechat CLI - Command-line interface for Treechat."""
    pass


@cli.command()
@click.option("--email", "-e", required=True, help="Your email address")
@click.option("--password", "-p", help="Your password (will prompt if not provided)")
def login_cmd(email, password):
    """Login to Treechat."""
    if not password:
        password = click.prompt("Password", hide_input=True)

    try:
        user = login(email, password)
        click.echo(f"✓ Login successful!")
        click.echo(f"  Logged in as: {user.username} ({user.email})")
    except AuthError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="logout")
def logout_cmd():
    """Logout from Treechat."""
    if not is_logged_in():
        click.echo("Not logged in.")
        return

    try:
        logout()
        click.echo("✓ Logged out successfully.")
    except Exception as e:
        click.echo(f"Error during logout: {e}", err=True)
        sys.exit(1)


@cli.command()
def whoami():
    """Show current logged-in user."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    # First try to get user from API (/users/me)
    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)
        user_data = client.get_my_profile()
        client.close()
        
        # Validate user data - check for expected fields
        if user_data and 'id' in user_data:
            user_id = str(user_data.get('id', ''))
            username = user_data.get('name') or user_data.get('username', 'unknown')
            email = user_data.get('email', '')
            
            click.echo(f"Logged in as: {username} ({email})")
            click.echo(f"User ID: {user_id}")
            return
    except ApiError:
        # /users/me failed - fall through to cached user
        pass
        
    # Fallback to cached user data
    user = get_current_user()
    if user:
        click.echo(f"Logged in as: {user.username} ({user.email})")
        click.echo(f"User ID: {user.user_id}")
        click.echo(f"(Cached - /users/me endpoint unavailable)")
    else:
        click.echo("Session may have expired. Please login again.")
        sys.exit(1)


@cli.command()
@click.argument("query")
@click.option("--type", "-t", "search_type", default="all", 
              type=click.Choice(["quests", "users", "all"], case_sensitive=False),
              help="Filter: quests, users, or all (default: all)")
@click.option("--limit", "-l", default=20, help="Max results (default: 20)")
@click.option("--offset", "-o", default=0, help="Offset for pagination (default: 0)")
def search(query, search_type, limit, offset):
    """Search for quests and users.

    Usage: treechat search <query> [--type quests|users|all] [-l limit] [-o offset]

    Examples:
      treechat search "bitcoin"              # Search all
      treechat search "bitcoin" -t quests    # Search quests only
      treechat search "alice" -t users       # Search users only
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if limit <= 0:
        click.echo("Invalid value for --limit: must be positive")
        sys.exit(1)
    if offset < 0:
        click.echo("Invalid value for --offset: must be non-negative")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.search(query, search_type=search_type.lower(), limit=limit, offset=offset)
        
        quests = result.get('quests', [])
        users = result.get('users', [])
        total = result.get('total', len(quests) + len(users))

        if not quests and not users:
            click.echo(f"No results found for: \"{query}\"")
            return

        click.echo(f"═══ Search Results for \"{query}\" ═══")
        click.echo(f"Type: {search_type} | Total: {total}")
        click.echo()

        if quests and search_type in ("all", "quests"):
            click.echo(f"─── Quests ({len(quests)}) ───")
            for q in quests:
                title = q.get('title', 'Untitled')[:50]
                content = q.get('content', '')[:60]
                author = q.get('username', 'unknown')
                answers = q.get('answers_count', 0)
                upvotes = q.get('upvotes_count', 0)
                created = time_ago(q.get('created_at', ''))
                q_id = q.get('id', '')
                click.echo(f"  [{q_id[:8]}...] {title}")
                click.echo(f"    \"{content}...\"")
                click.echo(f"    by @{author} • {answers} answers • {upvotes} upvotes • {created}")
                click.echo()

        if users and search_type in ("all", "users"):
            click.echo(f"─── Users ({len(users)}) ───")
            for u in users:
                username = u.get('username', 'unknown')
                name = u.get('name') or u.get('display_name', '')
                bio = u.get('bio', '')
                quests_count = u.get('quests_count', 0)
                u_id = u.get('id', '')
                click.echo(f"  @{username} (ID: {u_id[:8]}...)")
                if name:
                    click.echo(f"    Name: {name}")
                if bio:
                    bio_short = bio[:60] + "..." if len(bio) > 60 else bio
                    click.echo(f"    Bio: {bio_short}")
                click.echo(f"    Quests: {quests_count}")
                click.echo()

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--email", "-e", required=True, help="Your email address")
@click.option("--password", "-p", help="Your password (will prompt if not provided)")
@click.option("--username", "-u", help="Desired username (optional)")
def signup(email, password, username):
    """Create a new Treechat account.

    Usage: treechat signup -e <email> -p <password> [-u <username>]

    Examples:
      treechat signup -e user@example.com -p secretpass
      treechat signup -e user@example.com -p secretpass -u johndoe
    """
    if not password:
        password = click.prompt("Password", hide_input=True)
        password_confirm = click.prompt("Confirm Password", hide_input=True)
        if password != password_confirm:
            click.echo("Error: Passwords do not match", err=True)
            sys.exit(1)

    if len(password) < 8:
        click.echo("Error: Password must be at least 8 characters", err=True)
        sys.exit(1)

    try:
        client = TreechatClient(tokens=None)  # No auth needed for signup
        result = client.sign_up(email, password, username)
        
        # Extract user data
        user_data = result.get('data', result.get('user', result))
        tokens_data = result.get('tokens', result)
        
        # Check for errors in response
        if result.get('errors'):
            errors = result.get('errors')
            if isinstance(errors, dict):
                error_msg = ", ".join(f"{k}: {v}" for k, v in errors.items())
            else:
                error_msg = str(errors)
            click.echo(f"Signup failed: {error_msg}", err=True)
            sys.exit(1)
        
        # Save tokens if returned
        if tokens_data:
            from .auth import save_tokens
            access_token = tokens_data.get('access-token') or tokens_data.get('access_token')
            client_id = tokens_data.get('client')
            expiry = tokens_data.get('expiry')
            uid = tokens_data.get('uid')
            if access_token and client_id and expiry and uid:
                save_tokens(access_token, client_id, expiry, uid)
        
        username = user_data.get('username', 'unknown')
        email = user_data.get('email', email)
        
        click.echo(f"✓ Account created successfully!")
        click.echo(f"  Username: {username}")
        click.echo(f"  Email: {email}")
        
        if tokens_data:
            click.echo(f"  You are now logged in!")
        else:
            click.echo(f"  Please login with: treechat login -e {email}")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "taken" in err_msg.lower() or "already" in err_msg.lower():
            click.echo(f"Error: Email or username already taken", err=True)
        elif "invalid" in err_msg.lower():
            click.echo(f"Error: Invalid data provided", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("file_path", type=click.Path(exists=True))
@click.option("--caption", "-c", help="Caption/description for the media")
def upload(file_path, caption):
    """Upload an image or video.

    Usage: treechat upload <file_path> [--caption <text>]

    Supported formats: jpg, jpeg, png, gif, webp, mp4, mov, webm

    Examples:
      treechat upload image.png
      treechat upload video.mp4 -c "My cool video"
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    import os
    ext = os.path.splitext(file_path)[1].lower()
    image_exts = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    video_exts = ['.mp4', '.mov', '.webm']
    
    if ext not in image_exts + video_exts:
        click.echo(f"Error: Unsupported file format: {ext}", err=True)
        click.echo(f"Supported formats: {', '.join(image_exts + video_exts)}")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        click.echo(f"Uploading {os.path.basename(file_path)}...")
        result = client.upload_media(file_path, caption)
        
        media_id = result.get('id') or result.get('media_id', 'unknown')
        url = result.get('url', 'unknown')
        media_type = result.get('type', 'unknown')
        
        click.echo(f"✓ Upload successful!")
        click.echo(f"  Type: {media_type}")
        click.echo(f"  ID: {media_id}")
        click.echo(f"  URL: {url}")
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError:
        click.echo(f"Error: File not found: {file_path}", err=True)
        sys.exit(1)


@cli.group()
def quest():
    """Quest commands."""
    pass


@quest.command("create")
@click.argument("title")
@click.option("--content", "-c", required=True, help="Quest content (supports **bold**, *italic*, `code`, ~~strike~~, [link](url))")
def quest_create(title, content):
    """Create a new quest."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.create_quest(title, content, SPACE_ID)
        
        # API returns {"quest": {...}} or {"quest": null}
        quest_data = result.get('quest') if result else None
        quest_id = result.get('id') or (quest_data.get('id') if quest_data else None)
        
        click.echo(f"✓ Quest created successfully!")
        if quest_id:
            click.echo(f"  ID: {quest_id}")
        if quest_data:
            click.echo(f"  Title: {quest_data.get('title', title)}")
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@quest.command("edit")
@click.argument("quest_id")
@click.option("--title", "-t", help="New quest title")
@click.option("--content", "-c", help="New quest content")
def quest_edit(quest_id, title, content):
    """Edit an existing quest.

    Usage: treechat quest edit <quest_id> [-t <title>] [-c <content>]

    Examples:
      treechat quest edit abc123 -t "New Title"
      treechat quest edit abc123 -c "New content here"
      treechat quest edit abc123 -t "New Title" -c "New content"
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not title and not content:
        click.echo("Error: Provide at least --title or --content", err=True)
        click.echo("Usage: treechat quest edit <quest_id> [-t <title>] [-c <content>]")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.update_quest(quest_id, title=title, content=content)
        
        # Get updated quest data
        quest_data = result.get('quest') if result else result
        updated_title = quest_data.get('title', title) if quest_data else title
        
        click.echo(f"✓ Quest updated successfully!")
        if updated_title:
            click.echo(f"  Title: {updated_title}")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "403" in err_msg or "unauthorized" in err_msg.lower() or "forbidden" in err_msg.lower():
            click.echo(f"Error: Not authorized to edit this quest", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@quest.command("delete")
@click.argument("quest_id")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation prompt")
def quest_delete(quest_id, yes):
    """Delete a quest.

    Usage: treechat quest delete <quest_id> [-y]

    Warning: This action cannot be undone!
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not yes:
        click.confirm(f"Are you sure you want to delete quest {quest_id}?", abort=True)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.delete_quest(quest_id)
        
        click.echo(f"✓ Quest deleted successfully!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "403" in err_msg or "unauthorized" in err_msg.lower() or "forbidden" in err_msg.lower():
            click.echo(f"Error: Not authorized to delete this quest", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@quest.command("show")
@click.argument("quest_id")
def quest_show(quest_id):
    """Show quest details."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_quest(quest_id)

        click.echo(f"═══ Quest ═══")
        click.echo(f"Title: {result['title']}")
        click.echo(f"by @{result['username']} • {time_ago(result['created_at'])}")
        click.echo()
        click.echo(f"Content:")
        click.echo(result['content'])

        answers = result.get('answers', [])
        if answers:
            click.echo()
            click.echo("──────────────────────")
            click.echo(f"Answers ({len(answers)}):")
            for ans in answers:
                upvalue = format_sats(ans.get('bsv_upvalue_sum', 0))
                click.echo(f"  @{ans['username']} • {upvalue} sats upvalue")
                click.echo(f"  \"{ans['content']}\"")
                click.echo()

        upvotes = result.get('upvotes_count', 0)
        click.echo("──────────────────────")
        click.echo(f"{upvotes} upvotes")

    except ApiError as e:
        if "404" in str(e):
            click.echo(f"Quest not found: {quest_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--limit", "-l", default=20, help="Number of quests to show")
@click.option("--offset", "-o", default=0, help="Offset for pagination")
def feed(limit, offset):
    """Show the quest feed."""
    if limit <= 0:
        click.echo("Invalid value for --limit: must be positive")
        sys.exit(1)
    if offset < 0:
        click.echo("Invalid value for --offset: must be non-negative")
        sys.exit(1)

    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_feed(limit=limit, offset=offset)
        quests = result.get('quests', [])
        meta = result.get('meta', {})

        if not quests:
            click.echo("No quests in feed.")
            return

        total = meta.get('total', len(quests))
        click.echo(f"┌─ Feed ──────────────────────────────────────┐")

        for i, q in enumerate(quests, start=1):
            title = q['title'][:40] + "..." if len(q['title']) > 40 else q['title']
            content = q['content'][:50] + "..." if len(q['content']) > 50 else q['content']
            answers = q.get('answers_count', 0)
            upvotes = q.get('upvotes_count', 0)
            created = time_ago(q['created_at'])

            click.echo(f"│ #{i}  {title:<46} │")
            click.echo(f"│     \"{content}\"<{' ' * (44 - len(content))} │")
            click.echo(f"│     Created: {created:<33} │")
            if i < len(quests):
                click.echo("│─────────────────────────────────────────────│")

        click.echo(f"└─────────────────────────────────────────────┘")
        click.echo(f"Showing {len(quests)} of {total} quests")

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("quest_id")
def upvote(quest_id):
    """Upvote a quest.

    Usage: treechat upvote <quest_id>
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.like_quest(quest_id)
        click.echo(f"✓ Liked quest!")
    except ApiError as e:
        if "404" in str(e):
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "401" in str(e) or "unauthorized" in str(e).lower():
            click.echo(f"Unauthorized. Please login again.", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("quest_id")
def unlike(quest_id):
    """Remove upvote from a quest.

    Usage: treechat unlike <quest_id>
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.unlike_quest(quest_id)
        click.echo(f"✓ Removed like from quest!")
    except ApiError as e:
        if "404" in str(e):
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "401" in str(e) or "unauthorized" in str(e).lower():
            click.echo(f"Unauthorized. Please login again.", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("answer_id")
@click.argument("satoshis", type=int)
def upvalue(answer_id, satoshis):
    """Send BSV upvalue to an answer.

    Usage: treechat upvalue <answer_id> <satoshis>

    Note: Amount is in Satoshis (1 BSV = 100,000,000 sats).
    Example: treechat upvalue abc123 1000000  # sends 1M sats
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if satoshis <= 0:
        click.echo(f"Error: satoshis must be positive", err=True)
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.upvalue_answer(answer_id, satoshis)
        formatted = format_sats(satoshis)
        tx = result.get('tx_hash', 'pending')
        click.echo(f"✓ Sent {formatted} sats upvalue to answer!")
        if tx and tx != 'pending':
            click.echo(f"  TX: {tx}")
    except ApiError as e:
        if "404" in str(e):
            click.echo(f"Answer not found: {answer_id}", err=True)
        elif "401" in str(e) or "unauthorized" in str(e).lower():
            click.echo(f"Unauthorized. Please login again.", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("quest_id")
@click.option("--content", "-c", help="Answer content (supports **bold**, *italic*, `code`, ~~strike~~, [link](url))")
def answer(quest_id, content):
    """Post an answer to a quest.

    Usage: treechat answer <quest_id> --content <text>
           treechat answer <quest_id>  # interactive prompt
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not content:
        content = click.prompt("Enter your answer")

    if not content.strip():
        click.echo("Error: Answer content cannot be empty", err=True)
        sys.exit(1)

    try:
        tokens = load_credentials()
        user = load_user()
        
        if not user:
            click.echo("Error: Not logged in properly. User data missing.", err=True)
            click.echo("Hint: Run 'treechat logout' then 'treechat login'", err=True)
            sys.exit(1)
        
        client = TreechatClient(tokens)

        result = client.create_answer(quest_id, content.strip(), user.user_id)
        answer_id = result.get('id', 'unknown')
        click.echo(f"✓ Answer posted successfully!")
        click.echo(f"  ID: {answer_id}")
    except ApiError as e:
        if "404" in str(e):
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "401" in str(e) or "unauthorized" in str(e).lower():
            click.echo(f"Unauthorized. Please login again.", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.group()
def answer():
    """Answer commands."""
    pass


@answer.command("edit")
@click.argument("answer_id")
@click.option("--content", "-c", required=True, help="New answer content")
def answer_edit(answer_id, content):
    """Edit an existing answer.

    Usage: treechat answer edit <answer_id> -c <new_content>

    Examples:
      treechat answer edit abc123 -c "Updated answer text"
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not content or not content.strip():
        click.echo("Error: Content cannot be empty", err=True)
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.update_answer(answer_id, content.strip())
        
        click.echo(f"✓ Answer updated successfully!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Answer not found: {answer_id}", err=True)
        elif "403" in err_msg or "unauthorized" in err_msg.lower() or "forbidden" in err_msg.lower():
            click.echo(f"Error: Not authorized to edit this answer", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@answer.command("delete")
@click.argument("answer_id")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation prompt")
def answer_delete(answer_id, yes):
    """Delete an answer.

    Usage: treechat answer delete <answer_id> [-y]

    Warning: This action cannot be undone!
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not yes:
        click.confirm(f"Are you sure you want to delete answer {answer_id}?", abort=True)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.delete_answer(answer_id)
        
        click.echo(f"✓ Answer deleted successfully!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Answer not found: {answer_id}", err=True)
        elif "403" in err_msg or "unauthorized" in err_msg.lower() or "forbidden" in err_msg.lower():
            click.echo(f"Error: Not authorized to delete this answer", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("username", required=False)
def profile(username):
    """Show profile. Usage: treechat profile [username]"""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    tokens = load_credentials()
    client = TreechatClient(tokens)

    try:
        if username:
            result = client.get_user_by_username(username)
        else:
            # Try /users/me first, fall back to cached user info
            try:
                result = client.get_my_profile()
            except ApiError:
                # /users/me endpoint not available, use cached user
                cached = load_user()
                if cached:
                    click.echo(f"═══ Profile: @{cached.username} (cached) ═══")
                    click.echo(f"User ID: {cached.user_id}")
                    click.echo(f"Note: /users/me endpoint unavailable")
                    return
                raise ApiError("Profile not found")

        # get_my_profile returns {"user": {...}, ...} structure
        user_obj = result.get('user', result)
        username_str = user_obj.get('name') or user_obj.get('username', username or 'me')
        
        click.echo(f"═══ Profile: @{username_str} ═══")
        click.echo(f"Name: {user_obj.get('display_name', user_obj.get('name', 'N/A'))}")
        if not username:
            click.echo(f"Email: {user_obj.get('email', 'N/A')}")
        bio = user_obj.get('bio', '')
        if bio:
            click.echo(f"Bio: {bio}")

        click.echo()
        click.echo(f"Stats:")
        click.echo(f"  Quests: {result.get('quests_count', 0)}")
        click.echo(f"  Answers: {result.get('answers_count', 0)}")
        click.echo(f"  Reputation: {format_sats(result.get('reputation', 0))}")

        created = user_obj.get('created_at', '')
        if created:
            try:
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                click.echo(f"\nMember since: {dt.strftime('%b %Y')}")
            except Exception:
                pass

    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"User not found: {username}" if username else "Profile not found", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command("profile-stats")
@click.argument("username")
def profile_stats(username):
    """Show aggregated stats for a user.

    Usage: treechat profile-stats <username>
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_user_stats(username)

        click.echo(f"═══ Stats: @{username} ═══")

        # Quest stats
        quests = result.get('quests', {})
        click.echo(f"Quests:")
        click.echo(f"  Created: {quests.get('created', 0)}")
        click.echo(f"  Total Answers: {quests.get('total_answers', 0)}")
        click.echo(f"  Total Upvotes: {quests.get('total_upvotes', 0)}")

        # Answer stats
        answers = result.get('answers', {})
        click.echo(f"\nAnswers:")
        click.echo(f"  Posted: {answers.get('posted', 0)}")
        click.echo(f"  Received Upvalue: {format_sats(answers.get('bsv_upvalue_sum', 0))} sats")
        avg = answers.get('avg_upvalue', 0)
        if avg:
            click.echo(f"  Avg Upvalue: {format_sats(int(avg))} sats")

        # Engagement
        engagement = result.get('engagement', {})
        quests_with_answers = engagement.get('quests_with_answers', 0)
        total_quests = engagement.get('total_quests', 0)
        if total_quests > 0:
            pct = int(100 * quests_with_answers / total_quests)
            click.echo(f"\nEngagement:")
            click.echo(f"  Quests with Answers: {quests_with_answers}/{total_quests} ({pct}%)")

        # Top tags
        top_tags = result.get('top_tags', [])
        if top_tags:
            tags_str = " ".join(f"#{tag}" for tag in top_tags[:5])
            click.echo(f"\nTop Tags: {tags_str}")

    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"User not found: {username}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("username")
def follow(username):
    """Follow a user. Usage: treechat follow <username>"""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        user_data = client.get_user_by_username(username)
        user_id = user_data.get('id', '')

        if not user_id:
            click.echo(f"User not found: {username}", err=True)
            sys.exit(1)

        client.follow_user(user_id)
        click.echo(f"✓ Now following @{username}!")

    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"User not found: {username}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("username")
def unfollow(username):
    """Unfollow a user. Usage: treechat unfollow <username>"""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        # First get user to find ID
        user_data = client.get_user_by_username(username)
        user_id = user_data.get('id', '')

        if not user_id:
            click.echo(f"User not found: {username}", err=True)
            sys.exit(1)

        client.unfollow_user(user_id)
        click.echo(f"✓ Unfollowed @{username}!")

    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"User not found: {username}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.group(invoke_without_command=True)
@click.pass_context
def notifications(ctx):
    """Notification commands."""
    if ctx.invoked_subcommand is None:
        # No subcommand given, show notifications list
        ctx.invoke(notifications_list, all_notifs=False, limit=50)


@notifications.command("list")
@click.option("--all", "-a", "all_notifs", is_flag=True, help="Include old notifications")
@click.option("--limit", "-l", default=50, help="Number of notifications to show")
def notifications_list(all_notifs, limit):
    """Show notifications.

    Usage: treechat notifications
           treechat notifications --all
           treechat notifications --limit 10
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        # /notifications endpoint doesn't exist, use /notifications/count
        result = client.get_notifications_count()
        count = result.get('num_noti')
        
        if count is None:
            click.echo("No notifications")
            return
            
        click.echo(f"You have {count} notifications")
        click.echo("(Full notifications list not available via API)")

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@notifications.command("count")
def notifications_count():
    """Show unread notification count.

    Usage: treechat notifications count
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_notifications_count()
        count = result.get('count', 0)

        click.echo(f"{count} unread notification{'s' if count != 1 else ''}")

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@notifications.command("read")
@click.argument("notification_id", required=False)
@click.option("--all", "-a", "all_notifs", is_flag=True, help="Mark all as read")
def notifications_read(notification_id, all_notifs):
    """Mark notifications as read.

    Usage: treechat notifications read <id>
           treechat notifications read --all
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not notification_id and not all_notifs:
        click.echo("Error: Provide a notification ID or use --all", err=True)
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        if all_notifs:
            client.mark_all_notifications_read()
            click.echo("✓ All notifications marked as read!")
        else:
            client.mark_notification_read(notification_id)
            click.echo(f"✓ Notification marked as read!")

    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Notification not found: {notification_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@notifications.command("settings")
def notifications_settings():
    """Show your notification settings.

    Usage: treechat notifications settings
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_notification_settings()

        click.echo(f"═══ Notification Settings ═══")
        
        # Common notification settings
        email_notif = result.get('email_notifications', result.get('email', True))
        push_notif = result.get('push_notifications', result.get('push', True))
        quest_upvote = result.get('quest_upvote', result.get('quest_upvoted', True))
        answer_upvote = result.get('answer_upvote', result.get('answer_upvoted', True))
        new_answer = result.get('new_answer', result.get('answer_posted', True))
        new_follower = result.get('new_follower', result.get('followed', True))
        mention = result.get('mention', result.get('mentioned', True))

        def bool_icon(val):
            return "✓" if val else "✗"

        click.echo(f"  Email Notifications: {bool_icon(email_notif)}")
        click.echo(f"  Push Notifications: {bool_icon(push_notif)}")
        click.echo()
        click.echo(f"  Quest Upvoted: {bool_icon(quest_upvote)}")
        click.echo(f"  Answer Upvoted: {bool_icon(answer_upvote)}")
        click.echo(f"  New Answer: {bool_icon(new_answer)}")
        click.echo(f"  New Follower: {bool_icon(new_follower)}")
        click.echo(f"  Mentioned: {bool_icon(mention)}")
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.group()
def wallet():
    """BSV wallet commands."""
    pass


def truncate_address(addr: str, chars: int = 6) -> str:
    """Truncate a BSV address for display."""
    if len(addr) <= chars * 2 + 3:
        return addr
    return f"{addr[:chars]}***{addr[-chars:]}"


def get_blockchain_balance(address: str) -> tuple:
    """Get blockchain balance from WhatsOnChain API.

    Returns:
        Tuple of (confirmed_sats, unconfirmed_sats)
    """
    import httpx
    try:
        url = f"https://api.whatsonchain.com/v1/bsv/main/address/{address}/balance"
        response = httpx.get(url, timeout=10.0)
        response.raise_for_status()
        data = response.json()
        # WhatsOnChain returns satoshis directly (not BSV)
        confirmed = int(data.get("confirmed", 0))
        unconfirmed = int(data.get("unconfirmed", 0))
        return confirmed, unconfirmed
    except Exception:
        return 0, 0


def is_valid_bsv_address(addr: str) -> bool:
    """Basic BSV address validation."""
    if not addr:
        return False
    # Basic validation: starts with 1, q, or b and is 26-35 chars
    if len(addr) < 26 or len(addr) > 35:
        return False
    if not addr[0] in "1qzb":
        return False
    return addr.replace("", "").replace("O", "").replace("l", "").replace("I", "").isalnum()


@wallet.command("address")
def wallet_address():
    """Show your BSV wallet address."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.ensure_wallet()
        address = result.get("address", "")
        click.echo(f"Address: {address}")
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@wallet.command("balance")
def wallet_balance():
    """Show your BSV wallet balance."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        # Get Treechat balance
        balance_result = client.get_bsv_balance()
        treechat_sats = balance_result.get("balance_satoshis", 0)
        balance_bsv = balance_result.get("balance", 0)

        # Get blockchain balance via WhatsOnChain
        address_result = client.get_bsv_address()
        address = address_result.get("address", "")

        confirmed, unconfirmed = get_blockchain_balance(address)

        click.echo(f"Blockchain: {format_sats(confirmed)} sats (confirmed)")
        click.echo(f"Unconfirmed: {format_sats(unconfirmed)} sats")
        click.echo(f"Treechat Net: {format_sats(treechat_sats)} sats")

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@wallet.command("tax")
def wallet_tax():
    """Show Treechat tax calculation."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        # Get balance info
        balance_result = client.get_bsv_balance()
        received = balance_result.get("received", 0)
        given = balance_result.get("given", 0)
        net = balance_result.get("net", 0)

        # If we don't have received/given, try to calculate from address info
        if received == 0 or given == 0:
            address_result = client.get_bsv_address()
            # Fallback: just show net
            if received == 0:
                received = net

        # Calculate tax (19% of received)
        if received > 0:
            tax = int(received * 0.19)
            actual_net = received - given - tax if given else received - tax
        else:
            tax = int(net * 0.19)
            actual_net = net - tax

        click.echo("Treechat Tax Calculation:")
        click.echo(f"  Received: {format_sats(received)} sats")
        click.echo(f"  Given: {format_sats(given)} sats")
        click.echo(f"  Net: {format_sats(net)} sats")
        click.echo()
        click.echo(f"  Platform Fee: ~{format_sats(tax)} sats (19%)")
        click.echo(f"  Actual Net after Tax: {format_sats(actual_net)} sats")

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@wallet.command("send")
@click.argument("address")
@click.argument("satoshis", type=int)
def wallet_send(address, satoshis):
    """Send BSV to an address.

    Usage: treechat wallet send <address> <satoshis>
    Example: treechat wallet send 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa 1000000
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    # Validate address
    if not is_valid_bsv_address(address):
        click.echo(f"Invalid BSV address format: {address}", err=True)
        sys.exit(1)

    # Validate amount
    if satoshis <= 0:
        click.echo(f"Error: Amount must be positive (in Satoshis)", err=True)
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.send_bsv(address, satoshis)

        txid = result.get("txid", "")
        click.echo(f"✓ Sent {format_sats(satoshis)} sats to {truncate_address(address)}")
        click.echo(f"  TX: {txid}")

    except ApiError as e:
        err_msg = str(e)
        if "insufficient" in err_msg.lower():
            click.echo(f"Insufficient balance", err=True)
        elif "404" in err_msg:
            click.echo(f"Wallet not found", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@wallet.command()
def wallet_cmd():
    """Show complete wallet information."""
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        # Get address
        address_result = client.ensure_wallet()
        address = address_result.get("address", "")
        truncated = truncate_address(address)

        # Get blockchain balance via WhatsOnChain
        confirmed, unconfirmed = get_blockchain_balance(address)

        # Get Treechat balance
        balance_result = client.get_bsv_balance()
        received = balance_result.get("received", 0)
        given = balance_result.get("given", 0)
        net = balance_result.get("net", 0)

        # Calculate tax (19% of received)
        if received > 0:
            tax = int(received * 0.19)
        else:
            tax = int(net * 0.19)

        can_send = "ja" if confirmed >= 1000 else "nein"

        click.echo(f"Wallet: {address}")
        click.echo(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        click.echo(f"Blockchain (WhatsOnChain):")
        click.echo(f"  Confirmed:  {format_sats(confirmed)} sats  ✓")
        click.echo(f"  Unconfirmed: {format_sats(unconfirmed)} sats")
        click.echo()
        click.echo(f"Treechat (Platform):")
        click.echo(f"  Received:    {format_sats(received)} sats")
        click.echo(f"  Given:       {format_sats(given)} sats")
        click.echo(f"  Net:         {format_sats(net)} sats")
        click.echo()
        click.echo(f"Treechat Tax: ~{format_sats(tax)} sats (19%)")
        click.echo(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        click.echo(f"Send: {can_send}")

    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.group()
def config():
    """Manage Treechat configuration."""
    pass


@config.command("show")
def config_show():
    """Show current configuration."""
    cred_path = get_credentials_path()

    click.echo(f"Config: {cred_path}")

    if not cred_path.exists():
        click.echo("Not logged in (no credentials file).")
        return

    try:
        tokens = load_credentials()
        user = load_user()

        if tokens:
            click.echo()
            click.echo("[auth]")
            click.echo(f"  access_token: ✓ (hidden)")
            click.echo(f"  client: {tokens.client}")
            click.echo(f"  expiry: {tokens.expiry}")
            click.echo(f"  uid: {tokens.uid}")

        if user:
            click.echo()
            click.echo("[user]")
            click.echo(f"  user_id: {user.user_id}")
            click.echo(f"  username: {user.username}")
            click.echo(f"  email: {user.email}")

    except ConfigError as e:
        click.echo(f"Error reading config: {e}", err=True)
        sys.exit(1)


# ========== Phase 2: Profile Edit ==========

@cli.command(name="profile-edit")
@click.option("--name", "-n", help="New display name")
@click.option("--bio", "-b", help="New bio text")
def profile_edit(name, bio):
    """Edit your profile.

    Usage: treechat profile-edit [-n <name>] [-b <bio>]

    Examples:
      treechat profile-edit -n "John Doe" -b "BSV enthusiast"
      treechat profile-edit --name "John" --bio "Hello world"
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    if not name and not bio:
        click.echo("Error: Provide at least --name or --bio", err=True)
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.update_my_profile(display_name=name, bio=bio)
        
        click.echo(f"✓ Profile updated!")
        if name:
            click.echo(f"  Name: {name}")
        if bio:
            click.echo(f"  Bio: {bio}")
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ========== Phase 2: User Block/Unblock ==========

@cli.group()
def user():
    """User management commands."""
    pass


@user.command(name="block")
@click.argument("user_id")
def user_block(user_id):
    """Block a user.

    Usage: treechat user block <user_id>

    Examples:
      treechat user block abc123def456
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.block_user(user_id)
        
        click.echo(f"✓ User blocked!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"User not found: {user_id}", err=True)
        elif "403" in err_msg or "forbidden" in err_msg.lower():
            click.echo(f"Error: Cannot block this user", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@user.command(name="unblock")
@click.argument("user_id")
def user_unblock(user_id):
    """Unblock a user.

    Usage: treechat user unblock <user_id>

    Examples:
      treechat user unblock abc123def456
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.unblock_user(user_id)
        
        click.echo(f"✓ User unblocked!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"User not found or not blocked: {user_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@user.command(name="blocked")
def user_blocked():
    """List blocked users.

    Usage: treechat user blocked
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_blocked_users()
        users = result.get('users', [])

        if not users:
            click.echo("No blocked users.")
            return

        click.echo(f"═══ Blocked Users ({len(users)}) ═══")
        for u in users:
            username = u.get('username', 'unknown')
            u_id = u.get('id', '')
            name = u.get('display_name', '')
            click.echo(f"  @{username} (ID: {u_id[:8]}...)")
            if name:
                click.echo(f"    Name: {name}")
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ========== Phase 2: Bookmarks ==========

@cli.group()
def bookmark():
    """Bookmark commands."""
    pass


@bookmark.command(name="list")
@click.option("--limit", "-l", default=50, help="Number of results")
@click.option("--offset", "-o", default=0, help="Offset for pagination")
def bookmark_list(limit, offset):
    """List your bookmarked quests.

    Usage: treechat bookmark list [-l limit] [-o offset]
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_bookmarks(limit=limit, offset=offset)
        quests = result.get('quests', [])
        meta = result.get('meta', {})

        if not quests:
            click.echo("No bookmarked quests.")
            return

        total = meta.get('total', len(quests))
        click.echo(f"═══ Bookmarks ({len(quests)} of {total}) ═══")
        
        for q in quests:
            title = q.get('title', 'Untitled')[:50]
            content = q.get('content', '')[:60]
            author = q.get('username', 'unknown')
            q_id = q.get('id', '')
            created = time_ago(q.get('created_at', ''))
            click.echo(f"  [{q_id[:8]}...] {title}")
            click.echo(f"    by @{author} • {created}")
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@bookmark.command(name="add")
@click.argument("quest_id")
def bookmark_add(quest_id):
    """Bookmark a quest.

    Usage: treechat bookmark add <quest_id>

    Examples:
      treechat bookmark add abc123def456
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.add_bookmark(quest_id)
        
        click.echo(f"✓ Quest bookmarked!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@bookmark.command(name="remove")
@click.argument("quest_id")
def bookmark_remove(quest_id):
    """Remove bookmark from a quest.

    Usage: treechat bookmark remove <quest_id>

    Examples:
      treechat bookmark remove abc123def456
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.remove_bookmark(quest_id)
        
        click.echo(f"✓ Bookmark removed!")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Bookmark not found for quest: {quest_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ========== Phase 2: Quest Drafts ==========

@cli.group()
def quest_draft():
    """Quest draft commands."""
    pass


QUEST_DRAFT_FILE = ".treechat_quest_draft.json"


@quest_draft.command(name="save")
@click.argument("title")
@click.option("--content", "-c", required=True, help="Quest content")
def quest_draft_save(title, content):
    """Save a quest draft locally.

    Usage: treechat quest draft save <title> -c <content>

    Examples:
      treechat quest draft save "My Question" -c "What is Bitcoin?"
    """
    import json
    import os

    draft = {
        "title": title,
        "content": content,
        "saved_at": datetime.now().isoformat()
    }

    try:
        with open(QUEST_DRAFT_FILE, 'w') as f:
            json.dump(draft, f, indent=2)
        
        click.echo(f"✓ Quest draft saved!")
        click.echo(f"  Title: {title}")
        
    except IOError as e:
        click.echo(f"Error saving draft: {e}", err=True)
        sys.exit(1)


@quest_draft.command(name="load")
def quest_draft_load():
    """Load and display saved quest draft.

    Usage: treechat quest draft load
    """
    import json

    if not os.path.exists(QUEST_DRAFT_FILE):
        click.echo("No saved quest draft found.")
        sys.exit(1)

    try:
        with open(QUEST_DRAFT_FILE, 'r') as f:
            draft = json.load(f)

        title = draft.get('title', 'Untitled')
        content = draft.get('content', '')
        saved_at = draft.get('saved_at', '')

        click.echo(f"═══ Quest Draft ═══")
        click.echo(f"Title: {title}")
        click.echo(f"Saved: {saved_at}")
        click.echo()
        click.echo(f"Content:")
        click.echo(content)
        
    except (IOError, json.JSONDecodeError) as e:
        click.echo(f"Error loading draft: {e}", err=True)
        sys.exit(1)


@quest_draft.command(name="clear")
def quest_draft_clear():
    """Clear saved quest draft.

    Usage: treechat quest draft clear
    """
    import os

    if not os.path.exists(QUEST_DRAFT_FILE):
        click.echo("No saved quest draft to clear.")
        return

    try:
        os.remove(QUEST_DRAFT_FILE)
        click.echo("✓ Quest draft cleared!")
        
    except IOError as e:
        click.echo(f"Error clearing draft: {e}", err=True)
        sys.exit(1)


# ========== Phase 2: Answer Drafts ==========

@cli.group()
def answer_draft():
    """Answer draft commands."""
    pass


ANSWER_DRAFT_FILE = ".treechat_answer_draft.json"


@answer_draft.command(name="save")
@click.argument("quest_id")
@click.option("--content", "-c", required=True, help="Answer content")
def answer_draft_save(quest_id, content):
    """Save an answer draft locally.

    Usage: treechat answer draft save <quest_id> -c <content>

    Examples:
      treechat answer draft save abc123 -c "This is my answer..."
    """
    import json
    import os

    draft = {
        "quest_id": quest_id,
        "content": content,
        "saved_at": datetime.now().isoformat()
    }

    try:
        with open(ANSWER_DRAFT_FILE, 'w') as f:
            json.dump(draft, f, indent=2)
        
        click.echo(f"✓ Answer draft saved!")
        click.echo(f"  Quest ID: {quest_id[:8]}...")
        
    except IOError as e:
        click.echo(f"Error saving draft: {e}", err=True)
        sys.exit(1)


@answer_draft.command(name="load")
def answer_draft_load():
    """Load and display saved answer draft.

    Usage: treechat answer draft load
    """
    import json

    if not os.path.exists(ANSWER_DRAFT_FILE):
        click.echo("No saved answer draft found.")
        sys.exit(1)

    try:
        with open(ANSWER_DRAFT_FILE, 'r') as f:
            draft = json.load(f)

        quest_id = draft.get('quest_id', '')
        content = draft.get('content', '')
        saved_at = draft.get('saved_at', '')

        click.echo(f"═══ Answer Draft ═══")
        click.echo(f"Quest ID: {quest_id}")
        click.echo(f"Saved: {saved_at}")
        click.echo()
        click.echo(f"Content:")
        click.echo(content)
        
    except (IOError, json.JSONDecodeError) as e:
        click.echo(f"Error loading draft: {e}", err=True)
        sys.exit(1)


@answer_draft.command(name="clear")
def answer_draft_clear():
    """Clear saved answer draft.

    Usage: treechat answer draft clear
    """
    import os

    if not os.path.exists(ANSWER_DRAFT_FILE):
        click.echo("No saved answer draft to clear.")
        return

    try:
        os.remove(ANSWER_DRAFT_FILE)
        click.echo("✓ Answer draft cleared!")
        
    except IOError as e:
        click.echo(f"Error clearing draft: {e}", err=True)
        sys.exit(1)


# ========== Phase 2: Media Gallery ==========

@cli.group()
def media():
    """Media gallery commands."""
    pass


@media.command(name="list")
@click.option("--limit", "-l", default=50, help="Number of results")
@click.option("--offset", "-o", default=0, help="Offset for pagination")
def media_list(limit, offset):
    """List your uploaded media.

    Usage: treechat media list [-l limit] [-o offset]
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_my_media(limit=limit, offset=offset)
        media_items = result.get('media', result.get('items', []))
        meta = result.get('meta', {})

        if not media_items:
            click.echo("No media uploaded yet.")
            return

        total = meta.get('total', len(media_items))
        click.echo(f"═══ Media Gallery ({len(media_items)} of {total}) ═══")
        
        for m in media_items:
            media_id = m.get('id', '')
            media_type = m.get('type', 'unknown')
            url = m.get('url', '')
            caption = m.get('caption', '')
            created = time_ago(m.get('created_at', ''))
            
            click.echo(f"  [{media_id[:8]}...] {media_type.upper()}")
            click.echo(f"    URL: {url}")
            if caption:
                caption_short = caption[:50] + "..." if len(caption) > 50 else caption
                click.echo(f"    Caption: {caption_short}")
            click.echo(f"    Uploaded: {created}")
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ========== Phase 3: Quest Tags (FUNCTIONAL) ==========

@quest.group(name="tag")
def quest_tag():
    """Quest tag commands."""
    pass


@quest_tag.command(name="list")
@click.argument("quest_id")
def quest_tag_list(quest_id):
    """List tags for a quest.

    Usage: treechat quest tag list <quest_id>
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.get_quest_tags(quest_id)
        tags = result.get('tags', [])

        if not tags:
            click.echo(f"No tags for quest {quest_id[:8]}...")
            return

        click.echo(f"═══ Tags for Quest {quest_id[:8]}... ═══")
        tags_str = " ".join(f"#{tag}" for tag in tags)
        click.echo(tags_str)
        
        client.close()
        
    except ApiError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@quest_tag.command(name="add")
@click.argument("quest_id")
@click.argument("tag")
def quest_tag_add(quest_id, tag):
    """Add a tag to a quest.

    Usage: treechat quest tag add <quest_id> <tag>

    Examples:
      treechat quest tag add abc123 bitcoin
      treechat quest tag add abc123 "smart-contract"
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    # Clean tag - remove # if provided
    tag = tag.lstrip('#')

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.add_quest_tag(quest_id, tag)
        
        click.echo(f"✓ Tag added!")
        click.echo(f"  Quest: {quest_id[:8]}...")
        click.echo(f"  Tag: #{tag}")
        
        # Show updated tags if available
        if 'tags' in result:
            click.echo(f"  All tags: {' '.join(f'#{t}' for t in result['tags'])}")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@quest_tag.command(name="remove")
@click.argument("quest_id")
@click.argument("tag")
def quest_tag_remove(quest_id, tag):
    """Remove a tag from a quest.

    Usage: treechat quest tag remove <quest_id> <tag>

    Examples:
      treechat quest tag remove abc123 bitcoin
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    # Clean tag - remove # if provided
    tag = tag.lstrip('#')

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        result = client.remove_quest_tag(quest_id, tag)
        
        click.echo(f"✓ Tag removed!")
        click.echo(f"  Quest: {quest_id[:8]}...")
        click.echo(f"  Tag: #{tag}")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ========== Phase 3: Quest Pin (FUNCTIONAL) ==========

@quest.command(name="pin")
@click.argument("quest_id")
def quest_pin(quest_id):
    """Pin a quest to the top of the feed.

    Usage: treechat quest pin <quest_id>

    Examples:
      treechat quest pin abc123def456
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.pin_quest(quest_id)
        
        click.echo(f"✓ Quest pinned!")
        click.echo(f"  ID: {quest_id[:8]}...")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "403" in err_msg or "forbidden" in err_msg.lower():
            click.echo(f"Error: Not authorized to pin this quest", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@quest.command(name="unpin")
@click.argument("quest_id")
def quest_unpin(quest_id):
    """Unpin a quest.

    Usage: treechat quest unpin <quest_id>

    Examples:
      treechat quest unpin abc123def456
    """
    if not is_logged_in():
        click.echo("Not logged in. Run 'treechat login' first.")
        sys.exit(1)

    try:
        tokens = load_credentials()
        client = TreechatClient(tokens)

        client.unpin_quest(quest_id)
        
        click.echo(f"✓ Quest unpinned!")
        click.echo(f"  ID: {quest_id[:8]}...")
        
        client.close()
        
    except ApiError as e:
        err_msg = str(e)
        if "404" in err_msg:
            click.echo(f"Quest not found: {quest_id}", err=True)
        elif "403" in err_msg or "forbidden" in err_msg.lower():
            click.echo(f"Error: Not authorized to unpin this quest", err=True)
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def main():
    """Entry point for the CLI."""
    cli()



if __name__ == "__main__":
    main()
