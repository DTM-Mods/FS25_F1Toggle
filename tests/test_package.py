"""Mod package (docs/specs/package.md, PKG): modDesc.xml, texts, shipped files, loading, leaving, multiplayer."""
import xml.etree.ElementTree as ET

from harness import ROOT, SCRIPT, SETTINGS_PATH, Files, check, l10n, new_game, test

MODDESC = ET.parse(ROOT / "modDesc.xml").getroot()
KEYS = {"f1t_section", "f1t_shown", "f1t_hidden", "f1t_tooltip", "f1t_liveTitle"}


@test
def moddesc_basics():
    check(MODDESC.get("descVersion") == "116", "PKG-001 descVersion 116")
    check(MODDESC.findtext("title/en") == "F1 Toggle", "PKG-001 the English title is F1 Toggle")
    check(MODDESC.findtext("author") == "DTM Mods, Fennell", "PKG-001 the author")
    check(MODDESC.findtext("iconFilename") == "icon_f1Toggle.dds", "PKG-001 the icon")
    check(MODDESC.find("multiplayer").get("supported") == "true", "PKG-001 multiplayer is supported")
    check(MODDESC.find("l10n").get("filenamePrefix") == "translations/translation", "PKG-001 the texts' files")
    files = [f.get("filename") for f in MODDESC.find("extraSourceFiles")]
    check(files == [SCRIPT], f"PKG-001 the one script: {files}")


@test
def texts_in_both_languages():
    en, de = l10n("en"), l10n("de")
    check(set(en) == KEYS and set(de) == KEYS, f"PKG-002 English and German define the same five texts: {set(en)} {set(de)}")
    check(en["f1t_section"] == "F1 help entries" and en["f1t_shown"] == "Shown" and en["f1t_hidden"] == "Hidden",
          "PKG-002 the English section and state texts")
    check(en["f1t_tooltip"] == "Shows or hides this entry in the F1 help box. The key still works. Action: %s",
          "PKG-002 the English tooltip")
    check(en["f1t_liveTitle"] == "F1 box: %s", "PKG-002 the English LIVE title")
    for lang, texts in (("en", en), ("de", de)):
        for key in ("f1t_tooltip", "f1t_liveTitle"):
            check(texts[key].count("%") == 1 and texts[key].count("%s") == 1, f"PKG-002 {lang} {key} holds exactly one %s")
    # the German texts reach the page
    game = new_game(language="de")
    game.seen("A", "Alpha")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    check(game.ev("modHeaders(frame)[1].text") == de["f1t_section"] == "F1-Hilfe Einträge", "PKG-002 the German section name")


@test
def loaded_files_ship():
    for rel in (SCRIPT, MODDESC.findtext("iconFilename"), "translations/translation_en.xml", "translations/translation_de.xml"):
        check((ROOT / rel).is_file(), f"PKG-003 {rel} ships with the mod")


@test
def docs_name_what_the_code_uses():
    game = new_game()
    path = game.ev("F1Toggle:getSettingsDirectory() .. F1Toggle.SETTINGS_FILENAME").replace("/profile/", "")
    check(path == "modSettings/FS25_F1Toggle/F1Toggle.xml", f"PKG-004 the code's settings file: {path}")
    commands = sorted(game.ev("consoleCommands").keys())
    check(commands == ["f1tList", "f1tShowAll"], f"PKG-004 the code's console commands: {commands}")
    en, de = l10n("en"), l10n("de")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    modhub = (ROOT / "modhub/README.md").read_text(encoding="utf-8")
    docs = {"description/en": MODDESC.findtext("description/en"), "description/de": MODDESC.findtext("description/de"),
            "README.md": readme, "modhub/README.md": modhub}
    for name, text in docs.items():
        for needed in (path, 'hidden="true"', *commands):
            check(needed in text, f"PKG-004 {name} names {needed}")
    for name in ("description/en", "README.md", "modhub/README.md"):
        check(en["f1t_section"] in docs[name], f"PKG-004 {name} names the section {en['f1t_section']}")
    check(de["f1t_section"].replace(" ", "") in docs["description/de"].replace(" ", "").replace('"', ""),
          "PKG-004 the German description names the section F1-Hilfe Einträge")
    # the file really takes hidden="true"
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle><action name="X" hidden="true"/></f1Toggle>'
    check(new_game(files=files).ev("F1Toggle.hiddenActions.X") is True, 'PKG-004 hidden="true" in the file hides')


def modhub_descriptions():
    """The three description blocks of the ModHub upload page, by language."""
    text = (ROOT / "modhub/README.md").read_text(encoding="utf-8")
    blocks = {}
    for lang in ("English", "German", "French"):
        part = text.split(f"## Description {lang}\n```text\n", 1)[1]
        blocks[lang] = part.split("\n```", 1)[0]
    return blocks


@test
def descriptions_say_where_the_action_shows():
    hub = modhub_descriptions()
    docs = {"description/en": (MODDESC.findtext("description/en"), "tooltip names its action"),
            "description/de": (MODDESC.findtext("description/de"), "Tooltip jedes Eintrags nennt die zugehörige Aktion"),
            "modhub English": (hub["English"], "tooltip names its action"),
            "modhub German": (hub["German"], "Tooltip jedes Eintrags nennt die zugehörige Aktion"),
            "modhub French": (hub["French"], "l'infobulle de chaque entrée indique son action")}
    for name, (text, needed) in docs.items():
        check(needed in text, f"PKG-007 {name} says the tooltip names the action")
        for wrong in ("next to it", "mit der zugehörigen Aktion.", "à côté"):
            check(wrong not in text, f"PKG-007 {name} doesn't say the action is next to the name ({wrong})")
    # the code: the row's title is the label alone, the action name only in its tooltip
    game = new_game()
    game.seen("SOME_ACTION", "Some label")
    game.run("frame = newSettingsFrame(); openPage(frame)")
    row = list(game.ev("modRows(frame)").values())[0]
    check(row.elements[2].text == "Some label" and "SOME_ACTION" in row.elements[1].elements[1].text,
          "PKG-007 the row shows the label; the action name is in the tooltip")


@test
def versions_and_patch_notes_agree():
    version = MODDESC.findtext("version")
    hub = (ROOT / "modhub/README.md").read_text(encoding="utf-8")
    spaced = " ".join(f"`{n}`" for n in version.split("."))
    check(f"| Version | {spaced} |" in hub, f"PKG-008 modhub/README.md gives the modDesc version {version}")
    for lang in ("en", "de"):
        check(f"Changelog {version}:" in MODDESC.findtext(f"description/{lang}"),
              f"PKG-008 the {lang} description has a changelog for {version}")
    notes = (ROOT / "PATCH_NOTES.md").read_text(encoding="utf-8")
    check(f"\n## {version}\n" in notes, f"PKG-008 PATCH_NOTES.md has a section for {version}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("[PATCH_NOTES.md](PATCH_NOTES.md)" in readme and "\n### 1.0.0." not in readme,
          "PKG-008 the README points to PATCH_NOTES.md and keeps no patch notes of its own")


@test
def loading_the_script():
    files = Files()
    files.vfs[SETTINGS_PATH] = '<f1Toggle><action name="X" hidden="true"/></f1Toggle>'
    game = new_game(load_map=False, files=files)
    check(game.ev("listeners[1] == F1Toggle and #listeners == 1"), "PKG-010 the mod's event listener is registered")
    check(game.ev("InputBinding.f1tHooked") is True and game.ev("InGameMenuSettingsFrame.f1tHooked") is True,
          "PKG-010 the hooks are installed")
    check(game.ev("F1Toggle.hiddenActions.X") is True, "PKG-010 the settings file is read")
    check(game.ev("F1Toggle.MOD_NAME") == "FS25_F1Toggle", "PKG-010 the mod's name")


@test
def leaving_a_savegame():
    files = Files()
    game = new_game(files=files)
    game.seen("A", "Alpha")
    game.hide("A")
    game.register("B")
    game.run("g_gui.visible = true")
    game.hide("A")
    writes = files.writes
    game.run("F1Toggle:deleteMap()")
    check(files.writes == writes + 1, "PKG-011 the settings file is written")
    check(game.ev("consoleCommands.f1tList") is None and game.ev("consoleCommands.f1tShowAll") is None,
          "PKG-011 the console commands are removed")
    check(game.ev("next(F1Toggle.events)") is None and game.ev("next(F1Toggle.newEvents)") is None
          and game.ev("next(F1Toggle.pendingActions)") is None,
          "PKG-011 tracked events, new events and waiting changes are forgotten")
    check(game.ev("F1Toggle.hiddenActions.A") is True and game.ev("F1Toggle.actions.A.wasShown") is True,
          "PKG-011 the hidden choices and the actions seen stay")
    check(game.listed() == ["A"], "PKG-011 the list still holds them")


# The three roles as the game sets them up: a dedicated server has no g_client, a client no g_server, single player
# both. The mod must not look at either: it sends nothing and gives the same result everywhere.
ROLES = {
    "server": "g_client = nil",
    "client": "g_server = nil",
    "single player": "",
}


@test
def nothing_over_the_network():
    results = {}
    for role, setup in ROLES.items():
        game = new_game(modmux=True, setup=setup)
        a = game.seen("A", "Alpha")
        b = game.seen("B", "Beta")
        game.hide("A")
        game.run("frame = newSettingsFrame(); openPage(frame); modRows(frame)[2].elements[1]:click(BinaryOptionElement.STATE_LEFT)")
        after_row = game.files.actions() if SETTINGS_PATH in game.files.vfs else None
        game.run("g_modMux.byId['f1Toggle.A'].set(true)")
        listing = game.console("f1tList")
        game.console("f1tShowAll")
        game.run("g_gui.visible = true")
        game.hide("B")
        game.run("g_gui.visible = false")
        game.step()
        visible = (game.visible(a), game.visible(b))
        game.run(f"g_inputBinding:removeActionEvent({a!r})")
        game.run("F1Toggle:deleteMap()")
        used = list(game.ev("netUsed").values())
        check(used == [], f"PKG-020 {role}: no network, mission or event access: {used}")
        check(list(game.files.vfs) in ([SETTINGS_PATH], []), f"PKG-020 {role}: nothing but the player's own settings file")
        saved = game.files.actions() if SETTINGS_PATH in game.files.vfs else None
        results[role] = (after_row, listing, visible, saved, game.files.writes)
    check(results["server"][0] == [("A", "Alpha", "true"), ("B", "Beta", "true")],
          f"PKG-020 the server saves its own choices: {results['server'][0]}")
    check(results["server"] == results["client"] == results["single player"],
          f"PKG-020 the same on a server, a client and in single player: {results}")


@test
def no_error_catching():
    src = (ROOT / SCRIPT).read_text(encoding="utf-8")
    code = "\n".join(line.split("--", 1)[0] for line in src.splitlines())
    check("pcall" not in code, "PKG-005 the script catches no errors: no pcall or xpcall")
    # an error inside the mod reaches the caller (and so the game's log)
    game = new_game()
    game.run("F1Toggle.getActionLabel = function() error('boom') end")
    game.seen("A", "Alpha")
    raised = False
    try:
        game.run("frame = newSettingsFrame(); openPage(frame)")
    except Exception as e:  # a LuaError from lupa
        raised = "boom" in str(e)
    check(raised, "PKG-005 a script error is not swallowed")


@test
def no_keys_of_its_own():
    check(MODDESC.find("actions") is None and MODDESC.find("inputBinding") is None,
          "PKG-006 modDesc has no actions and no inputBinding")
    game = new_game(modmux=True)
    game.step()
    game.run("frame = newSettingsFrame(); openPage(frame)")
    game.console("f1tList")
    game.run("F1Toggle:deleteMap()")
    check(game.ev("countCalls('registerActionEvent')") == 0, "PKG-006 the script registers no action event")
    for lang, first, keys in (("en", "Description: ", "Hotkeys: none"), ("de", "Beschreibung: ", "Tastenkombinationen: keine")):
        lines = MODDESC.findtext(f"description/{lang}").strip().splitlines()
        check(lines[0].startswith(first) and lines[1].startswith(keys)
              and lines[2] == "GitHub: https://github.com/DTM-Mods/FS25_F1Toggle",
              f"PKG-006 the {lang} description opens in the ModHub layout: {lines[:3]}")
