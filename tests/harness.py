"""A small stand-in for Farming Simulator 25, enough to run F1 Toggle's real script offline.

The shipped script (scripts/F1Toggle.lua, the one file modDesc.xml loads) is loaded unchanged into Lua 5.1 (the lupa
package) on top of stubs for the engine globals it touches: the input binding, the settings page and its GUI
elements, XML files, the console, the GUI, ModMux. The settings file in modSettings lives in memory.

Tests use `test` to register themselves, `check` to assert, and `new_game()` for a fresh game with the mod loaded.
F1T_MOD_ROOT (environment) points the tests at another copy of the mod, for the mutation check.
"""
import os
import pathlib
import re
import xml.etree.ElementTree as ET

try:
    import lupa.lua51 as lupa_lua  # lupa 2.x ships several Lua versions; the game runs 5.1
except ImportError:  # pragma: no cover - older lupa with one embedded Lua
    import lupa as lupa_lua

ROOT = pathlib.Path(os.environ.get("F1T_MOD_ROOT") or pathlib.Path(__file__).resolve().parent.parent).resolve()
SCRIPT = "scripts/F1Toggle.lua"
PROFILE = "/profile/"
SETTINGS_PATH = PROFILE + "modSettings/FS25_F1Toggle/F1Toggle.xml"

# GIANTS Lua has `continue`, Lua 5.1 doesn't: the copy the tests load turns it into an empty `do end`, the way
# DTM-Mods/.github ci/fs25_mod.py does in its Lua check. The shipped file is never changed.
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def l10n(language):
    root = ET.parse(ROOT / f"translations/translation_{language}.xml").getroot()
    return {t.get("name"): t.get("text") for t in root.iter("text")}


# ---------------------------------------------------------------------------------------------------------------
# Files: an in-memory modSettings folder, XML in GIANTS' path syntax
# ---------------------------------------------------------------------------------------------------------------

class Files:
    def __init__(self):
        self.vfs = {}          # path -> text
        self.folders = []
        self.handles = {}      # handle -> [path, root element]
        self.next_handle = 1
        self.fail_create = False
        self.writes = 0

    def xml(self, path=SETTINGS_PATH):
        return ET.fromstring(self.vfs[path])

    def actions(self, path=SETTINGS_PATH):
        """The saved actions as (name, text, hidden) tuples, in file order."""
        return [(a.get("name"), a.get("text"), a.get("hidden")) for a in self.xml(path).findall("action")]

    # engine functions -----------------------------------------------------------------------------------------
    def fileExists(self, path):
        return path in self.vfs

    def createFolder(self, path):
        self.folders.append(path)

    def _new_handle(self, path, root):
        h = self.next_handle
        self.next_handle += 1
        self.handles[h] = [path, root]
        return h

    def loadXMLFile(self, name, path):
        if path not in self.vfs:
            return 0
        try:
            root = ET.fromstring(self.vfs[path])
        except ET.ParseError:
            return 0
        return self._new_handle(path, root)

    def createXMLFile(self, name, path, root_name):
        if self.fail_create:
            return 0
        return self._new_handle(path, ET.Element(root_name))

    def _node(self, handle, key, create=False):
        root = self.handles[int(handle)][1]
        path, _, attr = key.partition("#")
        parts = path.split(".")
        if parts[0] != root.tag:
            return None, attr
        node = root
        for part in parts[1:]:
            m = re.fullmatch(r"(\w+)(?:\((\d+)\))?", part)
            name, idx = m.group(1), int(m.group(2) or 0)
            children = [c for c in node if c.tag == name]
            while create and len(children) <= idx:
                children.append(ET.SubElement(node, name))
            if idx >= len(children):
                return None, attr
            node = children[idx]
        return node, attr

    def _get(self, handle, key):
        node, attr = self._node(handle, key)
        if node is None:
            return None
        return node.get(attr) if attr else node.text

    def getXMLString(self, handle, key):
        return self._get(handle, key)

    def getXMLInt(self, handle, key):
        v = self._get(handle, key)
        return int(v) if v is not None else None

    def getXMLBool(self, handle, key):
        v = self._get(handle, key)
        return None if v is None else v.strip().lower() == "true"

    def hasXMLProperty(self, handle, key):
        node, attr = self._node(handle, key)
        return node is not None and (not attr or node.get(attr) is not None)

    def setXMLString(self, handle, key, value):
        node, attr = self._node(handle, key, create=True)
        node.set(attr, str(value))

    def setXMLInt(self, handle, key, value):
        node, attr = self._node(handle, key, create=True)
        node.set(attr, str(int(value)))

    def setXMLBool(self, handle, key, value):
        node, attr = self._node(handle, key, create=True)
        node.set(attr, "true" if value else "false")

    def saveXMLFile(self, handle):
        path, root = self.handles[int(handle)]
        self.vfs[path] = ET.tostring(root, encoding="unicode")
        self.writes += 1

    def delete(self, handle):
        self.handles.pop(int(handle), None)


# ---------------------------------------------------------------------------------------------------------------
# The game, as far as the script uses it
# ---------------------------------------------------------------------------------------------------------------

GAME = r"""
logs = {}
Logging = {}
function Logging.warning(fmt, ...) logs[#logs + 1] = "Warning: " .. string.format(fmt, ...) end
function print(s) logs[#logs + 1] = tostring(s) end
function logged(text)
    for _, l in ipairs(logs) do if string.find(l, text, 1, true) then return l end end
    return nil
end
function countLogged(text)
    local n = 0
    for _, l in ipairs(logs) do if string.find(l, text, 1, true) then n = n + 1 end end
    return n
end

g_currentModName = "FS25_F1Toggle"
function getUserProfileAppPath() return "/profile/" end
function utf8ToLower(s) return string.lower(s) end

-- GIANTS' Utils, the two the mod uses
Utils = {
    overwrittenFunction = function(old, new) return function(self, ...) return new(self, old, ...) end end,
    appendedFunction = function(old, new)
        if old == nil then return new end
        return function(...) old(...) return new(...) end
    end,
}

-- network and mission, watched: the mod must not touch them (PKG-020)
netUsed = {}
local function watched(name)
    return setmetatable({}, {__index = function(_, k)
        netUsed[#netUsed + 1] = name .. "." .. tostring(k)
        return function() end
    end})
end
g_server, g_client, g_currentMission, Event = watched("g_server"), watched("g_client"), watched("g_currentMission"), watched("Event")
for _, n in ipairs({"streamWriteBool", "streamReadBool", "streamWriteInt32", "streamReadInt32", "streamWriteString",
        "streamReadString", "streamWriteUIntN", "streamReadUIntN", "streamWriteFloat32", "streamReadFloat32", "InitEventClass"}) do
    _G[n] = function() netUsed[#netUsed + 1] = n end
end

-- the input binding: events by id, every call recorded
calls = {}
local function rec(name, ...) calls[#calls + 1] = {name = name, args = {...}, n = select("#", ...)} end
function countCalls(name)
    local c = 0
    for _, call in ipairs(calls) do if call.name == name then c = c + 1 end end
    return c
end
InputBinding = {}
nextEventId = 0
registerResult = nil   -- set to {..} to make registerActionEvent return these values instead
function InputBinding:registerActionEvent(actionName, target, callback, triggerUp, triggerDown, triggerAlways, startActive)
    rec("registerActionEvent", actionName, target, callback, triggerUp, triggerDown, triggerAlways, startActive)
    if registerResult ~= nil then return unpack(registerResult, 1, registerResult.n) end
    nextEventId = nextEventId + 1
    local id = "event" .. nextEventId
    self.events[id] = {actionName = actionName, target = target, callback = callback, textVisible = true,
        active = startActive ~= false}
    return true, id, "colliding"
end
function InputBinding:setActionEventTextVisibility(eventId, isVisible)
    rec("setActionEventTextVisibility", eventId, isVisible)
    local e = self.events[eventId]
    if e ~= nil then e.textVisible = isVisible end
    return "visibility done", eventId
end
function InputBinding:setActionEventText(eventId, text)
    rec("setActionEventText", eventId, text)
    local e = self.events[eventId]
    if e ~= nil then e.text = text end
    return "text done"
end
function InputBinding:setActionEventActive(eventId, isActive)
    rec("setActionEventActive", eventId, isActive)
    local e = self.events[eventId]
    if e ~= nil then e.active = isActive end
end
function InputBinding:removeActionEvent(eventId)
    rec("removeActionEvent", eventId)
    if eventId ~= nil then self.events[eventId] = nil end
    return "removed"
end
function InputBinding:removeActionEventsByTarget(target)
    rec("removeActionEventsByTarget", target)
    for id, e in pairs(self.events) do if e.target == target then self.events[id] = nil end end
    return "removed by target"
end
function InputBinding:getActionByName(name) return self.nameActions[name] end
g_inputBinding = setmetatable({events = {}, nameActions = {}}, {__index = InputBinding})

-- helpers for the tests: an owner registers an event, sets its text, its visibility; the key is pressed
function register(actionName, target)
    local ok, id = g_inputBinding:registerActionEvent(actionName, target or "owner", function() pressed = (pressed or 0) + 1 end, false, true, false, true)
    return id
end
function visible(id) return g_inputBinding.events[id].textVisible end
function press(id)
    local e = g_inputBinding.events[id]
    if e ~= nil and e.active then e.callback() end
end
function step() F1Toggle:update(16) end

-- the GUI
g_gui = {visible = false}
function g_gui:getIsGuiVisible() return self.visible end
FocusManager = {nextId = 0}
function FocusManager:serveAutoFocusId() self.nextId = self.nextId + 1 return "focus" .. self.nextId end
BinaryOptionElement = {STATE_LEFT = 1, STATE_RIGHT = 2}

Element = {}
Element.__index = Element
function newElement(fields)
    local e = setmetatable(fields or {}, Element)
    e.elements = e.elements or {}
    for _, c in ipairs(e.elements) do c.parent = e end
    return e
end
function Element:clone(parent)
    local function copy(src, par)
        local c = setmetatable({}, getmetatable(src))
        for k, v in pairs(src) do if k ~= "parent" and k ~= "elements" then c[k] = v end end
        c.elements, c.parent = {}, par
        for i, child in ipairs(src.elements) do c.elements[i] = copy(child, c) end
        return c
    end
    local c = copy(self, parent)
    if parent ~= nil then table.insert(parent.elements, c) end
    return c
end
function Element:delete()
    if self.parent ~= nil then
        for i, e in ipairs(self.parent.elements) do
            if e == self then table.remove(self.parent.elements, i) break end
        end
    end
    self.deleted = true
end
function Element:setText(t) self.text = t end
function Element:invalidateLayout() self.invalidated = (self.invalidated or 0) + 1 end
function Element:setCallback(callbackName, functionName) self.callbackName, self.callbackFunction = callbackName, functionName end
function Element:setDisabled(d) self.disabled = d end
function Element:setTexts(t) self.texts = t end
function Element:setIsChecked(checked, skipAnimation, forceEvent)
    self.checked, self.skipAnimation, self.forceEvent = checked, skipAnimation, forceEvent
end
function Element:getIsChecked() return self.checked end
function Element:reloadFocusHandling(b) self.focusReloaded = b end
-- the player switches the option: left = Hidden, right = Shown
function Element:click(state)
    self.checked = state == BinaryOptionElement.STATE_RIGHT
    return self.target[self.callbackFunction](self.target, state, self)
end

openOrder = {}
InGameMenuSettingsFrame = {}
function InGameMenuSettingsFrame.onFrameOpen(self)
    openOrder[#openOrder + 1] = "game"
    self.elementsAtGameOpen = self.layout ~= nil and #self.layout.elements or nil
end

-- the settings page: two section headers and one on/off row before the mod adds anything
function newSettingsFrame(opts)
    opts = opts or {}
    local option = newElement({name = "option", elements = {newElement({name = "tooltip", text = "game tooltip"})}})
    local title = newElement({name = "title", text = "Active suspension camera"})
    local rowElements = {option, title}
    if opts.rowWithoutTitle then rowElements = {option} end
    local row = newElement({name = "row", elements = rowElements})
    local elements = {}
    if not opts.noHeader then elements[#elements + 1] = newElement({name = "sectionHeader", text = "Controls"}) end
    elements[#elements + 1] = row
    if not opts.noHeader then elements[#elements + 1] = newElement({name = "sectionHeader", text = "Camera"}) end
    local layout = newElement({name = "layout", elements = elements})
    local frame = setmetatable({name = "ingameMenuSettings", layout = layout}, {__index = InGameMenuSettingsFrame})
    local layoutKey = opts.layoutKey or "generalSettingsLayout"
    if layoutKey ~= "none" then frame[layoutKey] = layout end
    local templateKey = opts.templateKey or "checkActiveSuspensionCamera"
    if templateKey == "checkWoodHarvesterAutoCutBox" then
        frame[templateKey] = row
    elseif templateKey ~= "none" then
        frame[templateKey] = option
    end
    frame.templateRow = row
    return frame
end
function openPage(frame) frame:onFrameOpen() openOrder[#openOrder + 1] = "done" end
function modRows(frame)
    local out = {}
    for _, e in ipairs(frame.layout.elements) do if e.f1tRow and e.name == "row" then out[#out + 1] = e end end
    return out
end
function modHeaders(frame)
    local out = {}
    for _, e in ipairs(frame.layout.elements) do if e.f1tRow and e.name == "sectionHeader" then out[#out + 1] = e end end
    return out
end
function rowFor(frame, label)
    for _, r in ipairs(modRows(frame)) do if r.elements[2].text == label then return r end end
    return nil
end

-- console and listeners
listeners = {}
function addModEventListener(l) listeners[#listeners + 1] = l end
consoleCommands = {}
function addConsoleCommand(name, description, functionName, target)
    consoleCommands[name] = {description = description, functionName = functionName, target = target}
end
function removeConsoleCommand(name) consoleCommands[name] = nil end
function runConsole(name, ...)
    local c = consoleCommands[name]
    return c.target[c.functionName](c.target, ...)
end

g_i18n = {texts = {}}
function g_i18n:getText(key) return self.texts[key] or ("Missing '" .. key .. "'") end
"""


MODMUX = r"""
g_modMux = {registered = {}, byId = {}}
function g_modMux.registerLiveSetting(setting)
    g_modMux.registered[#g_modMux.registered + 1] = setting
    g_modMux.byId[setting.id] = setting
end
"""


class Game:
    """One player's game with the mod loaded."""

    def __init__(self, lua, files):
        self.lua = lua
        self.files = files
        self.g = lua.globals()

    @property
    def f1t(self):
        return self.g.F1Toggle

    def run(self, code):
        return self.lua.execute(code)

    def ev(self, expr):
        return self.lua.eval(expr)

    def logged(self, text):
        return self.g.logged(text)

    def logs(self):
        return list(self.ev("logs").values())

    def load_map(self):
        self.run("F1Toggle:loadMap('map')")

    def step(self):
        self.run("step()")

    def listed(self):
        return list(self.ev("F1Toggle:getListedActionNames()").values())

    def register(self, action, target="owner"):
        return self.ev(f"register({action!r}, {target!r})" if not target.startswith("@") else
                       f"register({action!r}, {target[1:]})")

    def seen(self, action, text=None, target="owner"):
        """An owner registers an event for `action` (with its F1 text) and it stays visible for a frame."""
        eid = self.register(action, target)
        if text is not None:
            self.run(f"g_inputBinding:setActionEventText({eid!r}, {text!r})")
        self.step()
        return eid

    def visible(self, eid):
        return self.ev(f"visible({eid!r})")

    def hide(self, action, hidden=True):
        self.run(f"F1Toggle:setActionHidden({action!r}, {'true' if hidden else 'false'})")

    def console(self, name):
        return self.ev(f"runConsole({name!r})")


def load_script(lua, root=ROOT):
    src = (root / SCRIPT).read_text(encoding="utf-8")
    src = CONTINUE_RE.sub("do end", src)
    run = lua.eval("function(src, name) local fn, err = loadstring(src, name) if fn == nil then error(err, 0) end fn() end")
    run(src, "@" + SCRIPT)


def new_game(load_map=True, setup=None, files=None, modmux=False, language="en"):
    """A fresh game with the mod loaded. `setup` is Lua run after the stubs and before the mod's script."""
    files = files if files is not None else Files()
    lua = lupa_lua.LuaRuntime(unpack_returned_tuples=True)
    g = lua.globals()
    for name in ("fileExists", "createFolder", "loadXMLFile", "createXMLFile", "getXMLString", "getXMLInt",
                 "getXMLBool", "hasXMLProperty", "setXMLString", "setXMLInt", "setXMLBool", "saveXMLFile", "delete"):
        g[name] = getattr(files, name)
    lua.execute(GAME)
    texts = g.g_i18n.texts
    for k, v in l10n(language).items():
        texts[k] = v
    if modmux:
        lua.execute(MODMUX)
    if setup:
        lua.execute(setup)
    load_script(lua)
    game = Game(lua, files)
    if load_map:
        game.load_map()
    return game


def reload_script(game):
    """The game sources the mod's script again, as it does for every savegame."""
    load_script(game.lua)
