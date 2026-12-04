# Mod package (PKG)
What the mod ships and how it loads: modDesc.xml, the texts, the shipped files, the start and end of a savegame,
and how it behaves in multiplayer.

## modDesc and files
- **PKG-001** modDesc.xml (descVersion 116) has the English title "F1 Toggle", the author "DTM Mods, Fennell", the
  icon `icon_f1Toggle.dds`, supports multiplayer, takes its texts from `translations/translation_<language>.xml` and
  loads the one script `scripts/F1Toggle.lua`.
- **PKG-002** The English and German text files define the same five texts: `f1t_section`, `f1t_shown`,
  `f1t_hidden`, `f1t_tooltip` and `f1t_liveTitle`. In English they read "F1 help entries", "Shown", "Hidden",
  "Shows or hides this entry in the F1 help box. The key still works. Action: %s" and "F1 box: %s"; the tooltip
  and the LIVE title hold exactly one `%s` in both languages.
- **PKG-003** Every file the mod loads ships with it: the script, the icon and both text files.
- **PKG-004** The English and German descriptions, the README and the ModHub description name what the code uses:
  the settings file `modSettings/FS25_F1Toggle/F1Toggle.xml`, `hidden="true"`, the console commands `f1tList` and
  `f1tShowAll`, and the section name ("F1 help entries", in German "F1-Hilfe Einträge").
- **PKG-005** The script catches no errors (no `pcall` or `xpcall`), so a script error shows in the game's log.
- **PKG-006** The mod adds no keys of its own: modDesc has no `actions` or `inputBinding`, and the script registers no
  action event. The English and German descriptions open in the ModHub layout: a `Description:` line
  (`Beschreibung:`), a `Hotkeys:` line saying there are none (`Tastenkombinationen: keine`) and the GitHub link.

- **PKG-007** The English and German descriptions and the ModHub descriptions say the entries are sorted by name and
  that each row's tooltip names its action; none says the action is shown next to the name (the row shows only the
  label, PAGE-010).
- **PKG-008** The ModHub upload page (`modhub/README.md`) gives the modDesc version, the English and German
  descriptions in modDesc hold a changelog for that version, `PATCH_NOTES.md` has a section for it, and the
  README points to `PATCH_NOTES.md` instead of keeping its own patch notes.

## Loading and leaving
- **PKG-010** Loading the script installs the hooks (HIDE-001, PAGE-001), reads the settings file (FILE-001) and
  registers the mod's event listener.
- **PKG-011** Leaving a savegame writes the settings file, removes the console commands and forgets the tracked
  events, the new events and the changes waiting for the menu to close; the hidden choices and the actions seen are
  not cleared (the next savegame loads the script anew and reads the choices back from the file, FILE-001).

## Multiplayer
- **PKG-020** The mod runs the same on a server, a client and in single player: it sends nothing over the network and
  has no server part. Each player's choices are their own, in their own profile folder.
