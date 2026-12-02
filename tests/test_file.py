"""Settings file (docs/specs/file.md, FILE): modSettings/FS25_F1Toggle/F1Toggle.xml, read and written."""
from harness import SETTINGS_PATH, Files, check, new_game, reload_script, test


@test
def the_file_and_when_it_is_read():
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle version="1"><action name="A" text="Alpha" hidden="true"/></f1Toggle>'
    game = new_game(files=files, load_map=False)
    check(game.ev("F1Toggle.hiddenActions.A") is True, "FILE-001 the file is read when the script loads")
    path = game.ev("F1Toggle:getSettingsDirectory() .. F1Toggle.SETTINGS_FILENAME")
    check(path == "/profile/modSettings/FS25_F1Toggle/F1Toggle.xml",
          f"FILE-001 the code's path: modSettings/FS25_F1Toggle/F1Toggle.xml in the profile folder: {path}")
    game.load_map()
    game.run("F1Toggle:deleteMap()")
    check(SETTINGS_PATH in files.vfs and len(files.vfs) == 1, "FILE-001 it is written to the same path")
    # the next savegame re-sources the script: the same file again
    files.vfs[SETTINGS_PATH] = '<f1Toggle version="1"><action name="B" text="Beta" hidden="true"/></f1Toggle>'
    reload_script(game)
    check(game.ev("F1Toggle.hiddenActions.B") is True and game.ev("F1Toggle.hiddenActions.A") is None,
          "FILE-001 the next savegame reads the same file")


@test
def reading_entries():
    files = Files()
    files.vfs[SETTINGS_PATH] = ('<f1Toggle version="1">'
                                '<action name="HID" text="Hidden one" hidden="true"/>'
                                '<action text="No name" hidden="true"/>'
                                '<action name="" text="Empty name" hidden="true"/>'
                                '<action name="SHOWN" text="Shown one" hidden="false"/>'
                                '<action name="NOFLAG" text="No flag"/>'
                                '<action name="LAST" hidden="true"/>'
                                '</f1Toggle>')
    game = new_game(files=files)
    hidden = sorted(game.ev("F1Toggle.hiddenActions").keys())
    check(hidden == ["HID", "LAST"], f"FILE-002 hidden=\"true\" hides, the entries after a nameless one still read: {hidden}")
    check(game.ev("F1Toggle.actions.SHOWN.saved") is True and game.ev("F1Toggle.actions.NOFLAG.saved") is True,
          "FILE-002 every named entry counts as saved")
    check(game.ev("F1Toggle.actions['']") is None, "FILE-002 an empty name is skipped")
    game.run("F1Toggle:saveSettings()")
    names = [a[0] for a in files.actions()]
    check(names == ["HID", "LAST", "NOFLAG", "SHOWN"], f"FILE-002 the entries stay in the file: {names}")
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle version="99"><action name="V" hidden="true"/></f1Toggle>'
    check(new_game(files=files).ev("F1Toggle.hiddenActions.V") is True, "FILE-002 the version attribute is not checked")
    files = Files()
    files.vfs[SETTINGS_PATH] = '<other><action name="W" hidden="true"/></other>'
    game = new_game(files=files)
    check(game.ev("F1Toggle.hiddenActions.W") is None and game.ev("F1Toggle.actions.W") is None,
          "FILE-002 entries under another root are not read")
    for content in (None, "<f1Toggle><action name='broken'"):
        files = Files()
        if content is not None:
            files.vfs[SETTINGS_PATH] = content
        game = new_game(files=files)
        check(game.ev("next(F1Toggle.hiddenActions)") is None and game.ev("next(F1Toggle.actions)") is None,
              f"FILE-002 a missing or unreadable file changes nothing ({content!r})")


@test
def hand_edit_round_trip():
    files = Files()
    game = new_game(files=files)
    game.seen("A", "Alpha")
    game.seen("B", "Beta")
    game.run("F1Toggle:deleteMap()")
    text = files.vfs[SETTINGS_PATH]
    check('name="A" text="Alpha" hidden="false"' in text, f"FILE-003 the file lists the entry: {text}")
    files.vfs[SETTINGS_PATH] = text.replace('name="A" text="Alpha" hidden="false"', 'name="A" text="Alpha" hidden="true"')
    game = new_game(files=files)
    check(game.ev("F1Toggle.hiddenActions.A") is True and game.ev("F1Toggle.hiddenActions.B") is None,
          "FILE-003 the hand-edited entry is hidden after the next load")
    eid = game.register("A")
    check(game.visible(eid) is False, "FILE-003 its F1 text stays invisible")


@test
def when_the_file_is_written():
    files = Files()
    game = new_game(files=files, modmux=True)
    game.seen("A", "Alpha")
    check(files.writes == 0, "FILE-010 seeing entries alone writes nothing")
    game.hide("A")
    check(files.writes == 1, "FILE-010 written on a hide")
    check(files.folders[:2] == ["/profile/modSettings/", "/profile/modSettings/FS25_F1Toggle/"],
          f"FILE-010 the folders are created first: {files.folders}")
    game.hide("A", False)
    check(files.writes == 2, "FILE-010 written on a show")
    game.run("g_modMux.byId['f1Toggle.A'].set(false)")
    check(files.writes == 3 and files.actions() == [("A", "Alpha", "true")], "FILE-010 written by the ModMux switch")
    game.console("f1tShowAll")
    check(files.writes == 4 and files.actions() == [("A", "Alpha", "false")], "FILE-010 written by f1tShowAll")
    game.run("F1Toggle:deleteMap()")
    check(files.writes == 5, "FILE-010 written when leaving the savegame")


@test
def file_contents():
    files = Files()
    files.vfs[SETTINGS_PATH] = ('<f1Toggle version="1"><action name="OLD" text="Old text" hidden="false"/>'
                                '<action name="RELABEL" text="File label" hidden="false"/>'
                                '<action name="KEEP" text="Kept label" hidden="false"/></f1Toggle>')
    game = new_game(files=files)
    game.run("g_inputBinding.nameActions = {NAMED = {displayName = 'Game\\nname'}, KEEP = {displayName = 'Game keep'}}")
    game.seen("ZED", "Zed  text\twith\nspaces")
    game.seen("ALPHA", "zzz label")
    game.seen("RELABEL", "New label")
    game.seen("NAMED")
    hidden_never_seen = "HIDDEN_ONLY"
    eid = game.register("NOT_SHOWN")
    game.run(f"g_inputBinding:setActionEventTextVisibility({eid!r}, false)")
    game.step()
    game.hide(hidden_never_seen)
    root = files.xml()
    check(root.tag == "f1Toggle" and root.get("version") == "1", "FILE-011 the root f1Toggle with version 1")
    got = files.actions()
    expected = [
        ("ALPHA", "zzz label", "false"),
        ("HIDDEN_ONLY", "HIDDEN_ONLY", "true"),
        ("KEEP", "Kept label", "false"),
        ("NAMED", "Game name", "false"),
        ("OLD", "Old text", "false"),
        ("RELABEL", "New label", "false"),
        ("ZED", "Zed text with spaces", "false"),
    ]
    check(got == expected, f"FILE-011 the actions in the file, by action name, with label and hidden flag: {got}")
    check(all(set(a.keys()) == {"name", "text", "hidden"} for a in root.findall("action")),
          "FILE-011 each action has name, text and hidden")


@test
def file_cannot_be_created():
    files = Files()
    files.fail_create = True
    game = new_game(files=files)
    game.hide("A")
    check(game.logged("Warning: [FS25_F1Toggle] Could not save /profile/modSettings/FS25_F1Toggle/F1Toggle.xml") is not None,
          f"FILE-012 the warning names the file: {game.logs()}")
    check(SETTINGS_PATH not in files.vfs and files.writes == 0, "FILE-012 nothing is written")
    check(game.ev("F1Toggle.hiddenActions.A") is True, "FILE-012 the choice still holds for the session")
