"""Console commands (docs/specs/console.md, CMD): f1tList and f1tShowAll."""
from harness import SETTINGS_PATH, Files, check, new_game, test


@test
def commands_added_and_removed():
    game = new_game(load_map=False)
    check(game.ev("consoleCommands.f1tList") is None, "CMD-001 no commands before the savegame starts")
    game.load_map()
    lst = game.ev("consoleCommands.f1tList")
    show = game.ev("consoleCommands.f1tShowAll")
    check(lst.description == "Lists the F1 help entries and whether they are hidden" and lst.functionName == "consoleList"
          and game.ev("consoleCommands.f1tList.target == F1Toggle"), "CMD-001 f1tList is added with its description")
    check(show.description == "Shows all hidden F1 help entries again" and show.functionName == "consoleShowAll"
          and game.ev("consoleCommands.f1tShowAll.target == F1Toggle"), "CMD-001 f1tShowAll is added with its description")
    game.run("F1Toggle:deleteMap()")
    check(game.ev("consoleCommands.f1tList") is None and game.ev("consoleCommands.f1tShowAll") is None,
          "CMD-001 leaving the savegame removes them")


@test
def list_lines():
    game = new_game()
    game.seen("ACT_B", "beta")
    game.seen("ACT_A", "Alpha")
    game.hide("ACT_B")
    out = game.console("f1tList")
    expected = "shown   " + "Alpha".ljust(40) + " ACT_A\n" + "hidden  " + "beta".ljust(40) + " ACT_B"
    check(out == expected, f"CMD-002 one padded line per entry in list order: {out!r}")
    long_label = "L" * 45
    game.seen("ACT_LONG", long_label)
    out = game.console("f1tList").split("\n")
    check(out[-1] == "shown   " + long_label + " ACT_LONG", f"CMD-002 a longer label is not cut: {out[-1]!r}")


@test
def list_empty():
    game = new_game()
    check(game.console("f1tList") == "No F1 help entries seen yet", "CMD-003 empty list")
    game.register("NOT_SHOWN_YET")
    check(game.console("f1tList") == "No F1 help entries seen yet", "CMD-003 registered but not shown yet: still empty")


@test
def show_all():
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle version="1"><action name="FILE_HID" text="F" hidden="true"/></f1Toggle>'
    game = new_game(files=files)
    a = game.seen("A", "Alpha")
    b = game.seen("B", "Beta")
    owner_hid = game.register("B", "t2")
    game.run(f"g_inputBinding:setActionEventTextVisibility({owner_hid!r}, false)")
    game.hide("A")
    game.hide("B")
    writes = files.writes
    out = game.console("f1tShowAll")
    check(out == "Showing all F1 help entries again (3 were hidden)", f"CMD-004 the answer counts the hidden entries: {out!r}")
    check(game.ev("next(F1Toggle.hiddenActions)") is None, "CMD-004 nothing is hidden any more")
    check(game.visible(a) and game.visible(b), "CMD-004 the events are visible again")
    check(game.visible(owner_hid) is False, "CMD-004 an event its owner hid stays invisible")
    check(files.writes == writes + 1 and all(h == "false" for _, _, h in files.actions()),
          f"CMD-004 the file is written with nothing hidden: {files.actions()}")
    check(game.console("f1tShowAll") == "Showing all F1 help entries again (0 were hidden)", "CMD-004 again: 0 were hidden")


@test
def show_all_applied_once():
    game = new_game()
    eid = game.seen("A", "Alpha")
    game.hide("A")
    game.step()  # the hide was applied: nothing waits
    check(game.ev("next(F1Toggle.pendingActions)") is None, "CMD-004 nothing waits before f1tShowAll")
    game.run("g_gui.visible = true")
    game.console("f1tShowAll")
    check(game.visible(eid) is True, "CMD-004 f1tShowAll shows the entry right away, menu open or not")
    check(game.ev("F1Toggle.pendingActions.A") is True, "CMD-004 HIDE-024 f1tShowAll waits for the menu to close too")
    # the event was out of reach while the menu was open (its text is still off): applied again once the menu closes
    game.run(f"InputBinding.f1tSetActionEventTextVisibility(g_inputBinding, {eid!r}, false)")
    game.step()
    check(game.visible(eid) is False, "HIDE-024 f1tShowAll waits while the menu stays open")
    game.run("g_gui.visible = false")
    game.step()
    check(game.visible(eid) is True and game.ev("next(F1Toggle.pendingActions)") is None,
          "CMD-004 HIDE-024 f1tShowAll is applied again at the first update without a menu, then nothing waits")
