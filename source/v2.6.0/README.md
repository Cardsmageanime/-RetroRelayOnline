# Retro Relay Online 2.6.0 Nexus Edition Preview

Cumulative v1.2–v1.6 cycle based on the verified v1.1 preview. Earlier features retained:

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
Extract into C:\RetroRelayOnline\Build260. Run Install.ps1 from that directory. Existing original Gaming, Anime and Mail installations are required. The installer creates a timestamped preview and runs cumulative tests before opening the UI. The foundation preferences database is shared with earlier previews; browser history and cookies remain installation-specific. Workspace backups now include local drafts, libraries and saved URLs in plaintext, but not wallpaper files. Do not enter sensitive content or share these backups. No personal data should be published.

Run Build-Executable.ps1 from the installed preview to build an optional GUI executable. The executable is not portable by itself. After successful tests, run Publish.ps1 from the extracted source directory to publish the allowlisted public files only. Requires a clean main branch and configured origin. Neither script is verified on Windows by the package author.

## Verification
See current test results below. Python syntax validated. Qt GUI, Windows installer, executable generation, original component launch, mail functionality, tab lifecycle behavior, and multimedia compatibility require live Windows verification. No stable release designation yet.

## v2.1 Ascension preview (milestones 1.7–2.1)
Open the Ascension toolbar button for manually entered gaming and anime release dates, encrypted local notes, manual regular-tab checkpoints and disk diagnostics. No live release feed or account sync. Encrypted notes are separate from older plaintext drafts; these are not migrated or deleted. Scrypt with a fresh random salt derives a Fernet key from a user passphrase. Lost passphrases cannot be recovered. Notes may be visible in memory while unlocked; the database and backups still contain other plaintext information. No SMTP/IMAP, attachment processing, automated crash recovery, or hard CPU/RAM limits are provided by this update. Recovery saves regular URLs only (which can contain sensitive query strings), and is explicit rather than automatic. Windows GUI and executable build require local verification.

## Nexus (2.2–2.6)
Open Nexus on the toolbar. Existing Fusion collections can now be filtered by title/status/category and marked as favorites. Three additional free palettes supplement existing local wallpaper support. Mail settings store email and hostnames only (plaintext, no credentials, no connection). The separate encrypted file vault stores authenticated encrypted copies of files up to 5 MiB each; originals remain untouched, filenames encrypted, exports are plaintext and never overwrite existing files. No malware scanning, attachment sending or linking to drafts. Passphrases cannot be recovered. Regular downloads are tracked in memory (last 200 entries), private/mail downloads excluded. Local preference profiles are not security boundaries; browser cookies are still shared. No live catalog integration or standalone installer.

69 automated non-GUI tests passed in the development environment; syntax validated. Windows GUI, download signals and live integration remain untested.
