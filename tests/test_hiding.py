"""Hiding F1 help entries (docs/specs/hiding.md, HIDE): the InputBinding hooks, tracking, hiding and showing."""
from harness import check, new_game, reload_script, test

HOOKED = ("registerActionEvent", "setActionEventTextVisibility", "setActionEventText", "removeActionEvent",
          "removeActionEventsByTarget")


@test
def hooks_wrap_the_class_and_pass_everything_on():
    game = new_game(setup="ORIGINAL = {} for k, v in pairs(InputBinding) do ORIGINAL[k] = v end")
    for name in HOOKED:
        check(game.ev(f"InputBinding.{name} ~= ORIGINAL.{name}"), f"HIDE-001 InputBinding.{name} is wrapped")
    check(game.ev("InputBinding.f1tSetActionEventTextVisibility == ORIGINAL.setActionEventTextVisibility"),
          "HIDE-001 the game's own visibility function is kept")
    # called on the class table, as AutoDrive does
    ret = game.ev("{n = select('#', InputBinding.registerActionEvent(g_inputBinding, 'AD_ACTION', 'ad', nil, false, true, false, true)), "
                  "InputBinding.registerActionEvent(g_inputBinding, 'AD_ACTION2', 'ad', nil, false, true, false, true)}")
    check(ret["n"] == 3, f"HIDE-001 registerActionEvent returns all three values of the game's function: {ret['n']}")
    check(game.ev("F1Toggle.events['event1'].actionName") == "AD_ACTION",
          "HIDE-001 a call on the class table goes through the hook")
    args = game.ev("calls[#calls].args")
    check(args[1] == "AD_ACTION2" and args[2] == "ad" and args[4] is False and args[5] is True and args[6] is False
          and args[7] is True, "HIDE-001 registerActionEvent gets the same arguments")
    # a nil in between the return values survives
    game.run("registerResult = {n = 3, false, nil, 'collision'}")
    ret = game.ev("{n = select('#', g_inputBinding:registerActionEvent('X', 't')), g_inputBinding:registerActionEvent('X', 't')}")
    check(ret["n"] == 3 and ret[1] is False and ret[2] is None and ret[3] == "collision",
          "HIDE-001 a nil in between the return values is passed on")
    game.run("registerResult = {n = 4, false, nil, 'collision', nil}")
    check(game.ev("select('#', g_inputBinding:registerActionEvent('X', 't'))") == 4,
          "HIDE-001 a trailing nil return value is passed on too")
    game.run("registerResult = nil")
    eid = game.register("A")
    ret = game.ev(f"{{g_inputBinding:setActionEventTextVisibility({eid!r}, false)}}")
    check(ret[1] == "visibility done" and ret[2] == eid, "HIDE-001 setActionEventTextVisibility returns the game's values")
    check(game.ev(f"g_inputBinding:setActionEventText({eid!r}, 'Text')") == "text done",
          "HIDE-001 setActionEventText returns the game's value")
    check(game.ev(f"g_inputBinding:removeActionEvent({eid!r})") == "removed", "HIDE-001 removeActionEvent returns the game's value")
    check(game.ev("g_inputBinding:removeActionEventsByTarget('owner')") == "removed by target",
          "HIDE-001 removeActionEventsByTarget returns the game's value")
    check(game.ev("calls[#calls].name") == "removeActionEventsByTarget" and game.ev("calls[#calls].args[1]") == "owner",
          "HIDE-001 removeActionEventsByTarget reaches the game with its target")


@test
def hooks_are_installed_once_and_follow_a_reloaded_mod():
    game = new_game()
    # lupa wraps a Lua value in a new Python object on every read: compare in Lua
    game.run("BEFORE = {} for k, v in pairs(InputBinding) do BEFORE[k] = v end; OLD_F1T = F1Toggle")
    old = game.f1t
    reload_script(game)
    check(game.ev("F1Toggle ~= OLD_F1T"), "HIDE-002 the reloaded script made a new mod table")
    for name in HOOKED:
        check(game.ev(f"InputBinding.{name} == BEFORE.{name}"), f"HIDE-002 {name} is not wrapped a second time")
    eid = game.register("RELOADED")
    check(game.ev(f"F1Toggle.events[{eid!r}] ~= nil") and old.events[eid] is None,
          "HIDE-002 the existing hooks track events in the newly loaded mod's lists")
    check(game.ev("countCalls('registerActionEvent')") == 1, "HIDE-002 the game's function runs once per registration")


@test
def no_input_binding_class():
    game = new_game(setup="InputBinding = nil", load_map=True)
    check(game.ev("F1Toggle ~= nil and InputBinding == nil"), "HIDE-003 the script loads without an InputBinding class")
    check(game.ev("listeners[1] == F1Toggle"), "HIDE-003 the rest of the script ran")


@test
def tracking_registered_events():
    game = new_game()
    eid = game.register("ACTION_A", "tractor")
    ev = game.ev(f"F1Toggle.events[{eid!r}]")
    check(ev.actionName == "ACTION_A" and ev.target == "tractor" and ev.wantsVisible is True,
          "HIDE-010 the event is tracked with its action, its target and visible as the owner's wish")
    check(game.ev("F1Toggle.actions.ACTION_A ~= nil"), "HIDE-010 the action joins the mod's actions")
    game.run("registerResult = {n = 3, false, nil, 'collision'}")
    game.run("g_inputBinding:registerActionEvent('NO_ID', 'x')")
    game.run("registerResult = nil")
    check(game.ev("F1Toggle.actions.NO_ID") is None, "HIDE-010 a registration without event id is not tracked")
    game.run("g_inputBinding:registerActionEvent(42, 'x')")
    check(game.ev("F1Toggle.events[ 'event' .. nextEventId ]") is None and game.ev("F1Toggle.actions[42]") is None,
          "HIDE-010 a registration with a non-string action name is not tracked")


@test
def visibility_of_hidden_and_shown_actions():
    game = new_game()
    shown = game.register("SHOWN")
    hidden = game.register("HIDDEN")
    game.hide("HIDDEN")
    game.run(f"g_inputBinding:setActionEventTextVisibility({hidden!r}, true)")
    check(game.visible(hidden) is False, "HIDE-011 a hidden action's text stays invisible when its owner shows it")
    check(game.ev(f"F1Toggle.events[{hidden!r}].wantsVisible") is True, "HIDE-011 the owner's wish (visible) is remembered")
    game.run(f"g_inputBinding:setActionEventTextVisibility({shown!r}, false)")
    check(game.visible(shown) is False and game.ev(f"F1Toggle.events[{shown!r}].wantsVisible") is False,
          "HIDE-011 a shown action's owner can hide its text, and the wish is remembered")
    game.run(f"g_inputBinding:setActionEventTextVisibility({shown!r}, true)")
    check(game.visible(shown) is True, "HIDE-011 a shown action's owner can show its text again")
    # an event the mod doesn't track: the value passes unchanged, even for a hidden action's name
    game.run("g_inputBinding.events.foreign = {actionName = 'HIDDEN', textVisible = false, active = true}")
    game.run("g_inputBinding:setActionEventTextVisibility('foreign', true)")
    check(game.ev("visible('foreign')") is True, "HIDE-011 an untracked event gets the requested value unchanged")


@test
def owner_showing_text_marks_shown():
    game = new_game()
    eid = game.register("LATER")
    game.run(f"g_inputBinding:setActionEventTextVisibility({eid!r}, false)")
    game.step()
    check(game.ev("F1Toggle.actions.LATER.wasShown") is False, "HIDE-012 an invisible event is not shown yet")
    game.run(f"g_inputBinding:setActionEventTextVisibility({eid!r}, true)")
    check(game.ev("F1Toggle.actions.LATER.wasShown") is True, "HIDE-012 the owner setting it visible marks it shown")
    other = game.register("HID")
    game.run(f"g_inputBinding:setActionEventTextVisibility({other!r}, false)")
    game.step()
    game.hide("HID")
    game.run(f"g_inputBinding:setActionEventTextVisibility({other!r}, true)")
    check(game.ev("F1Toggle.actions.HID.wasShown") is True, "HIDE-012 a hidden action counts as shown too")


@test
def labels_from_set_text():
    game = new_game()
    eid = game.register("LBL")
    game.run(f"g_inputBinding:setActionEventText({eid!r}, 'Turn on')")
    check(game.ev("F1Toggle.actions.LBL.label") == "Turn on", "HIDE-013 the owner's text becomes the label")
    check(game.ev(f"g_inputBinding.events[{eid!r}].text") == "Turn on", "HIDE-013 the text reaches the game")
    game.run(f"g_inputBinding:setActionEventText({eid!r}, '')")
    check(game.ev("F1Toggle.actions.LBL.label") == "Turn on", "HIDE-013 an empty text leaves the label")
    check(game.ev(f"g_inputBinding.events[{eid!r}].text") == "", "HIDE-013 an empty text still reaches the game")
    game.run(f"g_inputBinding:setActionEventText({eid!r}, 12)")
    check(game.ev("F1Toggle.actions.LBL.label") == "Turn on", "HIDE-013 a text that is not a string leaves the label")
    game.run(f"g_inputBinding:setActionEventText({eid!r}, 'Turn off')")
    check(game.ev("F1Toggle.actions.LBL.label") == "Turn off", "HIDE-013 the last text wins")
    game.run("g_inputBinding.events.foreign = {actionName = 'LBL', textVisible = true, active = true}")
    game.run("g_inputBinding:setActionEventText('foreign', 'Other')")
    check(game.ev("F1Toggle.actions.LBL.label") == "Turn off", "HIDE-013 an untracked event leaves the labels")


@test
def removing_events():
    game = new_game()
    a = game.register("A", "t1")
    b = game.register("B", "t1")
    c = game.register("C", "t2")
    d = game.register("D", "t2")
    game.run(f"g_inputBinding:removeActionEvent({a!r})")
    check(game.ev(f"F1Toggle.events[{a!r}]") is None and game.ev(f"F1Toggle.newEvents[{a!r}]") is None,
          "HIDE-014 removeActionEvent stops tracking the event")
    check(game.ev(f"g_inputBinding.events[{a!r}]") is None, "HIDE-014 the game removes the event too")
    game.run("g_inputBinding:removeActionEventsByTarget('t2')")
    check(game.ev(f"F1Toggle.events[{c!r}]") is None and game.ev(f"F1Toggle.events[{d!r}]") is None
          and game.ev(f"F1Toggle.newEvents[{c!r}]") is None,
          "HIDE-014 removeActionEventsByTarget stops tracking every event of the target")
    check(game.ev(f"F1Toggle.events[{b!r}]") is not None and game.ev(f"F1Toggle.newEvents[{b!r}]") is True,
          "HIDE-014 events of other targets stay tracked")
    game.step()
    check(game.ev("F1Toggle.actions.A.wasShown") is False and game.ev("F1Toggle.actions.C.wasShown") is False,
          "HIDE-015 an event removed before the next update doesn't count as shown")
    check(game.ev("F1Toggle.actions.B.wasShown") is True, "HIDE-015 the event left counts as shown")


@test
def removing_without_id_or_target():
    game = new_game()
    untargeted = game.ev("({g_inputBinding:registerActionEvent('NO_TARGET', nil, function() end, false, true, false, true)})[2]")
    targeted = game.register("WITH_TARGET", "t1")
    calls = game.ev("countCalls('removeActionEvent')")
    check(game.ev("g_inputBinding:removeActionEvent(nil)") == "removed"
          and game.ev("countCalls('removeActionEvent')") == calls + 1,
          "HIDE-014 removeActionEvent without an event id: no error, the game's function still runs")
    calls = game.ev("countCalls('removeActionEventsByTarget')")
    check(game.ev("g_inputBinding:removeActionEventsByTarget(nil)") == "removed by target"
          and game.ev("countCalls('removeActionEventsByTarget')") == calls + 1,
          "HIDE-014 removeActionEventsByTarget without a target: the game's function still runs")
    check(game.ev(f"F1Toggle.events[{untargeted!r}] ~= nil") and game.ev(f"F1Toggle.newEvents[{untargeted!r}]") is True,
          "HIDE-014 without a target, an event registered without a target stays tracked")
    check(game.ev(f"F1Toggle.events[{targeted!r}] ~= nil"), "HIDE-014 without a target, other events stay tracked")


@test
def seen_after_one_frame():
    game = new_game()
    a = game.register("STAYS")
    b = game.register("OWNER_HIDES")
    game.run(f"g_inputBinding:setActionEventTextVisibility({b!r}, false)")
    check(game.ev("F1Toggle.actions.STAYS.wasShown") is False, "HIDE-015 not shown before the next update")
    game.step()
    check(game.ev("F1Toggle.actions.STAYS.wasShown") is True, "HIDE-015 still visible a frame later: shown this session")
    check(game.ev("F1Toggle.actions.OWNER_HIDES.wasShown") is False, "HIDE-015 hidden by its owner: not shown")
    check(game.ev("next(F1Toggle.newEvents)") is None, "HIDE-015 the new events are handled once")
    check(game.ev(f"F1Toggle.events[{a!r}] ~= nil"), "HIDE-015 the event stays tracked")


@test
def hidden_action_registered_is_hidden_at_once():
    game = new_game()
    game.hide("PRE")
    eid = game.register("PRE")
    check(game.visible(eid) is False, "HIDE-020 a new event of a hidden action gets its text invisible right away")
    other = game.register("FREE")
    check(game.visible(other) is True, "HIDE-020 a new event of another action stays visible")


@test
def hiding_and_showing_all_events_of_an_action():
    game = new_game()
    a1 = game.register("ACT", "t1")
    a2 = game.register("ACT", "t2")
    a3 = game.register("ACT", "t3")
    other = game.register("OTHER")
    game.run(f"g_inputBinding:setActionEventTextVisibility({a3!r}, false)")
    game.hide("ACT")
    check(not game.visible(a1) and not game.visible(a2) and not game.visible(a3),
          "HIDE-021 hiding sets every event of the action invisible at once")
    check(game.visible(other), "HIDE-021 events of other actions are not touched")
    game.hide("ACT", False)
    check(game.visible(a1) and game.visible(a2), "HIDE-021 showing gives the events their visibility back")
    check(game.visible(a3) is False, "HIDE-021 an event its owner hid stays invisible")
    check(game.ev("F1Toggle.hiddenActions.ACT") is None, "HIDE-021 the action is no longer hidden")


@test
def hiding_keeps_the_key_working():
    game = new_game()
    eid = game.register("KEY")
    game.hide("KEY")
    game.step()
    check(game.ev(f"g_inputBinding.events[{eid!r}] ~= nil"), "HIDE-022 the event stays registered")
    check(game.ev(f"g_inputBinding.events[{eid!r}].active") is True and game.ev("countCalls('setActionEventActive')") == 0,
          "HIDE-022 the event stays active")
    game.run(f"press({eid!r})")
    check(game.ev("pressed") == 1, "HIDE-022 the key still works")


@test
def only_events_the_game_still_has():
    game = new_game()
    eid = game.register("GONE")
    game.run(f"g_inputBinding.events[{eid!r}] = nil")  # gone behind the mod's back
    before = game.ev("countCalls('setActionEventTextVisibility')")
    game.hide("GONE")
    check(game.ev("countCalls('setActionEventTextVisibility')") == before,
          "HIDE-023 an event the game no longer has gets no visibility call")
    game = new_game()
    eid = game.register("NOBIND")
    game.run("saved = g_inputBinding; g_inputBinding = nil")
    game.hide("NOBIND")
    game.run("g_inputBinding = saved")
    check(game.visible(eid) is True, "HIDE-023 without g_inputBinding nothing is set and there is no error")
    game.run("F1Toggle.setEventTextVisibility(nil, false)")
    check(game.ev("countCalls('setActionEventTextVisibility')") == 0, "HIDE-023 no event id: nothing is set")
    # a game that keeps no event list: the visibility is set
    # (a string stands in: no table, yet the stub can still index it)
    game.run("KEPT = g_inputBinding.events; g_inputBinding.events = ''")
    game.run(f"F1Toggle.setEventTextVisibility({eid!r}, false)")
    game.run("g_inputBinding.events = KEPT")
    check(game.ev("countCalls('setActionEventTextVisibility')") == 1 and game.ev("calls[#calls].args[1]") == eid
          and game.ev("calls[#calls].args[2]") is False, "HIDE-023 without an event list the visibility is set")


@test
def changes_applied_again_when_the_menu_closes():
    game = new_game()
    eid = game.register("MENU")
    game.run("g_gui.visible = true")
    game.hide("MENU")
    check(game.ev("F1Toggle.pendingActions.MENU") is True, "HIDE-024 the change waits for the menu to close")
    # the vehicle context comes back while the menu is open: the owner shows the text again behind the hook
    game.run(f"InputBinding.f1tSetActionEventTextVisibility(g_inputBinding, {eid!r}, true)")
    game.step()
    check(game.visible(eid) is True and game.ev("F1Toggle.pendingActions.MENU") is True,
          "HIDE-024 while the menu stays open nothing is applied")
    game.run("g_gui.visible = false")
    game.step()
    check(game.visible(eid) is False, "HIDE-024 the change is applied again once no menu is open")
    check(game.ev("next(F1Toggle.pendingActions)") is None, "HIDE-024 the waiting changes are cleared")
    game.run(f"InputBinding.f1tSetActionEventTextVisibility(g_inputBinding, {eid!r}, true)")
    game.step()
    check(game.visible(eid) is True, "HIDE-024 after it was applied it is not applied again")
    # a ModMux switch waits for the menu the same way
    game = new_game(modmux=True)
    eid = game.seen("LIVE", "Live")
    game.run("g_gui.visible = true; g_modMux.byId['f1Toggle.LIVE'].set(false)")
    check(game.ev("F1Toggle.pendingActions.LIVE") is True, "HIDE-024 a ModMux switch also waits for the menu to close")
    game.run(f"InputBinding.f1tSetActionEventTextVisibility(g_inputBinding, {eid!r}, true); g_gui.visible = false")
    game.step()
    check(game.visible(eid) is False, "HIDE-024 the ModMux change is applied again once no menu is open")


@test
def every_change_is_saved():
    game = new_game()
    game.seen("SAVE_ME", "Save me")
    writes = game.files.writes
    game.hide("SAVE_ME")
    check(game.files.writes == writes + 1 and game.files.actions() == [("SAVE_ME", "Save me", "true")],
          "HIDE-025 hiding is saved at once")
    game.hide("SAVE_ME", False)
    check(game.files.writes == writes + 2 and game.files.actions() == [("SAVE_ME", "Save me", "false")],
          "HIDE-025 showing is saved at once")
