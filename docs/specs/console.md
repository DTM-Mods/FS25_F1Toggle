# Console commands (CMD)
Two console commands: `f1tList` lists the entries and `f1tShowAll` shows every hidden entry again.

## Commands
- **CMD-001** At the start of a savegame `f1tList` ("Lists the F1 help entries and whether they are hidden") and
  `f1tShowAll` ("Shows all hidden F1 help entries again") are added to the console; leaving the savegame removes
  them.
- **CMD-002** `f1tList` answers one line per entry of the list, in list order (LIST-002): `hidden` or `shown` padded
  to 7 characters, a space, the label padded to 40 characters, a space and the action name.
- **CMD-003** `f1tList` with an empty list answers `No F1 help entries seen yet`.
- **CMD-004** `f1tShowAll` shows every hidden action again (each event gets the visibility its owner wants back,
  HIDE-021), writes the settings file and answers `Showing all F1 help entries again (<n> were hidden)`. It is
  applied right away and, like the switches, again at the first update while no menu is open (HIDE-024).
