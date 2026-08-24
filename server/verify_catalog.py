"""CLI for the CATALOG.md §3 verification protocol.

Operator-facing only. Lets us:

* See the verification status of every entry
* Run the §3.1 contact-verification probe
* Preview or send a pilot deletion request
* Print the assembled message for any (slug, fake-user) pair

Defaults are SAFE: every command runs in dry-run mode unless --live is passed,
and --live also requires --confirm to avoid finger-slip sends.

Usage examples:

    python verify_catalog.py list
    python verify_catalog.py list --status unverified
    python verify_catalog.py show spotify
    python verify_catalog.py probe spotify --as Operator
    python verify_catalog.py pilot spotify --name "Test User" \\
        --email test@privacy-ghost.local --id testuser123
    python verify_catalog.py pilot spotify --live --confirm \\
        --name "..." --email ... --id ...
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table

# Make the package importable when running from server/
sys.path.insert(0, str(Path(__file__).resolve().parent))

from privacy_ghost.catalog import (  # noqa: E402
    Catalog,
    CatalogError,
    ServiceEntry,
    load_catalog,
)
from privacy_ghost.mailer import (  # noqa: E402
    Mailer,
    MailerError,
    VerificationGateError,
    render_eml_preview,
)
from privacy_ghost.settings import Settings, get_settings  # noqa: E402
from privacy_ghost.submission import (  # noqa: E402
    UserRequestInput,
    assemble,
    assemble_probe,
)


console = Console()


def _load(settings: Settings) -> Catalog:
    try:
        return load_catalog(settings.catalog_path, settings.catalog_schema_path)
    except CatalogError as exc:
        console.print(f"[bold red]Catalog load failed:[/]\n{exc}")
        sys.exit(2)


def _require_entry(catalog: Catalog, slug: str) -> ServiceEntry:
    entry = catalog.by_slug(slug)
    if entry is None:
        console.print(f"[bold red]Unknown slug:[/] {slug}")
        sys.exit(2)
    return entry


@click.group()
@click.pass_context
def cli(ctx: click.Context) -> None:
    """Privacy Ghost catalog verification CLI."""
    settings = get_settings()
    ctx.ensure_object(dict)
    ctx.obj["settings"] = settings
    ctx.obj["catalog"] = _load(settings)


@cli.command("list")
@click.option(
    "--status",
    "status_filter",
    type=click.Choice(
        ["all", "unverified", "contact_verified", "pilot_passed",
         "launch_ready", "launch_blocked"],
    ),
    default="all",
)
@click.pass_context
def list_cmd(ctx: click.Context, status_filter: str) -> None:
    """List every catalog entry with status."""
    catalog: Catalog = ctx.obj["catalog"]

    table = Table(
        title=f"Privacy Ghost catalog v{catalog.version} "
              f"({len(catalog.entries)} entries)",
        show_lines=False,
    )
    table.add_column("Slug", style="cyan", no_wrap=True)
    table.add_column("Name")
    table.add_column("Category")
    table.add_column("Mechanism")
    table.add_column("SLA", justify="right")
    table.add_column("Status")

    style_for = {
        "unverified": "white",
        "contact_verified": "yellow",
        "pilot_passed": "blue",
        "launch_ready": "green",
        "launch_blocked": "red",
    }

    for e in catalog.entries:
        if status_filter != "all" and e.verification_status != status_filter:
            continue
        table.add_row(
            e.slug,
            e.name,
            e.category,
            e.deletion_mechanism,
            str(e.response_sla_days),
            f"[{style_for[e.verification_status]}]{e.verification_status}[/]",
        )

    console.print(table)


@cli.command("show")
@click.argument("slug")
@click.option("--name", default="Sample User",
              help="Stand-in user name for preview only.")
@click.option("--email", default="sample@privacy-ghost.local",
              help="Stand-in user email for preview only.")
@click.option("--id", "ident", multiple=True, default=(),
              help="Account identifier(s) — repeatable.")
@click.pass_context
def show_cmd(
    ctx: click.Context,
    slug: str,
    name: str,
    email: str,
    ident: tuple[str, ...],
) -> None:
    """Print the assembled outbound message for a (slug, user) pair. Never sends."""
    catalog: Catalog = ctx.obj["catalog"]
    settings: Settings = ctx.obj["settings"]
    entry = _require_entry(catalog, slug)

    if entry.deletion_mechanism == "in_account_only":
        console.print(
            f"[yellow]{entry.slug}[/] is [bold]in_account_only[/] — "
            "no outbound message is built; the user is coached to act in-app."
        )
        return

    submission = assemble(
        entry,
        UserRequestInput(
            full_name=name,
            primary_email=email,
            account_identifiers=ident,
            pseudonym_id="preview",
        ),
    )

    console.rule(f"{entry.name} ({entry.slug})")
    console.print(
        f"[bold]Mechanism:[/] {entry.deletion_mechanism}\n"
        f"[bold]Recipient:[/] {submission.recipient}"
        + (" [yellow](web form)[/]" if submission.is_web_form else "")
        + f"\n[bold]Correlation ID:[/] {submission.correlation_id}\n"
    )
    console.rule("Raw .eml preview")
    console.print(render_eml_preview(submission, settings.mail_from))


@cli.command("probe")
@click.argument("slug")
@click.option("--live", is_flag=True, default=False,
              help="Actually send the probe. Requires --confirm.")
@click.option("--confirm", is_flag=True, default=False,
              help="Required alongside --live.")
@click.pass_context
def probe_cmd(ctx: click.Context, slug: str, live: bool, confirm: bool) -> None:
    """Send (or dry-run) the §3.1 'is this still the right contact?' probe."""
    catalog: Catalog = ctx.obj["catalog"]
    settings: Settings = ctx.obj["settings"]
    entry = _require_entry(catalog, slug)

    if entry.deletion_mechanism == "in_account_only" or not entry.privacy_contact:
        console.print(
            f"[yellow]{entry.slug}[/] has no privacy contact — probe not applicable."
        )
        return

    submission = assemble_probe(entry, settings.mail_from)
    mailer = _build_mailer(settings, live, confirm)
    try:
        result = mailer.send(submission, entry)
    except (MailerError, VerificationGateError) as exc:
        console.print(f"[bold red]{exc}[/]")
        sys.exit(1)

    _print_send_result(result, label="probe")


@cli.command("pilot")
@click.argument("slug")
@click.option("--name", required=True)
@click.option("--email", required=True)
@click.option("--id", "ident", multiple=True, default=())
@click.option("--live", is_flag=True, default=False)
@click.option("--confirm", is_flag=True, default=False)
@click.pass_context
def pilot_cmd(
    ctx: click.Context,
    slug: str,
    name: str,
    email: str,
    ident: tuple[str, ...],
    live: bool,
    confirm: bool,
) -> None:
    """Run (or dry-run) a single pilot deletion submission."""
    catalog: Catalog = ctx.obj["catalog"]
    settings: Settings = ctx.obj["settings"]
    entry = _require_entry(catalog, slug)

    if entry.deletion_mechanism == "in_account_only":
        console.print(
            f"[yellow]{entry.slug}[/] is in_account_only — no submission built."
        )
        sys.exit(0)

    submission = assemble(
        entry,
        UserRequestInput(
            full_name=name,
            primary_email=email,
            account_identifiers=ident,
            pseudonym_id="pilot",
        ),
    )
    mailer = _build_mailer(settings, live, confirm)
    try:
        result = mailer.send(submission, entry)
    except (MailerError, VerificationGateError) as exc:
        console.print(f"[bold red]{exc}[/]")
        sys.exit(1)

    _print_send_result(result, label="pilot")


# ── helpers ───────────────────────────────────────────────────
def _build_mailer(settings: Settings, live: bool, confirm: bool) -> Mailer:
    if live:
        if not confirm:
            console.print(
                "[bold red]--live requires --confirm.[/] "
                "Refusing to send without an explicit confirmation flag."
            )
            sys.exit(2)
        if settings.mode != "prod":
            console.print(
                "[bold red]--live can only run when PG_MODE=prod.[/] "
                "Current mode is dev (dry-run only)."
            )
            sys.exit(2)
    return Mailer(settings)


def _print_send_result(result, label: str) -> None:
    if result.dry_run:
        console.print(
            f"[green]{label} (dry-run) OK[/] — correlation_id="
            f"{result.correlation_id}\n  artifact: {result.artifact_path}"
        )
    else:
        console.print(
            f"[green]{label} sent[/] — correlation_id="
            f"{result.correlation_id}\n  smtp: {result.smtp_response}"
        )


if __name__ == "__main__":
    cli(obj={})
