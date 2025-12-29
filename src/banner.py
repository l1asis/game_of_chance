import os
import sys
import time

from constants import VirtualKey, Style, Anchor, Align
from typing import Callable, Union

if os.name == "nt":
    import msvcrt
    import ctypes
    import ctypes.wintypes as wintypes
    user32 = ctypes.WinDLL('user32')
    kernel32 = ctypes.WinDLL('kernel32')

    STD_INPUT_HANDLE = -10
    STD_OUTPUT_HANDLE = -11
    STD_ERROR_HANDLE = -12

    class COORD(ctypes.Structure):
        _fields_ = [("X", wintypes.SHORT),
                    ("Y", wintypes.SHORT)]

    class SMALL_RECT(ctypes.Structure):
        _fields_ = [("Left", wintypes.SHORT),
                    ("Top", wintypes.SHORT),
                    ("Right", wintypes.SHORT),
                    ("Bottom", wintypes.SHORT)]

    class CONSOLE_SCREEN_BUFFER_INFO(ctypes.Structure):
        _fields_ = [("dwSize", COORD),
                    ("dwCursorPosition", COORD),
                    ("wAttributes", wintypes.WORD),
                    ("srWindow", SMALL_RECT),
                    ("dwMaximumWindowSize", COORD)]

    kernel32.GetStdHandle.argtypes = (wintypes.DWORD, )
    kernel32.GetStdHandle.restype = wintypes.HANDLE

    kernel32.GetConsoleScreenBufferInfo.argtypes = (wintypes.HANDLE, ctypes.POINTER(CONSOLE_SCREEN_BUFFER_INFO))
    kernel32.GetConsoleScreenBufferInfo.restype = wintypes.INT

    kernel32.SetConsoleCursorPosition.argtypes = (wintypes.HANDLE, COORD)
    kernel32.SetConsoleCursorPosition.restype = wintypes.INT

    kernel32.WriteConsoleW.argtypes = (wintypes.HANDLE, wintypes.LPCVOID, wintypes.DWORD, wintypes.LPDWORD, wintypes.LPVOID)
    kernel32.WriteConsoleW.restype = wintypes.INT

    user32.GetKeyState.argtypes = (wintypes.INT, )
    user32.GetKeyState.restype = wintypes.SHORT

    user32.GetKeyState.argtypes = (wintypes.INT, )
    user32.GetKeyState.restype = wintypes.SHORT
    
    user32.GetKeyboardState.argtypes = (ctypes.Array[ctypes.c_char],)
    user32.GetKeyboardState.restype = wintypes.BOOL

    def GetKeyboardState(buffer: ctypes.Array[ctypes.c_char]|None = None) -> ctypes.Array[ctypes.c_char]:
        if not buffer: buffer = ctypes.c_buffer(256)
        result: bool = user32.GetKeyboardState(buffer)
        return buffer

else:
    exit(-1)

BANNER = """\
▄██████╗░░████╗░▄███╗░███▄╗▄█████▄╗░░░░▄█████▄╗▄██████╗░░▄█████╗░██╗░░██╗░████╗░███╗░██╗░▄███▄╗░▄█████▄╗░░
██╔════╝░██╔═██╗██╔████╔██║██╔══╝█║░░░░██░░░██║██╔════╝░░██╔══██╗██▀█▄██║██╔═██╗████╗██║██╔══▀█ ██╔══╝█║░░
██║░░██╗░██████║██║╚██╔╝██║██████▀╝░░░░██░▓▓██║█████╗░░░░██║░░╚═╝██╔══██║██████║██╔████║██║░░▄▄╗██████▀╝░░
██║░░╚██╗██╔═██║██║░╚═╝░██║██╔══╝╔██╗░░▀█████▀╝██╔══╝░░░░██║░▓██╗██║░░██║██╔═██║██║░╚██║╚▀███▀╔╝██╔══╝╔██╗
╚██████╔╝╚═╝░╚═╝╚═╝░░░░░╚═╝▀██████╦═╝░░░╚═══╝░░╚═╝░░░░░░░╚█████╔╝╚═╝░░╚═╝╚═╝░╚═╝╚═╝░░╚═╝░░╚═══╝░▀██████╦═╝
░╚═════╝░░░░░░░░░░░░░░░░░░░░╚═════╝░░░░░░░░░░░░░░░░░░░░░░░╚════╝░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░╚═════╝░░"""
MEDIUM_BANNER = """\
╭── ╭─╮ .  . ╭─╮  ╭─╮ ╭─  ╭─╮ . . ╭─╮ . . ╭─╮ ╭─╮
│╭╮ │─│ │\/│ │_   │ │ │_  │   │─│ │─│ │\│ │   │_ 
│ │ │ │ │  │ │    ╰─╯ │   │   │ │ │ │ | | ╰─╯ │  
╰─╯          ╰─╯          ╰─╯                 ╰─╯
"""
SMALL_BANNER = """GAME OF CHANCE"""

SMALL_BANNER_PARTS = [SMALL_BANNER]
MEDIUM_BANNER_PARTS = MEDIUM_BANNER.split("\n")
BANNER_PARTS = BANNER.split("\n")

class ConsoleCursor():
    def __init__(self) -> None:
        self.hStandardOutput = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
        self.lpConsoleCursorInfo = CONSOLE_SCREEN_BUFFER_INFO()

    def write(self, string: str) -> int:
        buffer = ctypes.c_wchar_p(string)
        chars_written = wintypes.DWORD()
        kernel32.WriteConsoleW(self.hStandardOutput, buffer, len(string), chars_written, None)
        return chars_written

    def set_pos(self, x: int, y: int) -> None:
        kernel32.SetConsoleCursorPosition(self.hStandardOutput, COORD(x=x, y=y))

    def get_pos(self) -> tuple[int, int]:
        if kernel32.GetConsoleScreenBufferInfo(self.hStandardOutput, self.lpConsoleCursorInfo):
            return (self.lpConsoleCursorInfo.dwCursorPosition.X,
                    self.lpConsoleCursorInfo.dwCursorPosition.Y)
        else:
            return -1, -1

def justify(words: list[str], width: int) -> list[str]:
    justified, line, index, length, = [], [], 0, 0
    while index != len(words):
        word = words[index]
        if width - (length + len(word)) >= len(line):
            line.append(word)
            length += len(word)
        else:
            string, words_counter = "", len(line)
            for word in line:
                gaps = words_counter-1 if words_counter-1 >= 1 else 1
                fill = -((width-length)//-gaps)
                string += word + " "*fill
                length += fill
                words_counter -= 1
            justified.append(string)
            line.clear(); length = 0; continue
        index += 1
    justified.append((string := " ".join(line)) + " "*(width-len(string)))
    return justified

def ljust(string: str, width: int, fillchar: str, length: int|None = None) -> str:
    if not length: length = len(string)
    return f"{string}{fillchar*(width - length)}"

def rjust(string: str, width: int, fillchar: str, length: int|None = None) -> str:
    if not length: length = len(string)
    return f"{fillchar*(width - length)}{string}"

def center(string: str, width: int, fillchar: str, length: int|None = None) -> str:
    if not length: length = len(string)
    margin = width - length
    left = (margin // 2) + (margin & width & 1)
    return f"{fillchar*left}{string}{fillchar*(margin-left)}"

def fm(string: str, style: int, justify: tuple[Callable, int, str, bool]|None = None) -> str:
    end_reset = "" if string.endswith("\x1b[0m") else "\x1b[0m"
    if not justify:
        return f"\x1b[{style}m{string}{end_reset}"
    func, width, fillchar, do_fm_filling = justify
    if not do_fm_filling:
        return func(f"\x1b[{style}m{string}{end_reset}", width, fillchar, len(string))
    return f"\x1b[{style}m{func(string, width, fillchar, len(string))}{end_reset}"

def fg(string: str, r: int, g: int, b: int, justify: tuple[Callable, int, str, bool]|None = None) -> str:
    return fm(string, f"38;2;{r};{g};{b}", justify)

def bg(string: str, r: int, g: int, b: int, justify: tuple[Callable, int, str, bool]|None = None) -> str:
    return fm(string, f"48;2;{r};{g};{b}", justify)

def choose_banner(columns: int) -> list[str]:
    if columns >= 106: return BANNER_PARTS
    elif columns >= 49: return MEDIUM_BANNER_PARTS
    else: return SMALL_BANNER_PARTS

def exit():
    print("\x1bc\nExiting Game Of Chance...")
    sys.exit()

def clamp(value: int|float, min = -float("inf"), max = float("inf")) -> int|float:
    return min if value < min else max if value > max else value

class ObjectMeta(type):
    @staticmethod
    def wrap_displayed(method: Callable, object_type: str, object_callable: str):
        def outer(self: "Object", *args, **kwargs):
            result = None
            if self.is_active:
                if not (object_callable == "update" and not self.is_dynamic):
                    result = method(self, *args, **kwargs)
                for object in self.objects[object_type]:
                    if not self.check_object_destructor_flags(object):
                        getattr(object, object_callable)(*args, **kwargs)
            return result
        return outer

    def __new__(cls, name, bases, attrs):
        if "draw" in attrs:
            attrs["draw"] = cls.wrap_displayed(attrs["draw"], "static", "draw")
        if "update" in attrs:
            attrs["update"] = cls.wrap_displayed(attrs["update"], "dynamic", "update")
        return super(ObjectMeta, cls).__new__(cls, name, bases, attrs)

class Object(metaclass=ObjectMeta):
    def __init__(self,
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.CENTER,
                 is_relative: bool = False,
                 is_dynamic: bool = False,
                 do_apply_on_update: bool = False,
                 key_change_focus: VirtualKey|None = VirtualKey.TAB,
                 key_show_hotkeys_help: VirtualKey|None = VirtualKey.F1,
                 parent: Union["Object", None] = None):
        self.parent = parent # TODO: should also bind it ?
        self.pos = pos
        self.anchor = anchor
        self.is_relative = is_relative
        self.is_dynamic = is_dynamic
        self.do_apply_on_update = do_apply_on_update
        self.key_change_focus = key_change_focus
        self.key_show_hotkeys_help = key_show_hotkeys_help
        self.objects: dict[str, list[Object]] = {
            "connected": [],
            "static": [],
            "dynamic": [],
            "applied": [],
            "focused": [],
            "to_disconnect": [],
            "to_delete": []
        }
        self.bound_actions: dict[VirtualKey, Callable] = {}
        self.bound_descriptions: dict[VirtualKey, str] = {}
        self.focused_at = 0
        self.block_focus = False
        self.next_keypress_at = 0
        self.is_active = True
        self.is_to_disconnect = False
        self.is_to_delete = False

    @property
    def pos(self):
        return self._pos
    @pos.setter
    def pos(self, value: tuple[int, int]):
        self._x = value[0] if value[0] >= 0 else 0
        self._y = value[1] if value[1] >= 0 else 0
        self._pos = (self._x, self._y)

    @property
    def x(self):
        return self._x
    @x.setter
    def x(self, value: int):
        self._x = value if value >= 0 else 0
        self._pos = (self._x, self._y)

    @property
    def y(self):
        return self._y
    @y.setter
    def y(self, value: int):
        self._y = value if value >= 0 else 0
        self._pos = (self._x, self._y)

    @property
    def focused_at(self):
        if self._focused_at >= len(self.objects["focused"]): self._focused_at = 0
        return self._focused_at
    @focused_at.setter
    def focused_at(self, value: int):
        self._focused_at = value

    def check_anchor(self, columns: int, lines: int, relative: tuple[int, int]|None = None) -> tuple[int, int]:
        if not relative and self.is_relative: 
            return self.check_anchor(self.parent.width, self.parent.height, self.check_parent_anchor())
        temp_x, temp_y = self.x, self.y
        if self.anchor:
            if self.anchor or self.anchor & Anchor.CENTER:
                if not relative:
                    temp_x, temp_y = ((columns-self.width+1)//2, clamp((lines-self.height+1)//2, 1))
                else:
                    temp_x, temp_y = (relative[0]+(columns-self.width+1)//2, relative[1]+(lines-self.height+1)//2)
            if self.anchor & Anchor.WEST:
                temp_x = 1 if not relative else relative[0]+1
            if self.anchor & Anchor.NORTH:
                temp_y = 1 if not relative else relative[1]+1
            if self.anchor & Anchor.EAST:
                temp_x = columns-self.width+1 if not relative else relative[0]+columns-self.width-1
            if self.anchor & Anchor.SOUTH:
                temp_y = clamp(lines-self.height+1, 1) if not relative else clamp(relative[1]+lines-self.height-1, 1)
        elif not self.anchor and relative:
            temp_x, temp_y = (relative[0]+temp_x, relative[1]+temp_y)
        return temp_x, temp_y

    def check_parent_anchor(self):
        return self.parent.check_anchor(self.parent.parent.width, self.parent.parent.height)
    
    def check_object_destructor_flags(self, __object: "Object") -> bool:
        if __object.is_to_disconnect: self.objects["to_disconnect"].append(__object); return True
        elif __object.is_to_delete: self.objects["to_delete"].append(__object); return True
        return False
    
    def check_disconnected_deleted_objects(self) -> None:
        if self.objects["to_disconnect"]:
            for __object in self.objects["to_disconnect"]:
                self.disconnect(__object)
            self.objects["to_disconnect"].clear()
        if self.objects["to_delete"]:
            for __object in self.objects["to_delete"]:
                __object.delete()
            self.objects["to_delete"].clear()

    def change_focus(self, __object: Union["Object", None] = None) -> None:
        if not __object:
            if self.objects["focused"] and not self.block_focus:
                self.focused_at = (self.focused_at+1) % len(self.objects["focused"])
            else:
                self.focused_at = 0
        elif __object in self.objects["focused"]:
            self.focused_at = self.objects["focused"].index(__object)

    def is_focused_on_me(self) -> bool:
        if self.parent.objects["focused"] and self is self.parent.objects["focused"][self.parent.focused_at]:
            return True
        return False
    
    def is_keypress_ready(self, delay: float = 0.2) -> bool:
        if self.next_keypress_at < (now := time.time()):
            self.next_keypress_at = now + delay
            return True
        return False

    def show_hotkeys_help(self) -> None:
        descriptions = self.bound_descriptions.copy()
        for dynamic_object in self.objects["dynamic"]:
            descriptions.update(dynamic_object.bound_descriptions)
        if descriptions:
            alert_width, alert_height, alert_elements = 55, 12, {}
            for no, (virtual_key, description) in enumerate(descriptions.items(), 1):
                string = f"\x1b[{Style.FG_BLACK};{Style.BG_WHITE}m<{virtual_key.name}>\x1b[0m - {description}"
                page = -(no // -(alert_height-4))
                if page not in alert_elements: alert_elements[page] = []
                alert_elements[page].append(Text(string, pos=(2, no+2), is_relative=True, align=Align.NONE))

            for page in range(1, max(alert_elements.keys())+1):
                alert_elements[page].append(Text("Hotkeys Help Window", anchor=Anchor.CENTER|Anchor.NORTH, is_relative=True, align=Align.NONE))
            Alert(alert_elements, alert_width, alert_height, anchor=Anchor.CENTER).loop()
            self.draw(*os.get_terminal_size())

    def loop(self, delay: float = 0.1, *args, **kwargs) -> None:
        columns, lines = -1, -1
        while True:
            if self.is_to_delete: break
            if self.key_change_focus and not self.block_focus and user32.GetKeyState(self.key_change_focus) & 0xF0 and self.is_keypress_ready():
                self.change_focus()
            if self.key_show_hotkeys_help and user32.GetKeyState(self.key_show_hotkeys_help) & 0xF0 and self.is_keypress_ready():
                self.show_hotkeys_help()
            if (columns, lines) != (terminal_size := os.get_terminal_size()):
                columns, lines = terminal_size
                print("\x1bc\x1b[?25l", sep="", end="", flush=True) # NOTE: or better "\x1b[2J" ?
                self.draw(columns, lines)
            self.update(columns, lines)
            self.check_disconnected_deleted_objects()
            time.sleep(delay)
        print("\x1bc\x1b[?25l", sep="", end="", flush=True) # NOTE: or better "\x1b[2J" ?
        if self.is_to_delete: self.delete()

    def draw(self, columns: int, lines: int, *args, **kwargs) -> None:
        ...

    def update(self, columns: int, lines: int, *args, **kwargs) -> None:
        for virtual_key, action in self.bound_actions.items():
            if user32.GetKeyState(virtual_key) & 0xF0 and self.is_keypress_ready(): action()
        ...
        for applied_object in self.objects["applied"]:
            applied_object.apply()
        ...
        self.draw(columns, lines)

    def apply(self, *args, **kwargs) -> None:
        ...

    def bind(self, virtual_key: VirtualKey, action : Callable, description: str = "") -> None:
        # TODO: maybe this should start a thread ? ...
        self.bound_actions[virtual_key] = action
        if description:
            self.bound_descriptions[virtual_key] = description
        if self not in self.parent.objects["focused"]:
            self.parent.objects["focused"].append(self)
    
    def unbind(self, virtual_key: VirtualKey) -> None:
        del self.bound_actions[virtual_key]
        if self.bound_descriptions.get(virtual_key, ""):
            del self.bound_descriptions[virtual_key]
        if self in self.parent.objects["focused"]:
            self.parent.objects["focused"].remove(self)

    def connect(self, __object: "Object") -> None:
        if __object.parent is not self:
            if __object.parent: __object.parent.disconnect(__object)
            __object.parent = self
        if __object.do_apply_on_update:
            self.objects["applied"].append(__object)
            __object.apply()
        if __object.bound_actions:
            self.objects["focused"].append(__object)
        if not __object.is_dynamic:
            self.objects["static"].append(__object)
        else:
            self.objects["dynamic"].append(__object)
        self.objects["connected"].append(__object)

    def disconnect(self, __object: "Object") -> None:
        __object.parent = None
        for __object_type in self.objects.keys():
            if __object in self.objects[__object_type]:
                self.objects[__object_type].remove(__object)

    def delete(self) -> None:
        for __object in self.objects["connected"]:
            __object.parent = None
        self.objects.clear()
        self.parent.disconnect(self)
        # NOTE: Even when this method was called it should still be dereferenced using `del`

class Terminal(Object):
    def __init__(self) -> None:
        super().__init__(pos=(1, 1), anchor=Anchor.NONE, is_relative=False, is_dynamic=True,
                         do_apply_on_update=False, parent=None)
        self._width, self._height = os.get_terminal_size()

    @property
    def size(self) -> tuple[int, int]:
        self.update_size()
        return self._width, self._height

    @property
    def width(self) -> int:
        self.update_size()
        return self._width
    
    @property
    def height(self) -> int:
        self.update_size()
        return self._height
    
    def update_size(self, *args, **kwargs) -> None:
        if (self._width, self._height) != (terminal_size := os.get_terminal_size()):
            self._width, self._height = terminal_size

MAIN_TERMINAL = Terminal()

class Menu(Object):
    def __init__(self,
                 width: int,
                 height: int,
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.NONE,
                 is_relative: bool = False,
                 is_dynamic: bool = False,
                 parent: Object | Terminal = MAIN_TERMINAL) -> None:
        assert width >= 2 and height >= 2, "Wrong menu width or height (should be at least 2 symbols)"
        self.width, self.inner_width = width, width-2
        self.height, self.inner_height = height, height-2
        self.lines: list[str] = []
        super().__init__(pos=pos, anchor=anchor, is_relative=is_relative, is_dynamic=is_dynamic, parent=parent)
        self.update_size(self.width, self.height)

    def update_size(self, width: int|None = None, height: int|None = None) -> None:
        if width is not None: self.width, self.inner_width = width, width-2
        if height is not None: self.height, self.inner_height = height, height-2
        self.lines.clear()
        for index in range(self.height):
            if not index:
                self.lines.append("╭" + "─"*self.inner_width + "╮")
            elif index == self.height-1:
                self.lines.append("╰" + "─"*self.inner_width + "╯")
            else:
                self.lines.append("│" + " "*self.inner_width + "│")
        for applied_object in self.objects["applied"]:
            applied_object.apply()

    def draw(self, columns, lines) -> None:
        x, y = self.check_anchor(columns, lines)
        for index, line in enumerate(self.lines):
            print(f"\x1b[{y+index};{x}H" + line, sep="", end="", flush=True)

class MenuHorizontalBar(Object):
    def __init__(self,
                 rel_pos: tuple[int, int],
                 stop_at_border: bool = True,
                 parent: Menu | Terminal = MAIN_TERMINAL):
        super().__init__(pos=rel_pos, anchor=Anchor.NONE, do_apply_on_update=True, parent=parent)
        self.stop_at_border = stop_at_border

    def apply(self) -> None:
        assert 0 < self.x < self.parent.width and 0 < self.y < self.parent.height, "Wrong relative position for the menu bar."
        left, right, new_line = True, True, ""
        i, line = 0, self.parent.lines[self.y]
        while self.x-i > -1 or self.x+i < self.parent.width:
            if not i:
                new_line += self.modify_char(line[self.x], self.x)[0]
            else:
                if self.x-i > -1:
                    if left: left_char, left = self.modify_char(line[self.x-i], self.x-i)
                    else: left_char = line[self.x-i]
                    new_line = left_char + new_line
                if self.x+i < self.parent.width:
                    if right: right_char, right = self.modify_char(line[self.x+i], self.x+i)
                    else: right_char = line[self.x+i]
                    new_line += right_char
            i += 1
        self.parent.lines[self.y] = new_line
        # TODO: what if the menu changes it's sizes ? ...

    def modify_char(self, char: str, index: int) -> tuple[str, bool]:
        if char == "│":
            if not index or (self.stop_at_border and index < self.x): return "├", False
            elif index == self.parent.width-1 or (self.stop_at_border and index > self.x): return "┤", False
            else: return "┼", True
        elif char == "├":
            if index > self.x: return "┼", False
            return "├", False
        elif char == "┤":
            if index < self.x: return "┼", False
            return "┤", False
        elif char == "┼": return "┼", False
        elif char == " ": return "─", True
        else: return char, True
    
class MenuVerticalBar(Object):
    def __init__(self,
                 rel_pos: tuple[int, int],
                 stop_at_border: bool = True,
                 parent: Menu | Terminal = MAIN_TERMINAL):
        super().__init__(pos=rel_pos, anchor=Anchor.NONE, do_apply_on_update=True, parent=parent)
        self.stop_at_border = stop_at_border

    def apply(self) -> None:
        assert 0 < self.x < self.parent.width and 0 < self.y < self.parent.height, "Wrong relative position for the menu bar."
        i, up, down = 0, True, True
        while self.y-i > -1 or self.y+i < self.parent.height:
            if not i: self.parent.lines[self.y] = self.parent.lines[self.y][:self.x] + \
                                                  self.modify_char(self.parent.lines[self.y][self.x], self.y)[0] + \
                                                  self.parent.lines[self.y][self.x+1:]
            else:
                if self.y-i > -1:
                    line = self.parent.lines[self.y-i]
                    if up: 
                        up_char, up = self.modify_char(line[self.x], self.y-i)
                        self.parent.lines[self.y-i] = line[:self.x] + up_char + line[self.x+1:]
                if self.y+i < self.parent.height:
                    line = self.parent.lines[self.y+i]
                    if down: 
                        down_char, down = self.modify_char(line[self.x], self.y+i)
                        self.parent.lines[self.y+i] = line[:self.x] + down_char + line[self.x+1:]
            i += 1
        # # TODO: what if the menu changes it's sizes ? ...

    def modify_char(self, char: str, index: int) -> tuple[str, bool]:
        if char == "─":
            if not index or (self.stop_at_border and index < self.y): return "┬", False
            elif index == self.parent.height-1 or (self.stop_at_border and index > self.y): return "┴", False
            else: return "┼", True
        elif char == "┬":
            if index > self.y: return "┼", False
            return "┬", False
        elif char == "┴":
            if index < self.y: return "┼", False
            return "┴", False
        elif char == "┼":
            return "┼", False
        elif char == " ": return "│", True
        else: return char, True

class Text(Object):
    def __init__(self,
                 string: str,
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.NONE,
                 align: int = Align.LEFT,
                 fillchar: str = " ",
                 is_relative: bool = False,
                 is_dynamic: bool = False,
                 parent: Object | Terminal = MAIN_TERMINAL) -> None:
        super().__init__(pos=pos, anchor=anchor, is_relative=is_relative, is_dynamic=is_dynamic, parent=parent)
        self.fillchar = fillchar
        self._align = align
        self.string = string

    @property
    def string(self):
        return self._string
    @string.setter
    def string(self, value: str):
        self._string = value
        self.parts = list(filter(None, self.string.split("\n")))
        self.width = len(max(self.parts, key=len))
        self.height = len(self.parts)
        self.align = self._align

    @property
    def align(self):
        return self._align
    @align.setter
    def align(self, value: int):
        self._align = value
        if value == Align.JUSTIFY: self.parts = justify(self.string.split(), self.width)
        else:
            for index, part in enumerate(self.parts):
                if value == Align.LEFT: self.parts[index] = part.ljust(self.width, self.fillchar)
                elif value == Align.RIGHT: self.parts[index] = part.rjust(self.width, self.fillchar)
                elif value == Align.CENTER: self.parts[index] = part.center(self.width, self.fillchar)

    def draw(self, columns, lines):
        for subline, part in enumerate(self.parts):
            x, y = self.check_anchor(columns, lines)
            print(f"\x1b[{y+subline};{x}H{part}", sep="", end="", flush=True)

class SliderText(Text):
    def __init__(self,
                 string: str,
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.NONE,
                 align: int = Align.LEFT,
                 fillchar: str = " ",
                 is_relative: bool = True,
                 parent: Object | Terminal = MAIN_TERMINAL) -> None:
        super().__init__(string=string, pos=pos, anchor=anchor, align=align, fillchar=fillchar, is_relative=is_relative, is_dynamic=True, parent=parent)
        self.slider_x = self.x
    
    def update(self, columns, lines) -> None:
        # TODO: What if the slider is not related to the menu ?...
        parent_width = self.parent.width if type(self.parent) != Menu else self.parent.inner_width
        index = parent_width - self.slider_x
        diff = parent_width - self.width
        for subline, part in enumerate(self.parts):
            x, y = self.check_anchor(columns, lines)
            right = part[:max(0, index)]
            left = part[index - (diff if diff < 0 else 0):][:parent_width]
            between = ' '*(self.slider_x-len(left) if right else max(0, parent_width-len(left)))
            print(f"\x1b[{y+subline};{x-self.x+1}H{left}{between}{right}", sep="", end="", flush=True)
        if self.slider_x < (limit := max(parent_width, self.width)): self.slider_x += 1
        else: self.slider_x = clamp(self.slider_x - limit, 1)

class Options(Object):
    def __init__(self,
                 pages: list[dict[str, Callable]],
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.NONE,
                 show_current_page: bool = False,
                 is_relative: bool = True,
                 parent: Object | Terminal = MAIN_TERMINAL) -> None:
        super().__init__(pos=pos, anchor=anchor, is_relative=is_relative, is_dynamic=True, parent=parent)
        self.show_current_page = show_current_page
        self.pages, self.last_page, self.current_page = pages, 0, 0
        self.choices, self.current_choice = [{index: name for index, name in enumerate(page)} for page in pages], 0
        self.width = max([len(max(choice.values(), key=len)) for choice in self.choices])
        self.height = max([len(choice) for choice in self.choices])
        self.bind(VirtualKey.UP, self.previous_option, "Select the previous option.")
        self.bind(VirtualKey.DOWN, self.next_option, "Select the next option.")
        self.bind(VirtualKey.LEFT, self.previous_page, "Go to the previous page.")
        self.bind(VirtualKey.RIGHT, self.next_page, "Go to the next page.")
        self.bind(VirtualKey.ESCAPE, self.confirm_choice, "Confirm (and run) the selected option.")

    def previous_option(self):
        if self.current_choice > 0: self.current_choice -= 1
        else: self.current_choice = 0

    def next_option(self):
        if self.current_choice < len(self.choices[self.current_page])-1: self.current_choice += 1
        else: self.current_choice = len(self.choices[self.current_page])-1

    def previous_page(self):
        self.last_page = self.current_page
        if self.current_page > 0: self.current_page -= 1

    def next_page(self):
        self.last_page = self.current_page
        if self.current_page < len(self.pages)-1: self.current_page += 1

    def confirm_choice(self):
        self.pages[self.current_page][self.choices[self.current_page][self.current_choice]]()

    def update(self, columns, lines) -> None:
        if self.is_focused_on_me():
            for virtual_key, action in self.bound_actions.items():
                if user32.GetKeyState(virtual_key) & 0xF0 and self.is_keypress_ready(): action()
        self.draw(columns, lines)

    def draw(self, columns, lines):
        for index, name in self.choices[self.current_page].items():
            x, y = self.check_anchor(columns, lines)
            if index == self.current_choice: 
                string = f"\x1b[{Style.FG_BLACK};{Style.BG_WHITE}m{name}\x1b[0m"
            else:
                string = name
            last_string_length = len(self.choices[self.last_page].get(index, "")) if self.last_page is not None else 0
            print(f"\x1b[{y+index};{x}H{index+1}. {string}{' '*(last_string_length-len(name))}", sep="", end="", flush=True)
        for cleaning_index in range(index+1, self.height):
            last_cleaning_string_length = len(self.choices[self.last_page].get(cleaning_index, "")) if self.last_page is not None else 0
            if last_cleaning_string_length:
                print(f"\x1b[{y+cleaning_index};{x}H{' '*(last_cleaning_string_length+3)}", sep="", end="", flush=True)
        if self.last_page is not None: self.last_page = None
        if self.show_current_page:
            page_string = f"{self.current_page+1}/{len(self.pages)}"
            if type(self.parent) == Menu:
                parent_x, parent_y = self.check_parent_anchor()
                print(f"\x1b[{parent_y+self.parent.height-1};{parent_x+((self.parent.width)//2)}H{page_string}", sep="", end="", flush=True)
            elif type(self.parent) == Terminal:
                print(f"\x1b[{y+self.height};{x+(self.width//2)}H{page_string}", sep="", end="", flush=True)

class FormField:
    def __init__(self, name: str,
                 value_type: str,
                 min_length: int = 6,
                 max_length: int = 32,
                 is_important: bool = False,
                 is_secret: bool = False,
                 separator: str = ",") -> None:
        assert value_type in ("str", "int", "float", "list"), f"Wrong value type for the field with the name {name}"
        self.name = name
        self.value_type = value_type
        self.min_length = min_length # only if the `is_important` is set
        self.max_length = max_length
        self.is_important = is_important
        self.is_secret = is_secret
        self.separator = separator # only if the `value_type` is "list"

STRING_PRINTABLE = {'0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i',
                    'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', 'A', 'B',
                    'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U',
                    'V', 'W', 'X', 'Y', 'Z', '!', '"', '#', '$', '%', '&', "'", '(', ')', '*', '+', ',', '-', '.',
                    '/', ':', ';', '<', '=', '>', '?', '@', '[', '\\', ']', '^', '_', '`', '{', '|', '}', '~', ' ',
                    '\t', '\n', '\r', '\x0b', '\x0c'}
STRING_DIGITS = {'0', '1', '2', '3', '4', '5', '6', '7', '8', '9'}
STRING_DIGITS_FLOAT = {'0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.'}

class Form(Menu):
    def __init__(self,
                 messages: list[str],
                 fields: list[FormField],
                 width: int,
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.CENTER,
                 is_relative: bool = False,
                 parent: Object|Terminal = MAIN_TERMINAL) -> None:
        super().__init__(width=width, height=len(messages)+len(fields)+4, pos=pos, anchor=anchor, is_relative=is_relative, is_dynamic=True, parent=parent)
        self.messages = messages
        self.fields = fields
        self.answers = {field: "" for field in fields}
        self.blocked = False
        self.accepted = False
        self.current_field = 0
        self.connect(MenuHorizontalBar((3, len(messages)+1), parent=self))
        self.bind(VirtualKey.ESCAPE, self.fill_field_or_accept_form, "Fill the field or accept the form.")
        self.bind(VirtualKey.UP, self.previous_field, "Go to the previous field.")
        self.bind(VirtualKey.DOWN, self.next_field, "Go to the next field.")

        # TODO: add `draw`, `update`, actual bindings ...
        # NOTE: should it actually inherit from the `Menu` ? ...

    def previous_field(self):
        if not self.blocked:
            if self.current_field > 0: self.current_field -= 1
            else: self.current_field = 0
    
    def next_field(self):
        if not self.blocked and self.current_field < len(self.fields):
            self.current_field += 1

    def fill_field_or_accept_form(self):
        if self.current_field != len(self.fields):
            self.blocked = not self.blocked            
        else:
            if self.are_field_conditions_fulfilled():
                self.blocked = False
                self.accepted = True
                self.is_to_delete = True

    def add_char_to_the_answer(self, char: str):
        field = self.fields[self.current_field]
        if len(self.answers[field]) < field.max_length:
            if field.value_type in ("str", "list"):
                if char.isprintable(): self.answers[field] += char
            elif field.value_type == "int":
                if char.isdigit(): self.answers[field] += char
            elif field.value_type == "float":
                if char.isdigit() or char == ".": self.answers[field] += char

    def remove_char_from_the_answer(self):
        self.answers[self.fields[self.current_field]] = \
            self.answers[self.fields[self.current_field]][:-1]
        
    def get_field_answer_to_print(self, field: FormField) -> str:
        answer = self.answers[field]
        max_visible_length = self.inner_width-(len(field.name)+4)
        if field.is_secret:
            return "*"*(min(len(answer), max_visible_length))
        else:
            return answer[max(0, len(answer)-max_visible_length):]

    def are_field_conditions_fulfilled(self) -> bool:
        for field in self.fields:
            if field.is_important and len(self.answers[field]) < field.min_length:
                return False
        return True
    
    def process_form_answers(self) -> None:
        for field in self.fields:
            if field.value_type == "int" and self.answers[field]:
                self.answers[field] = int(self.answers[field])
            elif field.value_type == "float" and self.answers[field]:
                self.answers[field] = float(self.answers[field])
            elif field.value_type == "list":
                self.answers[field] = self.answers[field].split(field.separator)

    def loop(self) -> dict[str, str|int|float|list[str]]:
        columns, lines = -1, -1
        while not self.accepted:
            if self.key_change_focus and not self.block_focus and user32.GetKeyState(self.key_change_focus) & 0xF0 and self.is_keypress_ready():
                self.change_focus()
            if self.key_show_hotkeys_help and user32.GetKeyState(self.key_show_hotkeys_help) & 0xF0 and self.is_keypress_ready():
                self.show_hotkeys_help()
            if (columns, lines) != (terminal_size := os.get_terminal_size()):
                columns, lines = terminal_size
                print("\x1bc\x1b[?25l", sep="", end="", flush=True)
                self.draw(columns, lines)
                for static_object in self.objects["static"]:
                    static_object.draw(columns, lines)
            if self.is_dynamic: self.update(columns, lines)
            for dynamic_object in self.objects["dynamic"]:
                dynamic_object.update(columns, lines)
            time.sleep(0.1)
        self.process_form_answers()
        return self.answers
    
    def update(self, columns, lines) -> None:
        if self.is_focused_on_me():
            for virtual_key, action in self.bound_actions.items():
                if user32.GetKeyState(virtual_key) & 0xF0 and self.is_keypress_ready(): action()

            if self.blocked:
                char, is_special_function_key = b"", False
                while msvcrt.kbhit():
                    is_special_function_key = False
                    if (char := msvcrt.getch()) == b"\xe0": 
                        msvcrt.getch()
                        is_special_function_key = True
                if not is_special_function_key and char:
                    if char == b"\x08":
                        self.remove_char_from_the_answer()
                    else:
                        self.add_char_to_the_answer(char.decode("utf-8"))
        
        for applied_object in self.objects["applied"]:
            applied_object.apply()

        self.draw(columns, lines)

    def draw(self, columns, lines) -> None:
        x, y = self.check_anchor(columns, lines)
        for index, line in enumerate(self.lines):
            print(f"\x1b[{y+index};{x}H" + line, sep="", end="", flush=True)
        for index, msg in enumerate(self.messages):
            print(f"\x1b[{y+index+1};{x+1}H{msg}", sep="", end="", flush=True)
        for index, field in enumerate(self.fields):
            if self.current_field == index:
                if self.blocked:
                    name = f"\x1b[{Style.FG_WHITE};{Style.BG_MAGENTA}m{field.name}\x1b[0m"
                else:
                    name = f"\x1b[{Style.FG_BLACK};{Style.BG_WHITE}m{field.name}\x1b[0m"
            else:
                name = field.name
            name = (f"\x1b[{Style.FG_YELLOW}m*\x1b[0m" if field.is_important else " ") + name
            print(f"\x1b[{y+index+len(self.messages)+2};{x+1}H{name}: {self.get_field_answer_to_print(field)}", sep="", end="", flush=True)
        if self.current_field == index+1:
            confirm = f"\x1b[{Style.FG_BLACK};{Style.BG_WHITE}mCONFIRM\x1b[0m"
            print(f"\x1b[{y+len(self.messages)+len(self.fields)+2};{x+1}H{confirm: ^{self.inner_width+12}}")
        else:
            print(f"\x1b[{y+len(self.messages)+len(self.fields)+2};{x+1}H" + "CONFIRM".center(self.inner_width))

class Alert(Menu):
    def __init__(self,
                 elements: dict[int, list[Object]],
                 width: int,
                 height: int,
                 pos: tuple[int, int] = (1, 1),
                 anchor: int = Anchor.NONE,
                 show_current_page: bool = True,
                 is_relative: bool = False,
                 parent: Object | Terminal = MAIN_TERMINAL) -> None:
        super().__init__(width=width, height=height, pos=pos, anchor=anchor, is_relative=is_relative, is_dynamic=True, parent=parent)
        self.elements = elements
        self.pages_count, self.current_page = clamp(max(elements), 1), 0
        self.show_current_page = show_current_page
        for page, batch in self.elements.items():
            for obj in batch: 
                if page != self.current_page+1: obj.is_active = False
                self.connect(obj)
        self.bind(VirtualKey.ESCAPE, self.confirm_exit)
        self.bind(VirtualKey.LEFT, self.previous_page)
        self.bind(VirtualKey.RIGHT, self.next_page)

    def confirm_exit(self):
        self.elements.clear()
        self.parent.block_focus = False
        self.is_to_delete = True

    def previous_page(self):
        if self.current_page > 0:
            for obj in self.elements.get(self.current_page+1, []): obj.is_active = False
            self.current_page -= 1
            for obj in self.elements.get(self.current_page+1, []): obj.is_active = True

    def next_page(self):
        if self.current_page < self.pages_count-1:
            for obj in self.elements.get(self.current_page+1, []): obj.is_active = False
            self.current_page += 1
            for obj in self.elements.get(self.current_page+1, []): obj.is_active = True

    def update(self, columns: int, lines: int) -> None:
        if not self.parent.block_focus:
            self.parent.change_focus(self)
            self.parent.block_focus = True
        
        for virtual_key, action in self.bound_actions.items():
            if user32.GetKeyState(virtual_key) & 0xF0 and self.is_keypress_ready(): action()

        for applied_object in self.objects["applied"]:
            applied_object.apply()
        
        self.draw(columns, lines)
    
    def draw(self, columns, lines) -> None:
        x, y = self.check_anchor(columns, lines)
        for index, line in enumerate(self.lines):
            print(f"\x1b[{y+index};{x}H" + line, sep="", end="", flush=True)
        
        confirm = f"\x1b[{Style.FG_BLACK};{Style.BG_WHITE}mCONFIRM\x1b[0m"
        print(f"\x1b[{y+self.height-2};{x+(self.width-len('CONFIRM'))//2}H{confirm}", sep="", end="", flush=True)

        if self.show_current_page:
            page_string = f"{self.current_page+1}/{self.pages_count}"
            print(f"\x1b[{y+self.height-1};{x+(self.width-len(page_string))//2}H{page_string}", sep="", end="", flush=True)


def intro():
    animation = True
    columns, lines = os.get_terminal_size()
    banner = choose_banner(columns)
    padding, counter = 0, len(banner)
    center_y = (lines - len(banner)) // 2
    print('\033c\x1b[?25l', end="", sep="") # hide the cursor
    while True:
        if user32.GetKeyState(0x09) & 0xF0: menu() # TAB
        if animation == True:
            if padding < center_y:
                print(f'\x1b[{padding};0H\033[2K', end="", sep="", flush=True)
                for i, line in enumerate(banner):
                    if i >= counter: print(f'\x1b[{padding+i+1};0H\033[2K' + line.center(columns), end="", sep="", flush=True)
                if counter != 0: counter -= 1
                else: padding += 1
            else:
                animation = False
                columns, lines = os.terminal_size((-1, -1))
                print('\x1b[?25h', end="", sep="") # show the cursor
            time.sleep(1/21)
        else:
            if (columns, lines) != os.get_terminal_size():
                print("\033c", end="", sep="")
                columns, lines = os.get_terminal_size()
                banner = choose_banner(columns)
                center_y = (lines - len(banner)) // 2
                for i, line in enumerate(banner):
                    if i == 0: print("\n"*center_y, end="", sep="")
                    print(line.center(columns), end="", sep="", flush=True)
                print("\n\n" + center(f"PRESS {bg(fg('<TAB>', 0, 0, 0), 255, 255, 255)} TO CONTINUE...", columns, " ", 26),
                       end="", sep="", flush=True)
            time.sleep(0.1)

def menu():
    options = {1: "Play 'Durak Online'", 2: "Play 'UNO Online'", 3: "Play 'Solitaire'", 
               4: "Play 'Minesweeper'", 5: "Change username", 6: "Exit"}
    options_items = options.items()
    options_funcs = {i: lambda: None for i in range(1,7)}
    current_selection = 1

    slider_pos, slider = 0, 0
    inner_width = 51
    termsize = columns, lines = os.terminal_size((-1, -1))
    welcome_msg = "Welcome back, <username> !"
    while True:
        if termsize != (termsize := os.get_terminal_size()):
            columns, lines = termsize
            welcome_msg_row = (top := (lines-5)//2) + 3
            print(f"\x1bc\x1b[{top};0H\x1b[?25l", end="", sep="", flush=True) # 5 - menu row amount
            print(("╭" + "─"*inner_width + "╮").center(columns))
            print(("│" + "MAIN MENU".center(inner_width) + "│").center(columns))
            print(("│" + "─"*inner_width + "│").center(columns))
            print(("│" + welcome_msg.center(inner_width) + "│").center(columns))
            for no, option in options_items:
                if no == current_selection:
                    print(center("│" + center(f"{no}. {fg(bg(option, 255, 255, 255), 0, 0, 0)}", inner_width, " ", len(f"{no}. {option}")) + "│", columns, " ", inner_width+2))
                else:
                    print(("│" + f"{no}. {option}".center(inner_width) + "│").center(columns))
            print(("╰" + "─"*inner_width + "╯").center(columns))
        if (slider // 2 == 1.0):
            if slider // 2 == 1.0:
                if 0 <= slider_pos < inner_width:
                    slider_pos += 1
                else:
                    slider_pos = 1
                slider = 0
            if (slider_slice := inner_width - slider_pos) < len(welcome_msg):
                print(f'\x1b[{welcome_msg_row};{(columns-inner_width)//2}H\033[2K' + "│" + (piece := welcome_msg[slider_slice:]) + " "*(slider_pos - len(piece)) + welcome_msg[:slider_slice].ljust(inner_width-slider_pos) + "│")
            else:
                print(f'\x1b[{welcome_msg_row};{(columns-inner_width)//2}H\033[2K' + "│" + " "*slider_pos + welcome_msg.ljust(inner_width-slider_pos) + "│")
        if (key_up := user32.GetKeyState(0x26) & 0xF0) or (key_down := user32.GetKeyState(0x28) & 0xF0):
            last_selection = current_selection
            if key_up: # up
                if 1 < current_selection <= len(options): current_selection -= 1
            elif key_down: # down
                if 1 <= current_selection < len(options): current_selection += 1
            print(f'\x1b[{welcome_msg_row+last_selection};0H\033[2K' + ("│" + f"{last_selection}. {options[last_selection]}".center(inner_width) + "│").center(columns))
            print(f'\x1b[{welcome_msg_row+current_selection};0H\033[2K' + center("│" + center(f"{current_selection}. {fg(bg(options[current_selection], 255, 255, 255), 0, 0, 0)}", inner_width, " ", len(f"{current_selection}. {options[current_selection]}")) + "│", columns, " ", inner_width+2))
        slider += 2
        time.sleep(0.1)

def test():
    from random import randint
    words = ["Music", "Coding", "Family", "Friends"]
    print("Dreidel...")
    print("╭" + "─"*10 + "╮")
    print("│" + words[0].center(10) + "│")
    print("╰" + "─"*10 + "╯")
    while True:
        print('\x1b[4;0H\033[2K' + "│" + words[randint(0,3)].center(10) + "│" + '\x1b[6;6H', end="", sep="", flush=True)
        time.sleep(0.1)
    # Magic (ANSI Escape Sequences) behind the scenes:
    # \x1b [ r;c H  - Cursor Position
    # \033 [ 2 K    - Erase in Line (2 - the entire line)
    # And then just replace the cursor somewhere further.


def test_menu_with_text():
    def test_next_anchor(self):
        self.is_to_delete = True
    Menu.test_next_anchor = test_next_anchor
    anchors = (anchor for iterators in (Anchor, (Anchor.WEST|Anchor.NORTH, Anchor.EAST|Anchor.NORTH, 
                                                 Anchor.EAST|Anchor.SOUTH, Anchor.WEST|Anchor.SOUTH))
               for anchor in iterators)
    for anchor in anchors:
        menu = Menu(30, 10, anchor=anchor, is_dynamic=True)
        menu.connect(Text("PRESS `ESCAPE` TO CONTINUE", anchor=Anchor.CENTER, is_relative=False, is_dynamic=True, align=Align.CENTER))
        menu.connect(Text("Hello, world!\nMy name is l1asis!\nAnd these are my works!",
                                anchor=anchor, is_relative=True, is_dynamic=True, align=Align.JUSTIFY))
        menu.bind(VirtualKey.ESCAPE, menu.test_next_anchor)
        menu.loop()

def test_menu_with_options():
    menu = Menu(30, 10, anchor=Anchor.CENTER)
    menu.connect(Text("© Volodymyr Horshenin, 2024", (2, 0), is_relative=True))
    menu.connect(SliderText("Welcome back, <username> !", (1,1)))
    menu.connect(MenuHorizontalBar((1, 2)))
    menu.connect(MenuVerticalBar((26,3)))
    menu.connect(MenuHorizontalBar((1, 6)))
    pages = [{"Play Intro": intro,
                   "Second Something": lambda: None,
                   "Exit": exit},
                  {"First Second Smth": lambda: None,
                   "Second Second Smth": lambda: None}]
    menu.connect(Options(pages, anchor=Anchor.CENTER, show_current_page=True))
    menu.loop()

def test_menu_with_options_and_form():
    menu = Menu(30, 10, anchor=Anchor.CENTER)
    menu.connect(Text("© Volodymyr Horshenin, 2024", (2, 0), is_relative=True))
    menu.connect(SliderText("Welcome back, <username> !", (1,1)))
    menu.connect(MenuHorizontalBar((1, 2)))
    menu.connect(MenuVerticalBar((26,3)))
    menu.connect(MenuHorizontalBar((1, 6)))
    pages = [{"Play Intro": intro,
                   "Second Something": lambda: None,
                   "Exit": exit},
                  {"First Second Smth": lambda: None,
                   "Second Second Smth": lambda: None}]
    menu.connect(Options(pages, anchor=Anchor.CENTER, show_current_page=True))
    messages = [f"Just a form example.".center(30)]
    fields = [FormField("First Name", "str", 6, 16, True, False),
              FormField("Last Name", "str", 6, 24, False, False),
              FormField("Age", "int", max_length=2, is_important=False),
              FormField("Password", "str", 12, 32, True, True),]
    form = Form(messages, fields, 32, pos=(7,7), anchor=Anchor.NONE, is_relative=True)
    menu.connect(form)
    menu.loop()

def test_menu_with_sliders():
    menu = Menu(40, 10, anchor=Anchor.CENTER)
    for i in range(1, 9):
        menu.connect(SliderText("made in ukraine made in ukraine made in ukraine ", (i,i)))
    menu.loop()

def test_terminal_with_sliders():
    for i in range(1, 9):
        MAIN_TERMINAL.connect(SliderText("made in ukraine made in ukraine made in ukraine ", (i,i), is_relative=False))
    MAIN_TERMINAL.loop()

def test_terminal_with_children():
    menu = Menu(30, 10, anchor=Anchor.CENTER)
    menu.connect(Text("Hello, world!\nMy name is l1asis!\nAnd these are my works!",
                            anchor=Anchor.CENTER, is_relative=True, align=Align.JUSTIFY))
    for i in range(1,9):
        menu.connect(MenuVerticalBar((i, i)))
        menu.connect(MenuHorizontalBar((i+1, i)))
    menu.update_size(50, 20)
    for i in range(18,9,-1):
        menu.connect(MenuVerticalBar((i, i)))
        menu.connect(MenuHorizontalBar((i-1, i)))
    for i in range(18,9,-1):
        menu.connect(MenuVerticalBar((50-i+5, i)))
        menu.connect(MenuHorizontalBar((50-i+6, i)))
    for x, (y, z) in enumerate(zip(range(19, 25), range(12, 18))):
        menu.connect(MenuHorizontalBar((25, z)))
        menu.connect(MenuVerticalBar((y, 19)))
        menu.connect(MenuVerticalBar((31-x, 19)))
    for i in range(13, 19):
        menu.connect(MenuHorizontalBar((35, i)))
    MAIN_TERMINAL.connect(menu)
    MAIN_TERMINAL.loop()

def test_form():
    form_width = 32
    messages = [f"Just a form example.".center(form_width-2)]
    fields = [FormField("First Name", "str", 6, 16, True, False),
              FormField("Last Name", "str", 6, 24, False, False),
              FormField("Age", "int", max_length=2, is_important=False),
              FormField("Password", "str", 12, 32, True, True),]
    form = Form(messages, fields, form_width)
    answers = form.loop()
    print(answers)

def test_alert():
    elements = {1: [Text("F1 - Show this menu", pos=(2,1), is_relative=True),
                Text("ESC - Accept the selected option", pos=(2,2), is_relative=True),
                Text("ARROW LEFT - The previous page", pos=(2,3), is_relative=True),
                Text("ARROW RIGHT - The next page", pos=(2,4), is_relative=True),
                Text("... - ...", pos=(2,5), is_relative=True)],
                2: [Text("I love this quote:", is_relative=True, anchor=Anchor.CENTER|Anchor.NORTH),
                Text("\"In real open source, you have the\nright to control your own destiny.\"", pos=(2,4), is_relative=True),
                Text("- Linus Torvalds", pos=(5,6), is_relative=True)]}
    alert = Alert(elements, 40, 10, anchor=Anchor.CENTER)
    alert.loop()

if __name__ == "__main__":
    try:
        # test_menu_with_text()
        # test_menu_with_options()
        # test_menu_with_options_and_form()
        # test_menu_with_sliders()
        # test_terminal_with_sliders()
        test_form()
        # test_terminal_with_children()
        # test_alert()
    except KeyboardInterrupt:
        exit()
    # print(BANNER_PARTS)