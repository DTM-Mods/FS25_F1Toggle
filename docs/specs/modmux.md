# ModMux LIVE tab (LIVE)
With the mod ModMux installed, every entry of the list is also an instant Shown / Hidden switch on ModMux's LIVE tab.
F1 Toggle keeps saving the choice itself, so ModMux is told not to remember it.

## Switches
- **LIVE-001** The switches are registered only when ModMux is there (`g_modMux` with a `registerLiveSetting`
  function); without it nothing happens and there is no error.
- **LIVE-002** Each entry of the list becomes one switch: id `f1Toggle.<action name>`, mod name `FS25_F1Toggle`, title
  `f1t_liveTitle` with the label ("F1 box: <label>"), description `f1t_tooltip` with the action name, kind `bool`,
  remember `false`.
- **LIVE-003** The switch reads on when the entry is shown and off when it is hidden. Setting it off hides the
  entry and setting it on shows it, the same as the settings switch (HIDE-021), saved at once (FILE-010).
- **LIVE-004** Entries are registered at the start of a savegame and at each update after new events were
  registered, so entries seen later join the tab; each action is registered once per loaded script (a savegame
  loads the script anew), also when the savegame is started again.
