# Retro Relay Online 200.0.0 Infinity Edition — integration preview

This is a direct cumulative upgrade from Genesis Prime v16.1.0, not implementation of every intermediate milestone. Earlier README sections below describe the inherited previews.

## Infinity changes
- Consolidated navigation menus retain earlier management centers; Infinity Center and Ctrl+Shift+I provide access to major tools.
- Read-only database health and aggregate data inventory. Backup recovery drill authenticates and validates a Genesis backup in memory without creating a plaintext file. It does not replace the live database.
- SHA-256 source consistency manifest checked before install and publication. This detects mismatches against the manifest, not malicious modification of both code and manifest. The package is unsigned; use a trusted distribution channel. Git attributes preserve LF source bytes.
- Release comparison now uses the current version. Two new free palettes (24 total).
- Original Windows component dependencies remain necessary. Live provider authentication, complete database replacement, authenticated workspace isolation, extension execution, automatic signed updates, cloud sync, VPN, mobile and cross-platform packaging, commercial readiness and full intermediate roadmap remain unimplemented or unverified.
- 193 non-GUI tests passed locally; Windows GUI, PowerShell execution and GitHub publication not verified.

---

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

## Titan v6.6.0 cumulative preview
Adds manual game playtime and CSV export, two free palettes, explicit SMTP sending with one optional bounded attachment, read-only IMAP header retrieval (up to 20), backup integrity inspection, workspace domain blocking for top-level navigation, system CPU/RAM and process tree RSS monitoring, and manual gaming mode using existing tab freezing. No account authentication for local workspaces, database restore, phishing reputation service, automatic resource caps, provider OAuth or live provider testing. Domain blocking is not a network firewall. Mail tests use mocks. The 20-milestone scope is partially implemented; unfinished objectives are not represented as complete. Windows GUI requires testing. Existing original applications are required by Install.ps1.

## Sentinel v8.6.0 cumulative preview
- Apex: case-insensitive workspace gaming library search, with links to existing entries.
- Eclipse: anime library search and two additional free palettes (16 total).
- Nova: manually entered gaming/anime releases due within seven days, persistent dismissal per workspace. No background notification service or live release feed.
- Sentinel: optional top-level HTTPS-only browsing, offline URL heuristics and SHA-256 comparison against a user-provided trusted digest. Does not block subresource HTTP, guarantee website safety, detect malware, or authenticate software publishers.
- Sentinel Center integrates the controls. Existing Titan features retained. 143 non-GUI automated tests passed in the development environment. Windows, GUI and live providers remain unverified. This is a partial implementation of the 20-milestone scope; live gaming integration, animated themes, automatic signed updates, phishing reputation and new mail security controls are not completed.

## Quantum v10.6.0 cumulative preview
- Odyssey: workspace-scoped task manager (create, complete, reopen and delete), regular-tab picker, Ctrl+Shift+Q opens Quantum Center.
- Legacy: versioned JSON gaming/anime collection transfer, 1 MiB and 1000-entry limit, whole-document validation, transactional import, duplicate preservation and exclusive export. Plaintext URLs may contain sensitive information. No mail, passwords, history, ratings, tags or playtime exported. This is not a full backup or database restoration feature.
- Ultimate: unified center links to existing Fusion, Titan and Sentinel controls and counts workspace data; two free palettes (18 total).
- Quantum: background tab candidate assessment with existing Qt lifecycle checks for actual manual freezing. No automatic hard resource caps or performance benchmark claims. Newly visited local mail pages and mail bookmarks are excluded from browser history/bookmark recording; existing historical entries are not migrated or deleted.
- 156 non-GUI automated tests passed in the development environment. This is a partial implementation of the 20-milestone scope, not 20 individually completed releases. GUI, live providers and Windows installation are not verified. Existing original applications are still required for installation. Publish.ps1 only stages allowlisted source, never user data.

## Eternity v14.1.0 cumulative preview
The remaining seven chapter targets (Cyber through Eternity, v10.7–14.1) are combined into this partial implementation. Existing Quantum features are retained.
- Cyber: offline Ed25519 signature verification of exact JSON release-manifest bytes and SHA-256/size verification of a selected package. Requires a separately trusted 32-byte public key (64 hex characters), raw 64-byte signature, and a signed UTF-8 JSON object with exactly format='retro-relay-release-1', filename (basename), version (string), size (integer bytes, up to 2 GiB), sha256 (lowercase hex). This is not a signed distribution, trust store, rollback protection, automatic updater or malware scanner. No signing key or signature is distributed in this preview. Verification does not authorize installation or execute the package.
- Revolution: per-workspace named HTTPS shortcuts (not executable extensions or an extension marketplace).
- Sovereign/Ascendant/Transcendence: platform-neutral encrypted .rre snapshot format for manual transfer of up to 1000 library entries and 500 tasks (1 MiB plaintext). Scrypt-derived key with fresh random salt and Fernet authenticated encryption. Passphrase not saved, no recovery if lost; Python memory is not securely erased. Exclusive export; whole-snapshot validation before a transactional merge; matching library entries and task titles keep existing values. Does not include mail, passwords, browser history, shortcuts, ratings, tags, game playtime or all preferences. No automatic network synchronization, full database restore, or non-Windows installer.
- Universal/Eternity: unified Eternity Center (Ctrl+Shift+E), access to Quantum Center and two additional free palettes (20 total). Existing workspace database remains shared; browser profile storage is specific to each installation. Workspaces are not authenticated security boundaries.
- 169 non-GUI automated tests passed in the development environment, including signature and tamper tests with ephemeral test keys. Windows GUI, live email providers and real signed releases are unverified. Original component paths still required by Install.ps1. This is a partial implementation of the 35-milestone scope, not 35 individually completed releases. Publish.ps1 stages allowlisted public source files only; no publication was performed here.

## Genesis Prime v16.1.0 cumulative preview
Partial implementation of the next 20-milestone scope (Celestial, Hyperion, Immortal, Genesis Prime).
- Encrypted SQLite database backup (.rrg): all committed workspace database records, including local drafts and vault ciphertext, up to 32 MiB. SQLite online backup into memory, Scrypt and Fernet, exclusive output. Does not include browser cookies/history files, wallpaper files or original mail server data. Passphrase not stored; no recovery if lost. Python memory is not securely erased.
- Recovery validates authenticated content, SQLite integrity and foreign-key references, then writes a new plaintext SQLite file. It does not overwrite or activate the live database. Only recover trusted backups; schema checks do not establish that arbitrary SQLite files are safe. Keep recovered files private. Requires Python SQLite serialize/deserialize support; Windows runtime verification pending.
- Rename current workspace with unique name checks; workspace identity preserved. Signed-release version comparison is advisory only; no automatic updater, rollback enforcement or bundled signing key.
- Genesis Prime Center and two free palettes (22 total). 183 non-GUI tests passed locally. Windows GUI, live providers and GitHub publication not verified. Original component paths remain required. Full cloud sync, mobile builds, extensions and automatic updates are not implemented.
