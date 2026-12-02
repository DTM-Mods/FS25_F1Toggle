# Hiding F1 help entries (HIDE)
Every entry of the F1 help box is an action event registered with the game's input binding, and the box shows only
events whose text is visible. The mod wraps the input binding functions that register events and set their text
visibility, and keeps the text of hidden actions invisible; the key itself keeps working.

## Hooks
- **HIDE-001** Loading the script wraps five functions of the game's `InputBinding` class (the class, not the
  `g_inputBinding` instance, because some mods call them with the class table): `registerActionEvent`,
  `setActionEventTextVisibility`, `setActionEventText`, `removeActionEvent` and `removeActionEventsByTarget`. Each
  wrapper calls the game's function with the same arguments (only the visibility of a hidden action changes, see
  HIDE-011) and returns all of its return values, a nil in between included.
- **HIDE-002** The hooks are installed once per game session: when the script is loaded again (savegames re-source
  mod scripts), the functions are not wrapped a second time, and the existing hooks work on the newly loaded mod's
  lists.
- **HIDE-003** Without an `InputBinding` class the script loads without hooks and without a script error.

## Tracking events
- **HIDE-010** Every registered event with an event id and a string action name is tracked with its action, its
  target and the visibility its owner wants (visible at first); its action joins the mod's actions. A registration
  that returns no event id, or whose action name is not a string, is not tracked.
- **HIDE-011** `setActionEventTextVisibility` on a tracked event of a hidden action passes "invisible" to the game,
  whatever its owner asked; for actions that are not hidden, and for events the mod doesn't track, the requested
  value is passed on unchanged. The owner's wish is remembered for the tracked event either way.
- **HIDE-012** When the owner of a tracked event sets its text visible, the event's action counts as shown this
  session, hidden or not.
- **HIDE-013** `setActionEventText` with a non-empty string on a tracked event makes that text the action's label;
  an empty text, a text that is not a string, or an untracked event leaves the labels as they are. The text is passed
  on to the game unchanged.
- **HIDE-014** `removeActionEvent` stops tracking that event; `removeActionEventsByTarget` stops tracking every
  event of that target and keeps the events of other targets. A call without an event id or without a target
  changes nothing the mod tracks (events registered without a target stay tracked), and the game's function still
  runs.
- **HIDE-015** An event registered since the last frame makes its action count as shown this session at the next
  update, unless its owner has set its text invisible in between or removed it.

## Hiding and showing
- **HIDE-020** When an event of a hidden action is registered, its text is set invisible right away.
- **HIDE-021** Hiding an action sets the text of every tracked event of that action invisible at once; showing it
  again gives each event back the visibility its owner wants, so an event its owner hid stays invisible. Events of
  other actions are not touched.
- **HIDE-022** Hiding changes only the text visibility: the event stays registered and active, and its key still
  works.
- **HIDE-023** When the mod sets a visibility itself, it skips an event the game no longer has in its event list
  (`g_inputBinding.events`), a missing event id and a game without `g_inputBinding`, without an error. When the
  game keeps no such list, the visibility is set.
- **HIDE-024** Every hide or show from a settings row (PAGE-013) or a ModMux switch (LIVE-003) is applied again at
  the first update while no menu is open (the events of the vehicle or player may not be reachable while the menu
  is open); while a menu stays open it waits, and after it has been applied it is not applied again. `f1tShowAll`
  is applied only once, right away (CMD-004).
- **HIDE-025** Every hide or show is saved to the settings file at once (see FILE-010).
