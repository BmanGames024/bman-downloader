"""Bman Downloader - the shared look (colours, corners, borders) for both apps.

Both bman_core.py and retro/bman_core.py call apply() right after importing
customtkinter, before they copy the theme for the accent colour system. Only the
neutral colours are changed here (backgrounds, borders, inputs, scrollbars, text):
the theme's blues are left exactly as CustomTkinter ships them, because the accent
system finds and swaps those blues when the user picks a colour in Settings.

Every neutral below is kept low in saturation (under 0.15) or very dark, so the
accent system never mistakes one for a theme blue.

Like bman_archive.py this file is shared and stays loaded when switching apps."""
from __future__ import annotations

# --------------------------------------------------------------------------- palette
# The app is always dark, but CustomTkinter colours are (light, dark) pairs, so
# each has a light twin too.

BG = ("#F3F4F6", "#111214")            # window background
SURFACE = ("#FFFFFF", "#191B1E")       # sidebar, panels, cards
SURFACE_2 = ("#F0F1F3", "#212328")     # things sitting on a panel (inner cards, headers)
INPUT = ("#FFFFFF", "#1C1E22")         # entry boxes, text boxes
BORDER = ("#D9DCE1", "#2A2D33")        # hairlines and input borders
BORDER_STRONG = ("#B9BEC6", "#3A3E46") # outlined (secondary) buttons
HOVER = ("#E6E8EC", "#25282D")         # row / nav hover
TEXT = ("#16181C", "#E6E8EB")
MUTED = ("#5F6670", "#9198A2")         # secondary text (was plain "gray")
FAINT = ("#8A919B", "#6B717B")         # placeholders, disabled text
DIVIDER = ("#E1E4E8", "#23252A")
SELECTED = ("#DCE0E6", "#2C3036")     # a picked item in a plain list
PLACEHOLDER = ("#E6E8EC", "#23252A")  # empty cover art box

# Status text (replaces the old neon "green" / "#00FF40", "orange" and "#d97070")
SUCCESS = ("#1F8A4C", "#4CC38A")
WARNING = ("#B7791F", "#E8A84A")
ERROR = ("#C53030", "#F07A7A")

# Semantic button colours (kept close to the old ones, just a little cleaner)
NEUTRAL_BTN = ("#E3E5E9", "#2A2D33")
NEUTRAL_BTN_HOVER = ("#D5D8DD", "#34383F")

RADIUS = 8          # buttons, entries, menus
RADIUS_CARD = 10    # frames / panels

FONT_FAMILY = None  # None keeps CustomTkinter's bundled Roboto


def _pair(value):
    return list(value) if isinstance(value, tuple) else value


def apply(ctk) -> None:
    """Load the stock blue theme and give it the modern neutrals above."""
    ctk.set_default_color_theme("blue")
    theme = ctk.ThemeManager.theme

    def put(section: str, **values) -> None:
        part = theme.setdefault(section, {})
        for key, value in values.items():
            part[key] = _pair(value)

    put("CTk", fg_color=BG)
    put("CTkToplevel", fg_color=BG)
    put("CTkFrame", corner_radius=RADIUS_CARD, border_width=0, fg_color=SURFACE,
        top_fg_color=SURFACE_2, border_color=BORDER)
    put("CTkButton", corner_radius=RADIUS, border_width=0, border_color=BORDER_STRONG,
        text_color_disabled=("#9AA0A8", "#7C828B"))
    put("CTkLabel", text_color=TEXT)
    put("CTkEntry", corner_radius=RADIUS, border_width=1, fg_color=INPUT,
        border_color=BORDER, text_color=TEXT, placeholder_text_color=FAINT)
    put("CTkCheckBox", corner_radius=5, border_width=2, border_color=BORDER_STRONG,
        text_color=TEXT, text_color_disabled=FAINT)
    put("CTkRadioButton", border_width_unchecked=2, border_color=BORDER_STRONG,
        text_color=TEXT, text_color_disabled=FAINT)
    put("CTkSwitch", fg_color=BORDER_STRONG, button_color=("#FFFFFF", "#E6E8EB"),
        button_hover_color=("#FFFFFF", "#FFFFFF"), text_color=TEXT, text_color_disabled=FAINT)
    put("CTkProgressBar", fg_color=("#E1E4E8", "#2A2D33"))
    put("CTkSlider", fg_color=("#E1E4E8", "#2A2D33"), progress_color=("#9AA0A8", "#5A6069"))
    # Drop-downs are neutral rather than accent-filled, so only real actions are coloured
    put("CTkOptionMenu", corner_radius=RADIUS, fg_color=("#E6E8EC", "#24272C"),
        button_color=("#DCDFE4", "#2B2E34"), button_hover_color=("#D0D4DA", "#363940"),
        text_color=TEXT, text_color_disabled=FAINT)
    put("CTkComboBox", corner_radius=RADIUS, border_width=1, fg_color=INPUT,
        border_color=BORDER, button_color=BORDER, button_hover_color=BORDER_STRONG,
        text_color=TEXT)
    put("CTkScrollbar", corner_radius=1000, border_spacing=4, fg_color="transparent",
        button_color=("#C9CDD3", "#33363C"), button_hover_color=("#AEB3BA", "#484C54"))
    put("CTkSegmentedButton", corner_radius=RADIUS, border_width=2, fg_color=SURFACE_2,
        unselected_color=SURFACE_2, unselected_hover_color=HOVER,
        text_color_disabled=FAINT)
    put("CTkTextbox", corner_radius=RADIUS, border_width=0, fg_color=INPUT,
        border_color=BORDER, text_color=TEXT,
        scrollbar_button_color=("#C9CDD3", "#33363C"),
        scrollbar_button_hover_color=("#AEB3BA", "#484C54"))
    put("CTkScrollableFrame", label_fg_color=SURFACE_2)
    put("DropdownMenu", fg_color=SURFACE_2, hover_color=HOVER, text_color=TEXT)
    if FONT_FAMILY:
        theme.setdefault("CTkFont", {})["family"] = FONT_FAMILY
    _patch_outlined_buttons(ctk)
    _patch_tonal_buttons(ctk)
    _patch_popup_fade(ctk)


def _patch_outlined_buttons(ctk) -> None:
    """Outlined buttons (fg_color="transparent") sit on the page, so their text should
    be page text. Without this they take the accent's text colour, which is dark for
    light accents (yellow, sky...) and vanishes on the dark page."""
    cls = ctk.CTkButton
    if getattr(cls, "_bman_outline_patch", False):
        return
    original = cls.__init__

    def __init__(self, *args, **kwargs):
        if kwargs.get("fg_color") == "transparent" and kwargs.get("text_color") is None:
            kwargs["text_color"] = list(TEXT)
        original(self, *args, **kwargs)

    cls.__init__ = __init__
    cls._bman_outline_patch = True

    # The segmented button's text sits on a neutral background when unselected,
    # so the stock light-blue-white text reads fine on both.


# --------------------------------------------------------------------------- helpers

def _rgb(value: str) -> tuple[int, int, int]:
    text = value.lstrip("#")
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    return int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16)


def blend(color: str, base: str, amount: float) -> str:
    """color mixed into base: amount 0 is all base, 1 is all color."""
    try:
        c, b = _rgb(color), _rgb(base)
    except (ValueError, IndexError):
        return color
    mixed = (round(b[i] + (c[i] - b[i]) * amount) for i in range(3))
    return "#{:02X}{:02X}{:02X}".format(*mixed)


def dark(value):
    """The dark-mode half of a (light, dark) pair."""
    return value[1] if isinstance(value, (tuple, list)) else value


def nav_active_fill(accent: str) -> tuple[str, str]:
    """A soft accent-tinted fill for the selected sidebar item."""
    return (blend(accent, SURFACE[0], 0.16), blend(accent, SURFACE[1], 0.30))


def nav_button_style() -> dict:
    """Options for an unselected sidebar item: flat, left-aligned, quiet."""
    return dict(fg_color="transparent", hover_color=HOVER, text_color=MUTED,
                anchor="w", height=36, corner_radius=RADIUS, border_width=0)


def version_text(retro_version: str) -> str:
    """Bottom-left label in the Retro Downloader: the Bman Downloader version it
    ships with (what updates it), then its own."""
    try:
        from bman_settings import APP_VERSION as main_version
    except Exception:
        return f"Retro v{retro_version}"
    return f"v{main_version} \u00b7 Retro {retro_version}"


NAV_WIDTH = 176     # sidebar items; with 12px either side the sidebar stays 200px wide


class Sidebar:
    """Flat sidebar navigation for both apps.

    The items are quiet, left-aligned rows; the open tab gets a soft accent-tinted
    fill and a short accent bar at the sidebar's edge. The grid rows of the
    sidebar are left exactly as they were, only padding and colours change."""

    def __init__(self, ctk, frame, buttons: dict, switch_btn=None, extras=(), logo=None):
        self.buttons = buttons
        self.active = None
        frame.configure(fg_color=SURFACE)
        frame.grid_columnconfigure(0, weight=1)

        # 1px line between the sidebar and the page
        divider = ctk.CTkFrame(frame, width=1, corner_radius=0, fg_color=DIVIDER)
        divider.place(relx=1.0, rely=0, relheight=1.0, anchor="ne")
        divider._accent_locked = True

        if logo is not None:       # title lines up with the items' text
            logo.configure(anchor="w", justify="left")
            logo.grid(padx=(21, 12), pady=(22, 14), sticky="w")

        self.font = ctk.CTkFont(size=13)
        self.bold = ctk.CTkFont(size=13, weight="bold")
        for btn in buttons.values():
            btn.configure(width=NAV_WIDTH, font=self.font, **nav_button_style())
            btn._accent_locked = True
            btn.grid(padx=12, pady=2, sticky="ew")

        if switch_btn is not None:
            switch_btn.configure(width=NAV_WIDTH, height=34, border_width=1,
                                 border_color=BORDER_STRONG, hover_color=HOVER,
                                 text_color=TEXT, corner_radius=RADIUS)
            switch_btn.grid(padx=12, sticky="ew")
        for widget in extras:          # bulk actions, update banner: line them up with the items
            try:
                hidden = not widget.winfo_manager()
                widget.grid(padx=12, sticky="ew")
                if hidden:
                    widget.grid_remove()
            except Exception:
                pass

        self.bar = ctk.CTkFrame(frame, width=4, height=20, corner_radius=2,
                                fg_color="#1F6AA5")
        self.bar._accent_locked = True

    def select(self, name: str, accent: str) -> None:
        self.active = name
        fill = nav_active_fill(accent)
        for key, btn in self.buttons.items():
            try:
                if key == name:
                    btn.configure(fg_color=fill, hover_color=fill, text_color=TEXT, font=self.bold)
                else:
                    btn.configure(fg_color="transparent", hover_color=HOVER,
                                  text_color=MUTED, font=self.font)
            except Exception:
                pass
        btn = self.buttons.get(name)
        try:
            if btn is None:
                self.bar.place_forget()
                return
            self.bar.configure(fg_color=accent)
            self.bar.place(in_=btn, x=-12, rely=0.5, anchor="w")
            self.bar.lift()
        except Exception:
            pass

    def refresh(self, accent: str) -> None:
        if self.active:
            self.select(self.active, accent)


# --------------------------------------------------------------------------- tonal buttons
# The selected sidebar item's look, for ordinary buttons: a soft tint of the button's
# colour instead of a solid block, with light text.

TONE_FILL = 0.30
TONE_HOVER = 0.42

ACCENT = None       # pass as `color` to follow the accent colour picked in Settings


def tone_colors(color: str) -> dict:
    return dict(fg_color=(blend(color, SURFACE[0], 0.16), blend(color, SURFACE[1], TONE_FILL)),
                hover_color=(blend(color, SURFACE[0], 0.26), blend(color, SURFACE[1], TONE_HOVER)),
                text_color=TEXT, border_width=0)


def tonal(button, color, accent: str):
    """Give `button` the tinted look. color=ACCENT follows the accent (see retone)."""
    button._tone = color
    button._tone_managed = True
    button._accent_locked = True          # retheme_widgets leaves it to retone
    _raw_configure(button, **tone_colors(color or accent))
    return button


_RAW = {"depth": 0}


def _raw_configure(button, **options) -> None:
    """configure() without the automatic tinting (the colours are already tinted)."""
    _RAW["depth"] += 1
    try:
        button.configure(**options)
    except Exception:
        pass
    finally:
        _RAW["depth"] -= 1


def retone(root, accent: str) -> None:
    """After the accent colour changes: repaint the tinted buttons that follow it."""
    stack = [root]
    while stack:
        widget = stack.pop()
        if getattr(widget, "_tone_managed", False) and widget._tone is ACCENT:
            _raw_configure(widget, **tone_colors(accent))
        elif getattr(widget, "_seg_tone", False):
            try:
                widget.configure(**segment_tone(accent))
            except Exception:
                pass
        try:
            stack.extend(widget.winfo_children())
        except Exception:
            pass


def _to_hex(widget, color):
    """'#abc', '#aabbcc' or a Tk colour name ('gray40') -> '#AABBCC' (None if unknown)."""
    if isinstance(color, (tuple, list)):
        color = color[1] if len(color) > 1 else color[0]       # the app is always dark
    if not isinstance(color, str) or color == "transparent":
        return None
    text = color.strip()
    if text.startswith("#") and len(text) in (4, 7):
        try:
            r, g, b = _rgb(text)
            return "#{:02X}{:02X}{:02X}".format(r, g, b)
        except ValueError:
            return None
    try:
        r, g, b = (v // 257 for v in widget.winfo_rgb(text))
        return "#{:02X}{:02X}{:02X}".format(r, g, b)
    except Exception:
        return None


def _theme_accent(ctk):
    value = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
    return value[1] if isinstance(value, (tuple, list)) else value


def _patch_tonal_buttons(ctk) -> None:
    """Every filled CustomTkinter button gets the tinted look, in every tab and dialog
    of both apps, keeping its own colour (red stays red, the accent stays the accent).
    Outlined buttons (fg_color="transparent") are left as they are.

    tone=False on a button keeps it solid (the accent colour swatches in Settings)."""
    cls = ctk.CTkButton
    if getattr(cls, "_bman_tone_patch", False):
        return
    original_init, original_configure = cls.__init__, cls.configure

    def plan(widget, color):
        """(tinted options, tone) for a fill colour, or None to leave it alone."""
        accent = _to_hex(widget, _theme_accent(ctk))
        base = _to_hex(widget, accent if color is None else color)
        if base is None:
            return None
        follows = color is None or base == accent
        return tone_colors(base), (ACCENT if follows else base)

    def __init__(self, master=None, *args, **kwargs):
        wanted = kwargs.pop("tone", True)
        toned = None
        inner = isinstance(master, ctk.CTkSegmentedButton)     # its own parts, styled as a whole
        if wanted and not inner and kwargs.get("fg_color", None) != "transparent":
            toned = plan(master, kwargs.get("fg_color", None))
            if toned is not None:
                kwargs.update(toned[0])
        original_init(self, master, *args, **kwargs)
        if toned is not None:
            self._tone, self._tone_managed = toned[1], True
            self._accent_locked = True

    def configure(self, require_redraw=False, **kwargs):
        if (not _RAW["depth"] and "fg_color" in kwargs
                and getattr(self, "_tone_managed", False)):
            if kwargs["fg_color"] == "transparent":
                self._tone_managed = False          # now an outlined / plain button
            else:
                toned = plan(self, kwargs["fg_color"])
                if toned is not None:
                    kwargs.update(toned[0])
                    self._tone = toned[1]
        return original_configure(self, require_redraw=require_redraw, **kwargs)

    cls.__init__ = __init__
    cls.configure = configure
    cls._bman_tone_patch = True

    # The segmented switches ("Show: All | Games | ..."): the picked segment gets the
    # same tint, so the text can stay light whatever the accent colour is.
    seg = ctk.CTkSegmentedButton
    seg_init = seg.__init__

    def segmented_init(self, master=None, *args, **kwargs):
        accent = _to_hex(master, _theme_accent(ctk))
        if accent and "selected_color" not in kwargs:
            kwargs.update(segment_tone(accent))
            self._seg_tone = True
        seg_init(self, master, *args, **kwargs)
        if getattr(self, "_seg_tone", False):
            self._accent_locked = True

    seg.__init__ = segmented_init


def segment_tone(accent: str) -> dict:
    tone = tone_colors(accent)
    return dict(selected_color=tone["fg_color"], selected_hover_color=tone["hover_color"],
                text_color=TEXT)


# --------------------------------------------------------------------------- page switching

class PageStack:
    """Every tab's page sits in the same spot; the open one is simply on top.

    Hiding a page and showing another made Tk lay out and draw the new page in
    front of you, a piece at a time (worst the first time, when every
    CustomTkinter widget draws itself). Here a page is laid out and drawn while it
    is still underneath the current one, and only brought to the front once it is
    finished, so a switch is one clean swap. warm_up() does that ahead of time,
    while the app is idle, so most switches are instant."""

    def __init__(self, window, pages: dict, idle_check=None):
        self.window = window
        # name -> the widget that sits in the container. A CTkScrollableFrame page is
        # really an outer frame holding a canvas; that outer frame is what gets
        # stacked (raising the inner one would change nothing you can see).
        self.pages = {name: getattr(frame, "_parent_frame", frame) for name, frame in pages.items()}
        self.top = None                   # name of the page on top
        self.drawn = set()                # pages that have been laid out and drawn at least once
        self._token = 0
        self._idle_check = idle_check     # () -> True when the mouse/keyboard are at rest
        self._warm_queue: list = []
        self._warm_names: list = []
        self._prepare_for = lambda _name: None
        self._pending = None              # page being drawn for show(), not on top yet
        self._size = None
        self._rewarm_after = None
        # Resizing the window would make every page underneath lay itself out again
        # too (several times slower). So while the size changes only the page on top
        # stays in place; the others are drawn again once the resizing has stopped.
        container = next(iter(self.pages.values())).master
        container.bind("<Configure>", self._on_resize, add="+")

    def _place(self, frame) -> None:
        if not frame.winfo_manager():
            frame.grid(row=0, column=0, sticky="nsew")
        top = self.pages.get(self.top)
        if top is not None and top is not frame:
            try:
                frame.lower(top)          # build it underneath what is showing now
            except Exception:
                pass

    def show(self, name: str, prepare=None, on_shown=None) -> None:
        frame = self.pages[name]
        self._token += 1
        token = self._token
        self._pending = name
        self._place(frame)
        if prepare is not None:
            prepare()                     # fill it in while it is still hidden
        # Let Tk finish laying it out and every widget draw itself, then swap.
        # A page that has been drawn before needs one quick pass, a new one a few.
        rounds = 1 if name in self.drawn else 3
        self._settle(token, name, rounds, on_shown)

    def _settle(self, token, name, rounds, on_shown) -> None:
        if token != self._token:
            return                        # another tab was picked meanwhile
        if rounds <= 0:
            self._raise(name)
            if on_shown is not None:
                on_shown()
            return
        # after_idle lets the geometry managers run; the after() behind it lets the
        # resize events they send (which is when CustomTkinter widgets draw) through.
        self.window.after_idle(lambda: self.window.after(
            1, lambda: self._settle(token, name, rounds - 1, on_shown)))

    def _raise(self, name: str) -> None:
        frame = self.pages[name]
        self._pending = None
        try:
            if not frame.winfo_manager():
                frame.grid(row=0, column=0, sticky="nsew")
            frame.tkraise()
        except Exception:
            pass
        self.top = name
        self.drawn.add(name)

    def _on_resize(self, event) -> None:
        size = (event.width, event.height)
        if self._size is None:
            self._size = size
            return
        if size == self._size:
            return
        self._size = size
        for name, frame in self.pages.items():
            if name in (self.top, self._pending):
                continue
            try:
                if frame.winfo_manager():
                    frame.grid_remove()
            except Exception:
                pass
            self.drawn.discard(name)
        if self._rewarm_after is not None:
            try:
                self.window.after_cancel(self._rewarm_after)
            except Exception:
                pass
        if self._warm_names:
            self._rewarm_after = self.window.after(
                700, lambda: self.warm_up(self._warm_names, self._prepare_for, delay_ms=0))

    # -- drawing pages ahead of time --------------------------------------------------

    def warm_up(self, names, prepare_for=None, delay_ms: int = 400) -> None:
        """Lay out and draw these pages underneath the current one, one at a time,
        whenever the mouse and keyboard are at rest."""
        self._rewarm_after = None
        self._warm_names = list(names)
        self._warm_queue = [n for n in names if n in self.pages]
        self._prepare_for = prepare_for or (lambda _name: None)
        self.window.after(delay_ms, self._warm_next)

    def _warm_next(self) -> None:
        while self._warm_queue and (self._warm_queue[0] in self.drawn or self._warm_queue[0] == self.top):
            self._warm_queue.pop(0)
        if not self._warm_queue:
            return
        if self._idle_check is not None and not self._idle_check():
            self.window.after(300, self._warm_next)     # someone is using the app: later
            return
        name = self._warm_queue.pop(0)
        frame = self.pages[name]
        self._place(frame)
        try:
            prepare = self._prepare_for(name)
            if prepare is not None:
                prepare()
        except Exception as exc:
            print(f"Preparing the {name} page failed: {exc}")

        def done():
            if self.top != name:
                self.drawn.add(name)
            self.window.after(250, self._warm_next)

        self.window.after_idle(lambda: self.window.after(
            1, lambda: self.window.after_idle(lambda: self.window.after(1, done))))


def fade_in(window, paint_ms: int = 90, steps=(0.35, 0.7, 1.0), step_ms: int = 16) -> None:
    """Show a hidden window already painted, with a short fade.

    The window is shown fully transparent first, so Windows paints every widget
    while nobody can see it, then it fades in over a few frames. Without a
    compositor (plain X11) the transparency does nothing and the window simply
    appears. It always ends fully opaque, even if a step goes wrong."""
    try:
        window.attributes("-alpha", 0.0)
        faded = True
    except Exception:
        faded = False
    try:
        if window.state() == "withdrawn":
            window.deiconify()
        window.lift()
    except Exception:
        pass
    if not faded:
        return

    def opaque():
        try:
            window.attributes("-alpha", 1.0)
        except Exception:
            pass

    def step(i=0):
        if i >= len(steps):
            return opaque()
        try:
            window.attributes("-alpha", steps[i])
        except Exception:
            return opaque()
        window.after(step_ms, lambda: step(i + 1))

    window.after(paint_ms, step)
    window.after(paint_ms + step_ms * len(steps) + 400, opaque)   # belt and braces


def _patch_popup_fade(ctk) -> None:
    """Pop-up windows (confirmations, the API keys prompt, What's New...) paint
    themselves while still invisible and then fade in, instead of flashing up and
    filling in. Nothing else about them changes; a window something keeps hidden
    on purpose stays hidden (only its transparency is touched)."""
    cls = ctk.CTkToplevel
    if getattr(cls, "_bman_fade_patch", False):
        return
    original = cls.__init__

    def __init__(self, *args, **kwargs):
        original(self, *args, **kwargs)
        try:
            self.attributes("-alpha", 0.0)
        except Exception:
            return

        def opaque():
            try:
                self.attributes("-alpha", 1.0)
            except Exception:
                pass

        def step(levels=(0.35, 0.7, 1.0)):
            if not levels:
                return
            try:
                self.attributes("-alpha", levels[0])
            except Exception:
                return
            self.after(16, lambda: step(levels[1:]))

        # The subclass builds its contents right after this returns; the fade starts
        # once the event loop has run, so by then everything has been laid out.
        try:
            self.after(70, step)
            self.after(500, opaque)            # always ends fully visible
        except Exception:
            opaque()

    cls.__init__ = __init__
    cls._bman_fade_patch = True
