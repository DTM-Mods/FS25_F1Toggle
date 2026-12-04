# Patch notes

## 1.0.0.8

- Fixed: a hidden entry whose action the game doesn't know this session (for example of a mod that isn't loaded) now shows the name saved for it in `F1Toggle.xml` in the "F1 help entries" list, `f1tList` and ModMux, instead of its internal action name.
- The warning about a settings page the mod can't add its list to is logged once per game, not again for every savegame.
- The descriptions now say where the action name shows: in each entry's tooltip (not next to its name).

## 1.0.0.7

- Fixed: `f1tShowAll` typed while a menu is open showed only the entries the menu could reach; the vehicle and on-foot entries now come back too, once the menu closes (the same as the Shown / Hidden switches).
- Fixed: when the game's active suspension camera row can't be copied for the "F1 help entries" list, the camera collision row is tried before the last fallback.

## 1.0.0.6

- With ModMux installed, every F1 help entry listed in the settings is also an instant switch on ModMux's LIVE tab ("F1 box: <entry>", On = shown). It changes the same setting as ESC > Settings > General.

## 1.0.0.5

- Description in GIANTS' ModHub layout (category, price, upkeep or hotkeys at the top).
- New mod icon in the ModHub standard.

## 1.0.0.4

- Updated for the current game version: modDesc descVersion 116 (the game build of 2026-10-27; GIANTS TestRunner 0.9.24 accepts only 116).

## 1.0.0.3
- Meets the GIANTS ModHub checks (TestRunner): textures, icon and modDesc brought up to date.
- Errors are no longer hidden: they show in the log.

## 1.0.0.2

- The author now shows as **DTM Mods, Fennell** in the mod list.

## 1.0.0.1

- New mod icon in the DTM Mods style. Nothing else changed.

## 1.0.0.0

- First release on GitHub.
