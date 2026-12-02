"""List of entries (docs/specs/list.md, LIST): which actions are listed, their labels and their order."""
from harness import SETTINGS_PATH, Files, check, new_game, test


@test
def listed_entries():
    files = Files()
    files.vfs[SETTINGS_PATH] = ('<f1Toggle version="1"><action name="FROM_FILE" text="From file" hidden="true"/>'
                                '<action name="FILE_SHOWN" text="File shown" hidden="false"/></f1Toggle>')
    game = new_game(files=files)
    game.seen("SEEN", "Seen")
    eid = game.register("NEVER_SHOWN")
    game.run(f"g_inputBinding:setActionEventTextVisibility({eid!r}, false)")
    game.step()
    later = game.register("SHOWN_LATER")
    game.run(f"g_inputBinding:setActionEventTextVisibility({later!r}, false)")
    game.step()
    game.run(f"g_inputBinding:setActionEventTextVisibility({later!r}, true)")
    registered_hidden = game.register("REG_HIDDEN")
    game.run(f"g_inputBinding:setActionEventTextVisibility({registered_hidden!r}, false)")
    game.step()
    game.hide("REG_HIDDEN")
    listed = set(game.listed())
    check("SEEN" in listed, "LIST-001 an action shown a frame after registering is listed")
    check("SHOWN_LATER" in listed, "LIST-001 an action its owner showed later is listed")
    check("FROM_FILE" in listed, "LIST-001 a hidden action from the file, not seen this session, is listed")
    check("REG_HIDDEN" in listed, "LIST-001 a hidden action never shown is listed")
    check("NEVER_SHOWN" not in listed, "LIST-001 an action registered but never shown is left out")
    check("FILE_SHOWN" not in listed, "LIST-001 a shown action from the file not seen this session is left out")
    check(listed == {"SEEN", "SHOWN_LATER", "FROM_FILE", "REG_HIDDEN"}, f"LIST-001 nothing else is listed: {listed}")


@test
def sorted_by_label_then_name():
    game = new_game()
    game.seen("Z_ACTION", "apple")
    game.seen("A_ACTION", "Banana")
    game.seen("M_ACTION", "cherry")
    game.seen("B_TWIN", "Same")
    game.seen("A_TWIN", "same")
    order = game.listed()
    check(order == ["Z_ACTION", "A_ACTION", "M_ACTION", "A_TWIN", "B_TWIN"],
          f"LIST-002 sorted by label ignoring case, equal labels by action name: {order}")


@test
def label_sources():
    game = new_game()
    game.run("""g_inputBinding.nameActions = {
        POS = {displayNamePositive = 'Positive name', displayName = 'Plain name'},
        PLAIN = {displayName = 'Plain name'},
        EMPTY = {displayNamePositive = '', displayName = ''},
        NOTABLE = 'x'}""")
    check(game.ev("F1Toggle:getActionLabel('POS')") == "Positive name", "LIST-010 displayNamePositive comes first")
    check(game.ev("F1Toggle:getActionLabel('PLAIN')") == "Plain name", "LIST-010 else displayName")
    check(game.ev("F1Toggle:getActionLabel('EMPTY')") == "EMPTY", "LIST-010 empty names fall back to the action name")
    check(game.ev("F1Toggle:getActionLabel('NOTABLE')") == "NOTABLE", "LIST-010 an input action that is no table: the action name")
    check(game.ev("F1Toggle:getActionLabel('UNKNOWN')") == "UNKNOWN", "LIST-010 no input action: the action name")
    eid = game.register("POS")
    game.run(f"g_inputBinding:setActionEventText({eid!r}, 'Owner text')")
    check(game.ev("F1Toggle:getActionLabel('POS')") == "Owner text", "LIST-010 the owner's text comes before the game's name")
    # a game without getActionByName: the nameActions table
    game.run("g_inputBinding.getActionByName = false")
    check(game.ev("F1Toggle:getActionLabel('PLAIN')") == "Plain name", "LIST-010 without getActionByName, nameActions is used")
    game.run("g_inputBinding.getActionByName = function(self, name) return {displayName = 'By function'} end")
    check(game.ev("F1Toggle:getActionLabel('PLAIN')") == "By function", "LIST-010 getActionByName is used when the game has it")
    game.run("g_inputBinding.getActionByName = false; g_inputBinding.nameActions = nil")
    check(game.ev("F1Toggle:getActionLabel('PLAIN')") == "PLAIN", "LIST-010 neither lookup: the action name")
    game.run("local b = g_inputBinding; g_inputBinding = nil; NOBIND = F1Toggle:getActionLabel('PLAIN'); g_inputBinding = b")
    check(game.ev("NOBIND") == "PLAIN", "LIST-010 no g_inputBinding: the action name")
    # the text from the settings file is not the list's label
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle version="1"><action name="FILED" text="From the file" hidden="true"/></f1Toggle>'
    game = new_game(files=files)
    check(game.ev("F1Toggle:getActionLabel('FILED')") == "FILED", "LIST-010 the file's text is not used for the list")


@test
def whitespace_collapsed():
    game = new_game()
    eid = game.register("WS")
    game.run(f"g_inputBinding:setActionEventText({eid!r}, 'Lower\\n  the\\t\\tarm')")
    check(game.ev("F1Toggle:getActionLabel('WS')") == "Lower the arm", "LIST-011 whitespace runs become one space")
    game.run("g_inputBinding.nameActions = {NL = {displayName = 'Two\\r\\nlines'}}")
    check(game.ev("F1Toggle:getActionLabel('NL')") == "Two lines", "LIST-011 also in the game's name")
