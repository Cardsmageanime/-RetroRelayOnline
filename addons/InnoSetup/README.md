# Infinity 200.0 — Inno Setup compiler update

This is a source-only installer recipe for the verified Classic Gold Windows executable. The existing compilation kit and archives remain unchanged.

On Windows, save Infinity.iss and Build-Setup.ps1 into the same local folder. Run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Build-Setup.ps1
```

Alternatively open Infinity.iss in Inno Setup Compiler and press Ctrl+F9. The default build directory is the owner's verified local compilation. The PowerShell wrapper validates the three input files, version and recorded EXE checksum, then finds Inno Setup 6 or 7. Use -Compiler with a full ISCC.exe path if needed.

Expected output: setup_output/RetroRelayOnline-Infinity-Setup.exe. Per-user installation, Start Menu shortcut, optional desktop shortcut, uninstaller. No version increase.

**Personal use only:** the resulting unsigned installer embeds local sources.json and requires the existing gaming, anime and mail components. Never upload the installer, sources.json, runtime profiles, databases or credentials to this public repository. This source update does not contain those files. Windows installer compilation, installation and uninstall tests remain pending. The original browser EXE compiled and launched successfully; 206 automated tests passed. The installer scripts have not been executed on Windows.
