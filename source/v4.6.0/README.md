# Retro Relay Online 4.1.0 Phoenix Edition Preview

Cumulative v3.7–v4.1 cycle based on the v3.6 preview (Windows verification not supplied). Earlier features retained:

- v0.7: five free palettes, per-preference-profile local PNG/JPEG wallpaper (512 KiB limit), native UI and local hub styling. No animation, theme marketplace or third-party site recoloring.
- v0.8: optional top-level HTTP, IP and internationalized hostname warnings; unsupported navigation schemes and embedded credentials blocked. Existing isolated mail policy retained. Not a phishing reputation service or security audit. Browser TLS and CORS protections are not disabled.
- v0.9: manual freeze of eligible inactive, nonprivate, nonmail, nonaudible, nonloading tabs; resume on selection. Advisory resource profiles retained; no hard RAM or CPU cap. Existing diagnostics retained.
- v1.0: PowerShell installer and optional PyInstaller onedir executable build script. No precompiled binary or native setup installer included. The executable relies on the installed preview and original components at their configured paths.
- v1.1: workspace center opens separate hub tabs and original app adapters; saved local preferences. Not a source-level fusion, authenticated account system or isolated user profiles. Mail uses the existing local preview, not a new public mail service.

## Fusion additions
- v1.2: Gaming directory links, local title library with progress labels. No store account synchronization or live news feed.
- v1.3: Anime directory with studio and publisher links, local watchlist. No catalog API or live release feed.
- v1.4: Create, edit and delete local unsent drafts. No SMTP, IMAP, attachments or new inbox implementation. Drafts are plaintext and not synchronized with the original mail preview.
- v1.5: Named saved regular web sessions, restore to new tabs, search provider preference. Private and mail tabs excluded. URLs can contain personal data; local sessions are not encrypted.
- v1.6: Native Fusion Center and profile-scoped SQLite collections. Profiles are not authenticated security boundaries.

## Windows
Extract into C:\RetroRelayOnline\Build410. Run Install.ps1 from that directory. Existing original Gaming, Anime and Mail installations are required. The installer creates a timestamped preview and runs cumulative tests before opening the UI. The foundation preferences database is shared with earlier previews; browser history and cookies remain installation-specific. Workspace backups now include local drafts, libraries and saved URLs in plaintext, but not wallpaper files. Do not enter sensitive content or share these backups. No personal data should be published.

Run Build-Executable.ps1 from the installed preview to build an optional GUI executable. The executable is not portable by itself. After successful tests, run Publish.ps1 from the extracted source directory to publish the allowlisted public files only. Requires a clean main branch and configured origin. Neither script is verified on Windows by the package author.

## Verification
See current test results below. Python syntax validated. Qt GUI, Windows installer, executable generation, original component launch, mail functionality, tab lifecycle behavior, and multimedia compatibility require live Windows verification. No stable release designation yet.

## v2.1 Ascension preview (milestones 1.7–2.1)
Open the Ascension toolbar button for manually entered gaming and anime release dates, encrypted local notes, manual regular-tab checkpoints and disk diagnostics. No live release feed or account sync. Encrypted notes are separate from older plaintext drafts; these are not migrated or deleted. Scrypt with a fresh random salt derives a Fernet key from a user passphrase. Lost passphrases cannot be recovered. Notes may be visible in memory while unlocked; the database and backups still contain other plaintext information. No SMTP/IMAP, attachment processing, automated crash recovery, or hard CPU/RAM limits are provided by this update. Recovery saves regular URLs only (which can contain sensitive query strings), and is explicit rather than automatic. Windows GUI and executable build require local verification.

## Nexus (2.2–2.6)
Open Nexus on the toolbar. Existing Fusion collections can now be filtered by title/status/category and marked as favorites. Three additional free palettes supplement existing local wallpaper support. Mail settings store email and hostnames only (plaintext, no credentials, no connection). The separate encrypted file vault stores authenticated encrypted copies of files up to 5 MiB each; originals remain untouched, filenames encrypted, exports are plaintext and never overwrite existing files. No malware scanning, attachment sending or linking to drafts. Passphrases cannot be recovered. Regular downloads are tracked in memory (last 200 entries), private/mail downloads excluded. Local preference profiles are not security boundaries; browser cookies are still shared. No live catalog integration or standalone installer.

69 automated non-GUI tests passed in the development environment; syntax validated. Windows GUI, download signals and live integration remain untested.

## Horizon (2.7–3.1)
- 2.7: Search four gaming/anime platform websites using encoded search links; update progress of existing Fusion library items. These are website shortcuts, not API integration or synchronized game accounts. Remote search results and availability require live testing.
- 2.8: Per-workspace Cover, Contain and Tile wallpaper fit modes. Existing local PNG/JPEG limit remains; the setting applies to local hubs, not arbitrary websites. No bundled anime artwork or animation.
- 2.9: Export existing local unsent drafts to plaintext .eml files without overwriting existing files. MIME serialization and header injection checks included. No sending, receiving, authentication, or attachments added; exported files can contain private data.
- 3.0: Movable tabs, Ctrl+L/T/W/F/Tab shortcuts and text search in regular or private web pages (not mail). Existing manual recovery checkpoints remain.
- 3.1: Horizon Center with workspace collection counts and access to new tools. Counts refresh on reopening. No resource benchmarks or hard caps added.

80 cumulative non-GUI tests passed in the development environment. Syntax checked. Windows UI, keyboard shortcuts, installer and live platform searches remain unverified for this build. Previous versions and databases are retained; browser cookies/history are installation-specific, workspace preferences shared. Close previous previews before installing. Publish only after successful local testing.

## Evolution (3.2–3.6)
- 3.2: Workspace-specific HTTPS gaming shortcuts, add/open/remove.
- 3.3: Anime shortcuts and five wallpaper alignment positions on local hubs.
- 3.4: Per-account IMAP implicit TLS port and SMTP port/mode configuration only; no credentials, TLS handshake, sending or receiving.
- 3.5: Reopen up to 20 recently closed regular HTTP(S) tabs (Ctrl+Shift+T), in memory only; excluded private/mail tabs; cleared on workspace switch.
- 3.6: Evolution Center and current tab counts. No resource benchmarks or hard limits.
Windows GUI and installer, original apps and live service integration remain unverified. Existing plaintext data remains plaintext.

91 cumulative non-GUI tests passed; Python syntax verified.

## Phoenix (3.7–4.1)
- 3.7: Local gaming ratings and plaintext notes for existing collection entries.
- 3.8: Anime ratings and notes plus two free palettes (ten total).
- 3.9: User-confirmed IMAP implicit TLS and SMTP implicit TLS/STARTTLS connection probes in a worker thread. Default certificate and hostname verification; TLS 1.2 minimum. No login, send or receive. Network checks may take longer than the socket timeout due to DNS or multiple protocol steps.
- 4.0: Duplicate a regular web tab with Ctrl+Shift+D; private and mail tabs excluded.
- 4.1: Phoenix Center and local workspace counts. No hard resource caps.
Windows GUI and live mail probes remain unverified. Local ratings and notes are plaintext.

103 cumulative automated non-GUI tests passed in the development environment; mock TLS tests do not establish live connectivity.

## Vanguard Edition 4.6.0 (chapter 1 of the new 20-chapter roadmap)
- 4.2: Local gaming goal tracker, editable completed/total values.
- 4.3: Anime episode tracker and two additional free palettes (12 total).
- 4.4: Explicit IMAP/SMTP authentication check with TLS 1.2 minimum, hostname/certificate verification and masked password prompt. Credentials are not saved; Python memory is not securely erased. OAuth, mail sending and mailbox retrieval are not implemented. Use a trusted provider and an app password if supported.
- 4.5: Local file SHA-256 calculation and workspace-scoped session download totals. Hashing alone is not malware detection or signature verification.
- 4.6: Vanguard Center and cumulative automated regression suite.

117 automated tests passed in the development environment. Authentication tests mock servers; real provider authentication and Windows GUI are unverified. The existing installation dependencies and shared workspace database remain; browser storage is specific to each installation. No earlier installation is overwritten. Publish.ps1 publishes only allowlisted source files after local validation; it does not publish user data.
