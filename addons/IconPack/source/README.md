# Retro Relay Online 200.0 Infinity — Classic Gold Visual Add-on

Optional launcher for an existing Infinity 200.0.0 source installation. No version change, no replacement of original application files, no extra dependencies. Close the original browser before launching the add-on, because both use the same local profile and database. The original Start.ps1 remains the way to launch without the add-on. To remove the add-on, close it and delete only the extracted VisualAddon folder.

## Windows PowerShell 5.1

Extract the ZIP to `C:\RetroRelayOnline\VisualAddon`, then run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\RetroRelayOnline\VisualAddon\Start-Visual.ps1"`. The default target is the verified existing installation `C:\RetroRelayOnline\Preview_2000_20261214_180207_633`. For another installation pass `-InstallPath "C:\path\to\preview"`.

The launcher checks the version, runs the add-on unit tests, and uses the existing Python environment. The visual shell preserves all original menu actions, includes a collapsible sidebar, gold/bronze default appearance, offline vector artwork, responsive cards, and links to existing mail, gaming/anime, themes and security/performance tools. Existing palette choices remain available through Theme Studio; Classic gold appearance restores the add-on default. Theme Studio may save the selected original palette to the shared preferences, as in the original browser.

## Limitations

This is an implementation inspired by the approved image, not a pixel-perfect reproduction. No copyrighted game promotional images, fake news, inbox counts, or fabricated security/GPU metrics. The local mail service and original legacy executable adapters remain unchanged; this does not merge the underlying original component code. No new browser protection, live news feed, or Android feature. The original app's private mode and mail isolation are retained; native dashboard actions use a restricted internal-link allowlist. Sidebar visibility is session-local. Windows Qt GUI and click behavior must be verified on the target PC; this package was checked with pure Python unit tests and syntax compilation only, not a running GUI. No GitHub publication by this launcher.

## Classic Gold Icon Pack (optional visual add-on, version remains 200.0)

This package includes the earlier Classic Gold visual launcher and its new offline icon pack. Extract to a separate folder and run Start-Visual.ps1 using the same installed Infinity directory. Close Infinity first. To revert, close the icon launcher and start the previous visual add-on or original Infinity. No original installation files are overwritten.

Icons cover native toolbar and hub buttons, sidebar items and section headers, menu actions, tabs, dashboard cards, shortcuts, gaming/anime directory links and text buttons in native dialogs. Platform-inspired artwork is locally drawn, not official logo artwork; several brands use colored category badges. Unknown labels use a globe pictogram. External websites and the existing HTML mail application retain their own interfaces. Qt renders vector geometry into high-resolution native icons; the dashboard uses inline SVG. No network icon service is required. The launcher runs the eight original visual tests and five icon tests before starting. Windows GUI verification is still required. No new software version or dependency installation is introduced.
