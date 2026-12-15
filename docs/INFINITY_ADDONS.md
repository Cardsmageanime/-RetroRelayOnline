# Infinity 200.0 — Classic Gold add-ons

Final version remains 200.0.0. Optional visual add-ons, not new versions.

| Package | Windows verification |
|---|---|
| Classic Gold Visual Add-on | 8/8 unit tests passed |
| Classic Gold Icon Pack (includes visual add-on) | 13 add-on tests in combined suite |
| Windows Compile Kit (includes core and both add-ons) | 206/206 tests passed; PyInstaller one-file EXE built and graphical startup confirmed by owner screenshot |

The browser retains its original warm brown/gold identity, with categorized sidebar, illustrated homepage, offline SVG icons and gaming, anime, mail and system navigation. Icons are platform-inspired approximations, not necessarily official logos. Existing external sites and HTML mail interface retain their own styling.

## Source package inventory

The following original ZIPs have been verified locally. Original source archives and extracted files are preserved under [addons](../addons/).

- `RetroRelayOnline_Infinity_VisualAddon.zip` — SHA-256 `9e75704286662870ec46e5b3700da47c2a53caef946b1ff9fd5ff647d916cbcc`
- `RetroRelayOnline_Infinity_IconPack.zip` — SHA-256 `fdd20df127ccf70d1fbff0c1b1cf95c81b32daa9e518f1c73ee807658734e93a`
- `RetroRelayOnline_Infinity_CompileKit.zip` — SHA-256 `5d123a6b70172f79361d30296c822f76bf9071403ee0c1d47ebf1fe42a0e360d`

## Windows build evidence

Owner compilation log: 206 tests in 65.396 seconds; successful PyInstaller 6.22.3 build on Python 3.12.10. EXE SHA-256: `BA7164655D2005488724D989AFC0617183BDB023558407363DCE3FD9FC12044C`. Graphical startup verified in screenshot. One missing Qt QML plugin warning; button-by-button and independent installation testing remain outstanding.

The current EXE is unsigned and requires original local gaming, anime and mail components. It is not a standalone public distribution. Never publish sources.json, runtime data, private mail, credentials or local profiles. The AI DJ project is excluded.

## Published source packages

- [Classic Gold](../addons/ClassicGold/)
- [Icon Pack](../addons/IconPack/)
- [Compile Kit](../addons/CompileKit/)

## Inno Setup compiler update

[Installer source and build instructions](../addons/InnoSetup/README.md) are published separately. Actual installer compilation and testing remain pending. The personal installer must not be publicly distributed.
