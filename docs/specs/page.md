# Settings section (PAGE)
The mod's section "F1 help entries" at the end of ESC > Settings > General: one Shown / Hidden switch per entry,
rebuilt each time the page opens.

## The section
- **PAGE-001** The game's settings page open function (`InGameMenuSettingsFrame.onFrameOpen`) is extended, once,
  with the section; the game's own function still runs first. The hook is installed when the script loads, or at
  the start of a savegame when the settings page class wasn't there yet; without the class or its open function
  nothing is hooked and there is no error.
- **PAGE-002** The section is rebuilt every time the page opens: the header and rows the mod added before are
  removed first and the page's other rows stay, so entries seen since the last time show up.
- **PAGE-003** With no entries in the list (LIST-001) the page gets neither a header nor rows.
- **PAGE-004** The section's header is a copy of the page's first section header with the text `f1t_section`
  ("F1 help entries"), followed by the rows, at the end of the page. A page without a section header gets the rows
  without a header.
- **PAGE-005** The rows go into the general settings layout, or the game settings layout when there is none, and are
  copies of the row (the parent element) of the active suspension camera option, or else of the camera collision
  option: an option that is missing or has no parent is skipped. When neither gives a row, the wood harvester auto
  cut row (`checkWoodHarvesterAutoCutBox`, the element that holds that option and its title) is copied. Without a
  layout or anything to copy, no rows are added and a warning is logged (PAGE-006).
- **PAGE-006** The warning for a page without a layout or a row to copy points to the console commands and
  `modSettings/FS25_F1Toggle/F1Toggle.xml`, and is logged once per game session: opening the page again, and
  another savegame loading the script anew, don't log it again.

## Rows
- **PAGE-010** There is one row per entry, in list order (LIST-002). The row's title is the entry's label, its
  tooltip is `f1t_tooltip` with the action name, its two states are `f1t_hidden` and `f1t_shown` ("Hidden" and
  "Shown"); the switch is enabled and set to Shown unless the action is hidden, without an animation and without
  firing its callback. A row whose option has no first child with a `setText` function gets no tooltip and is
  still added.
- **PAGE-011** The header, every row and all their children get new focus ids, and each row reloads its focus
  handling, so a controller or the keyboard can reach them.
- **PAGE-012** A copied row without its option or its title element is removed again.
- **PAGE-013** Switching a row to Shown shows the action and switching it to Hidden hides it (HIDE-021), saved at
  once (FILE-010). The state is read from the switch (`getIsChecked`) when it has that function, otherwise from the
  click state (right = Shown). The switch's callback target carries the settings page's name, so the menu's focus
  handling accepts its input.
- **PAGE-014** The section looks like the game's own settings, scrolls with the page and the switches react to the
  mouse, keyboard and controller. [manual]
