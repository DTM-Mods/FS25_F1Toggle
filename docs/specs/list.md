# List of entries (LIST)
The settings section, the console list and the ModMux switches all show the same list of entries: the actions seen
in the F1 box this session and the hidden ones, each with a readable label, sorted by label.

## Which entries
- **LIST-001** The list holds every action shown this session (HIDE-012, HIDE-015) and every hidden action, hidden
  ones from the settings file that were not seen this session included. Actions that were registered but never
  shown are left out.
- **LIST-002** The list is sorted by label, ignoring upper and lower case; entries with the same label are sorted by
  action name.

## Labels
- ~~**LIST-010**~~ Retired in 1.0.0.8, replaced by LIST-012 (the text read from the settings file was never used for
  the list, so a hidden entry of an action the game doesn't know this session showed its bare action name).
- **LIST-011** Each run of whitespace in a label (spaces, line breaks, tabs) becomes one space.
- **LIST-012** An entry's label is the last text its owner set this session (HIDE-013); without one, the game's name
  for the input action (`displayNamePositive`, else `displayName`), looked up with `g_inputBinding:getActionByName`
  or, when the game has no such function, in `g_inputBinding.nameActions`; without that, the non-empty text read
  for the action from the settings file (FILE-002), so a hidden entry of a mod that isn't loaded keeps a readable
  name; without that, the action name.
