"""ModMux LIVE tab (docs/specs/modmux.md, LIVE): one Shown / Hidden switch per entry."""
from harness import SETTINGS_PATH, Files, check, l10n, new_game, reload_script, test

EN = l10n("en")


@test
def only_with_modmux():
    game = new_game()
    game.seen("A", "Alpha")
    check(game.ev("next(F1Toggle.liveRegistered)") is None, "LIVE-001 without ModMux nothing is registered, no error")
    game = new_game(setup="g_modMux = {registerLiveSetting = 'not a function'}")
    game.seen("A", "Alpha")
    check(game.ev("next(F1Toggle.liveRegistered)") is None, "LIVE-001 a g_modMux without registerLiveSetting: nothing")
    game = new_game(setup="g_modMux = 'not a table'")
    game.seen("A", "Alpha")
    check(game.ev("next(F1Toggle.liveRegistered)") is None, "LIVE-001 a g_modMux that is no table: nothing")
    game = new_game(modmux=True)
    game.seen("A", "Alpha")
    check(game.ev("#g_modMux.registered") == 1, "LIVE-001 with ModMux the entry is registered")


@test
def switch_fields():
    game = new_game(modmux=True)
    game.seen("ACT", "Lower  arm")
    s = game.ev("g_modMux.registered[1]")
    check(s.id == "f1Toggle.ACT", f"LIVE-002 the id: {s.id}")
    check(s.modName == "FS25_F1Toggle", "LIVE-002 the mod name")
    check(s.title == EN["f1t_liveTitle"] % "Lower arm" == "F1 box: Lower arm", f"LIVE-002 the title with the label: {s.title}")
    check(s.description == EN["f1t_tooltip"] % "ACT", f"LIVE-002 the description names the action: {s.description}")
    check(s.kind == "bool" and s.remember is False, "LIVE-002 kind bool, not remembered by ModMux")


@test
def switch_reads_and_sets():
    files = Files()
    game = new_game(modmux=True, files=files)
    eid = game.seen("ACT", "Alpha")
    get = "g_modMux.byId['f1Toggle.ACT'].get()"
    check(game.ev(get) is True, "LIVE-003 on while the entry is shown")
    game.hide("ACT")
    check(game.ev(get) is False, "LIVE-003 off while it is hidden")
    game.run("g_modMux.byId['f1Toggle.ACT'].set(true)")
    check(game.ev("F1Toggle.hiddenActions.ACT") is None and game.visible(eid) is True, "LIVE-003 setting it on shows the entry")
    check(files.actions() == [("ACT", "Alpha", "false")], "LIVE-003 saved at once")
    game.run("g_modMux.byId['f1Toggle.ACT'].set(false)")
    check(game.ev("F1Toggle.hiddenActions.ACT") is True and game.visible(eid) is False, "LIVE-003 setting it off hides it")
    check(files.actions() == [("ACT", "Alpha", "true")], "LIVE-003 saved at once")


@test
def when_entries_are_registered():
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle version="1"><action name="FROM_FILE" text="F" hidden="true"/></f1Toggle>'
    game = new_game(modmux=True, files=files, load_map=False)
    check(game.ev("#g_modMux.registered") == 0, "LIVE-004 nothing before the savegame starts")
    game.load_map()
    ids = [s.id for s in game.ev("g_modMux.registered").values()]
    check(ids == ["f1Toggle.FROM_FILE"], f"LIVE-004 the listed entries are registered at the start of the savegame: {ids}")
    game.register("NEW")
    check(game.ev("#g_modMux.registered") == 1, "LIVE-004 not before the next update")
    game.step()
    ids = [s.id for s in game.ev("g_modMux.registered").values()]
    check(ids == ["f1Toggle.FROM_FILE", "f1Toggle.NEW"], f"LIVE-004 an entry seen later joins after the update: {ids}")
    game.seen("NEW")
    game.step()
    game.run("F1Toggle:deleteMap()")
    game.load_map()
    check(game.ev("#g_modMux.registered") == 2, "LIVE-004 each action is registered once, also when the savegame starts again")
    # the next savegame loads the script anew: its listed entries are registered again
    game.run("F1Toggle:deleteMap()")
    reload_script(game)
    game.load_map()
    ids = [s.id for s in game.ev("g_modMux.registered").values()]
    check(ids == ["f1Toggle.FROM_FILE", "f1Toggle.NEW", "f1Toggle.FROM_FILE"],
          f"LIVE-004 once per loaded script: a new script registers the listed entries again: {ids}")
