# Settings file (FILE)
The player's choices are kept in one XML file in the profile folder, the same for every savegame. It also lists
every entry seen so far, so it can be edited by hand.

## Where and when
- **FILE-001** The file is `modSettings/FS25_F1Toggle/F1Toggle.xml` in the user's profile folder, the same file for
  every savegame. It is read when the script loads.
- **FILE-002** Every `f1Toggle.action` element with a non-empty `name` is read: `hidden="true"` hides that action,
  and the entry stays in the file when it is written again. An entry without a name is skipped and the ones after it
  are still read. A missing or unreadable file changes nothing. The `version` attribute is not checked, and entries
  under a root other than `f1Toggle` are not read.
- **FILE-003** An entry set to `hidden="true"` by hand in a file the mod wrote is hidden the next time the script
  loads.

## Writing
- **FILE-010** The file is written on every hide or show (settings switch, ModMux switch), by `f1tShowAll` and when
  leaving a savegame. The folders `modSettings/` and `modSettings/FS25_F1Toggle/` are created first.
- **FILE-011** The file has the root `f1Toggle` with `version="1"` and one `action` element per action that was in
  the file already, was shown this session or is hidden, sorted by action name. Each has `name`, `text` (the label
  set this session, else the text read from the file, else the label of LIST-010; whitespace runs become one space)
  and `hidden` (`true` or `false`).
- **FILE-012** When the file can't be created, a warning `[FS25_F1Toggle] Could not save <path>` is logged and
  nothing is written.
