# Retro Relay Online 1.1.0 Foundation Plus Preview

Cumulative v0.7–v1.1 development cycle based on v0.6 with the Windows SQLite connection cleanup fix.

- v0.7: five free palettes, per-preference-profile local PNG/JPEG wallpaper (512 KiB limit), native UI and local hub styling. No animation, theme marketplace or third-party site recoloring.
- v0.8: optional top-level HTTP, IP and internationalized hostname warnings; unsupported navigation schemes and embedded credentials blocked. Existing isolated mail policy retained. Not a phishing reputation service or security audit. Browser TLS and CORS protections are not disabled.
- v0.9: manual freeze of eligible inactive, nonprivate, nonmail, nonaudible, nonloading tabs; resume on selection. Advisory resource profiles retained; no hard RAM or CPU cap. Existing diagnostics retained.
- v1.0: PowerShell installer and optional PyInstaller onedir executable build script. No precompiled binary or native setup installer included. The executable relies on the installed preview and original components at their configured paths.
- v1.1: workspace center opens separate hub tabs and original app adapters; saved local preferences. Not a source-level fusion, authenticated account system or isolated user profiles. Mail uses the existing local preview, not a new public mail service.

## Windows
Extract into C:\RetroRelayOnline\Build110. Run Install.ps1 from that directory. Existing original Gaming, Anime and Mail installations are required. The installer creates a timestamped preview and runs cumulative tests before opening the UI. The foundation preferences database is shared with earlier previews; browser history and cookies remain installation-specific. Preference backups do not include wallpaper files. No personal data should be published.

Run Build-Executable.ps1 from the installed preview to build an optional GUI executable. The executable is not portable by itself. After successful tests, run Publish.ps1 from the extracted source directory to publish the allowlisted public files only. Requires a clean main branch and configured origin. Neither script is verified on Windows by the package author.

## Verification
34 automated non-GUI tests passed in the build environment. Python syntax validated. Qt GUI, Windows installer, executable generation, original component launch, mail functionality, tab lifecycle behavior, and multimedia compatibility require live Windows verification. No stable release designation yet.
