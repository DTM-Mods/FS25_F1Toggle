"""Settings section (docs/specs/page.md, PAGE): the "F1 help entries" rows in ESC > Settings > General."""
from harness import check, l10n, new_game, reload_script, test

EN = l10n("en")


def rows(game, frame="frame"):
    return list(game.ev(f"modRows({frame})").values())


def titles(game, frame="frame"):
    return [r.elements[2].text for r in rows(game, frame)]


@test
def open_function_is_extended_once():
    game = new_game(setup="ORIGINAL_OPEN = InGameMenuSettingsFrame.onFrameOpen")
    check(game.ev("InGameMenuSettingsFrame.onFrameOpen ~= ORIGINAL_OPEN"), "PAGE-001 the open function is extended at load")
    check(game.ev("InGameMenuSettingsFrame.f1tHooked") is True, "PAGE-001 marked as hooked")
    game.run("HOOKED_OPEN = InGameMenuSettingsFrame.onFrameOpen")
    game.load_map()
    game.run("F1Toggle.installSettingsHooks()")
    check(game.ev("InGameMenuSettingsFrame.onFrameOpen == HOOKED_OPEN"), "PAGE-001 extended only once")
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    check(list(game.ev("openOrder").values()) == ["game", "done"], "PAGE-001 the game's own function runs once")
    check(game.ev("frame.elementsAtGameOpen") == 3, "PAGE-001 the game's own function runs first")
    check(titles(game) == ["Alpha"], "PAGE-001 the section follows")

    # the class comes later than the script: hooked at the start of the savegame
    game = new_game(load_map=False, setup="LATE = InGameMenuSettingsFrame; InGameMenuSettingsFrame = nil")
    check(game.ev("LATE.f1tHooked") is None, "PAGE-001 nothing hooked without the class")
    game.run("InGameMenuSettingsFrame = LATE")
    game.load_map()
    check(game.ev("InGameMenuSettingsFrame.f1tHooked") is True, "PAGE-001 hooked at the start of the savegame")
    game.seen("B", "Beta")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    check(titles(game) == ["Beta"], "PAGE-001 the late hook builds the section")

    game = new_game(setup="InGameMenuSettingsFrame.onFrameOpen = 'not a function'")
    check(game.ev("InGameMenuSettingsFrame.f1tHooked") is None and game.ev("InGameMenuSettingsFrame.onFrameOpen") == "not a function",
          "PAGE-001 an open function that is no function is not hooked")


@test
def rebuilt_on_every_open():
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    check(titles(game) == ["Alpha"] and len(game.ev("modHeaders(frame)")) == 1, "PAGE-002 first open: header and one row")
    game.seen("B", "Beta")
    game.run("openPage(frame)")
    check(titles(game) == ["Alpha", "Beta"], "PAGE-002 the new entry shows up on the next open, the old row is not doubled")
    check(len(game.ev("modHeaders(frame)")) == 1, "PAGE-002 the old header is removed")
    names = [e.name for e in game.ev("frame.layout.elements").values()]
    check(names[:3] == ["sectionHeader", "row", "sectionHeader"] and len(names) == 6,
          f"PAGE-002 the page's own rows stay: {names}")
    check(game.ev("frame.layout.invalidated") == 2, "PAGE-002 the layout is redone on each open")


@test
def nothing_without_entries():
    game = new_game()
    game.run("frame = newSettingsFrame(); openPage(frame)")
    check(game.ev("#frame.layout.elements") == 3, "PAGE-003 no header and no rows without entries")
    check(game.ev("frame.layout.invalidated") == 1, "PAGE-003 the layout is still redone")
    # entries gone again (shown all) remove the old section
    game.hide("X")
    game.run("openPage(frame)")
    check(game.ev("#frame.layout.elements") == 5, "PAGE-003 a hidden entry gets header and row")
    game.console("f1tShowAll")
    game.run("openPage(frame)")
    check(game.ev("#frame.layout.elements") == 3, "PAGE-003 the list empty again: header and rows are gone")


@test
def header_from_the_first_section_header():
    game = new_game()
    game.seen("A", "Alpha")
    game.seen("B", "Beta")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    elements = list(game.ev("frame.layout.elements").values())
    header = elements[3]
    check(header.name == "sectionHeader" and header.f1tRow is True, "PAGE-004 a header copy follows the page's rows")
    check(header.text == EN["f1t_section"] == "F1 help entries", f"PAGE-004 its text is f1t_section: {header.text}")
    check([e.name for e in elements[4:]] == ["row", "row"], "PAGE-004 the rows follow the header, at the end")
    check(game.ev("frame.layout.elements[1].text") == "Controls", "PAGE-004 the page's own header keeps its text")
    # the copy is of the first header (the two differ in their profile)
    game.run("frame = newSettingsFrame(); frame.layout.elements[1].profile = 'first'; "
             "frame.layout.elements[3].profile = 'second'; openPage(frame); openPage(frame)")
    check(game.ev("modHeaders(frame)[1].profile") == "first" and len(game.ev("modHeaders(frame)")) == 1,
          "PAGE-004 the header is a copy of the page's first section header, not of the mod's own")
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame({noHeader = true}); openPage(frame)")
    check(len(game.ev("modHeaders(frame)")) == 0 and titles(game) == ["Alpha"],
          "PAGE-004 without a section header: the rows, no header")


@test
def layout_and_row_to_copy():
    for key in ("checkActiveSuspensionCamera", "checkCameraCollision", "checkWoodHarvesterAutoCutBox"):
        game = new_game()
        game.seen("A", "Alpha")
        game.run(f"frame = newSettingsFrame({{templateKey = '{key}'}}); openPage(frame)")
        check(titles(game) == ["Alpha"], f"PAGE-005 rows copy the row of {key}")
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame(); frame.checkCameraCollision = newElement({parent = newElement({name = 'other', "
             "elements = {newElement({name = 'x'}), newElement({name = 'y', text = 'wrong'})}})}); openPage(frame)")
    check(titles(game) == ["Alpha"] and game.ev("modRows(frame)[1].elements[1].name") == "option",
          "PAGE-005 the active suspension camera comes before the camera collision")
    # the active suspension camera option without a parent: the camera collision row is tried next
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame({templateKey = 'checkWoodHarvesterAutoCutBox'}); "
             "frame.checkActiveSuspensionCamera = newElement({name = 'orphan'}); "
             "frame.checkCameraCollision = newElement({parent = newElement({name = 'row', "
             "elements = {newElement({name = 'x'}), newElement({name = 'y', text = 'wrong'})}})}); openPage(frame)")
    check(titles(game) == ["Alpha"] and game.ev("#modRows(frame)") == 1 and game.ev("modRows(frame)[1].elements[1].name") == "x",
          "PAGE-005 the active suspension camera option without a parent: the camera collision row is copied")
    # neither option has a parent: the wood harvester auto cut row
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame({templateKey = 'checkWoodHarvesterAutoCutBox'}); "
             "frame.checkActiveSuspensionCamera = newElement({name = 'orphan'}); "
             "frame.checkCameraCollision = newElement({name = 'orphan2'}); openPage(frame)")
    check(titles(game) == ["Alpha"] and game.ev("modRows(frame)[1].elements[1].name") == "option",
          "PAGE-005 no option with a parent: the wood harvester auto cut row is copied")
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame({templateKey = 'none'}); frame.checkActiveSuspensionCamera = newElement({name = 'orphan'}); "
             "openPage(frame)")
    check(game.ev("#modRows(frame)") == 0 and game.logged("Could not find the general settings layout") is not None,
          "PAGE-005 an option without a parent and no wood harvester box: nothing to copy, a warning")
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame({layoutKey = 'gameSettingsLayout'}); openPage(frame)")
    check(titles(game) == ["Alpha"], "PAGE-005 the game settings layout when there is no general one")
    game.run("frame2 = newSettingsFrame(); frame2.gameSettingsLayout = newElement({name = 'gameLayout'}); openPage(frame2)")
    check(titles(game, "frame2") == ["Alpha"] and game.ev("#frame2.gameSettingsLayout.elements") == 0,
          "PAGE-005 the general layout comes first")
    for opts in ("{layoutKey = 'none'}", "{templateKey = 'none'}"):
        game = new_game()
        game.seen("A", "Alpha")
        game.run(f"frame = newSettingsFrame({opts}); openPage(frame); openPage(frame)")
        check(game.ev("#frame.layout.elements") == 3, f"PAGE-005 {opts}: no rows")
        warning = game.logged("Could not find the general settings layout")
        check(warning is not None and warning.startswith("Warning: [FS25_F1Toggle]")
              and "modSettings/FS25_F1Toggle/F1Toggle.xml" in warning
              and "console commands" in warning, f"PAGE-006 {opts}: the warning names the console commands and the file: {warning}")
        check(game.ev("countLogged('Could not find the general settings layout')") == 1,
              f"PAGE-006 {opts}: warned once, not again on the next open")
        # the next savegame loads the script anew: still the same game session, no second warning
        reload_script(game)
        game.load_map()
        game.run("openPage(frame); openPage(frame)")
        check(game.ev("countLogged('Could not find the general settings layout')") == 1,
              f"PAGE-006 {opts}: warned once per game session, also after another savegame loaded the script")


@test
def one_row_per_entry():
    game = new_game()
    game.seen("Z_SHOWN", "apple")
    game.seen("A_HIDDEN", "Banana")
    game.hide("A_HIDDEN")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    r = rows(game)
    check(titles(game) == ["apple", "Banana"], "PAGE-010 one row per entry, in list order, titled with the label")
    shown, hidden = r[0].elements[1], r[1].elements[1]
    check(shown.elements[1].text == EN["f1t_tooltip"] % "Z_SHOWN", f"PAGE-010 the tooltip names the action: {shown.elements[1].text}")
    check(list(shown.texts.values()) == ["Hidden", "Shown"] == [EN["f1t_hidden"], EN["f1t_shown"]],
          "PAGE-010 the two states are Hidden and Shown")
    check(shown.disabled is False and hidden.disabled is False, "PAGE-010 the switch is enabled")
    check(shown.checked is True and hidden.checked is False, "PAGE-010 Shown unless the action is hidden")
    check(shown.skipAnimation is True and shown.forceEvent is False, "PAGE-010 set without animation and without callback")
    check(game.ev("frame.templateRow.elements[2].text") == "Active suspension camera",
          "PAGE-010 the game's own row keeps its title")
    # an option without a tooltip child, or with a child that can't take a text: no tooltip, the row still comes
    for setup in ("frame.templateRow.elements[1].elements = {}",
                  "frame.templateRow.elements[1].elements[1].setText = false"):
        game = new_game()
        game.seen("A", "Alpha")
        game.run(f"frame = newSettingsFrame(); {setup}; openPage(frame)")
        check(titles(game) == ["Alpha"], f"PAGE-010 {setup}: the row is still added")
        check(game.ev("modRows(frame)[1].elements[1].texts[2]") == "Shown",
              f"PAGE-010 {setup}: the switch is still set up")


@test
def focus_ids_and_handling():
    game = new_game()
    game.seen("A", "Alpha")
    game.seen("B", "Beta")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    header = game.ev("modHeaders(frame)[1]")
    r = rows(game)
    ids = [header.focusId]
    for row in r:
        ids += [row.focusId, row.elements[1].focusId, row.elements[1].elements[1].focusId, row.elements[2].focusId]
    check(None not in ids and len(set(ids)) == len(ids), f"PAGE-011 header, rows and children get new focus ids: {ids}")
    check(all(row.focusReloaded is True for row in r), "PAGE-011 each row reloads its focus handling")
    game.run("frame.templateRow.reloadFocusHandling = false; openPage(frame)")
    check(titles(game) == ["Alpha", "Beta"], "PAGE-011 a row without reloadFocusHandling is still added")


@test
def broken_row_removed():
    game = new_game()
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame({rowWithoutTitle = true}); openPage(frame)")
    check(game.ev("#modRows(frame)") == 0, "PAGE-012 a copied row without title is removed again")
    check(game.ev("#frame.layout.elements") == 4, "PAGE-012 only the header is left of the section")


@test
def switching_a_row():
    game = new_game()
    eid = game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    option = "modRows(frame)[1].elements[1]"
    check(game.ev(f"{option}.target.name") == "ingameMenuSettings", "PAGE-013 the callback target has the page's name")
    check(game.ev(f"{option}.callbackName") == "onClickCallback", "PAGE-013 the click callback is set")
    writes = game.files.writes
    game.run(f"{option}:click(BinaryOptionElement.STATE_LEFT)")
    check(game.ev("F1Toggle.hiddenActions.A") is True and game.visible(eid) is False, "PAGE-013 Hidden hides the action")
    check(game.files.writes == writes + 1 and game.files.actions() == [("A", "Alpha", "true")], "PAGE-013 saved at once")
    game.run(f"{option}:click(BinaryOptionElement.STATE_RIGHT)")
    check(game.ev("F1Toggle.hiddenActions.A") is None and game.visible(eid) is True, "PAGE-013 Shown shows it again")
    check(game.files.actions() == [("A", "Alpha", "false")], "PAGE-013 saved at once")
    # the switch's own state wins over the click state
    game.run(f"{option}.checked = false; {option}.target.onClickRow(nil, BinaryOptionElement.STATE_RIGHT, {option})")
    check(game.ev("F1Toggle.hiddenActions.A") is True, "PAGE-013 the state is read from getIsChecked")
    # without getIsChecked: the click state
    game.run(f"{option}.getIsChecked = false; {option}.target.onClickRow(nil, BinaryOptionElement.STATE_RIGHT, {option})")
    check(game.ev("F1Toggle.hiddenActions.A") is None, "PAGE-013 without getIsChecked, right = Shown")
    game.run(f"{option}.target.onClickRow(nil, BinaryOptionElement.STATE_LEFT, nil)")
    check(game.ev("F1Toggle.hiddenActions.A") is True, "PAGE-013 without element, left = Hidden")
