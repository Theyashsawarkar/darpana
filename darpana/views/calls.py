"""Calls (C1, 2026-12-01): the phone's call history on the left, by day, with
a search (a name or digits, any words), a sort and chips (all, missed,
incoming, outgoing); the person you pick on the right: their number, Call
and Message, this week at a glance and every call with them. The keypad
opens on i (or "Dial a number") in place of the person, and the digits typed
there also find people.

The history is logged on the phone when read, so it's loaded when you come
here (at most once a minute). The call in progress is the banner at the top
of every place."""
import time

from gi.repository import Gtk
from vyom import Hint

from ..widgets import (
    Chips,
    L,
    avatar,
    button,
    card,
    clear,
    day_head,
    day_of,
    duration,
    ellipsized,
    fact,
    glyph,
    matches,
    scroller,
    search_box,
    sort_menu,
    words_match,
)
from . import View
from .overview import KIND

STALE = 60
PAD = [("1", ""), ("2", "ABC"), ("3", "DEF"), ("4", "GHI"), ("5", "JKL"), ("6", "MNO"),
       ("7", "PQRS"), ("8", "TUV"), ("9", "WXYZ"), ("*", ""), ("0", "+"), ("#", "")]
SORTS = [("newest", "Newest"), ("oldest", "Oldest"), ("name", "Name A–Z"), ("longest", "Longest")]
MISSED = ("missed", "declined")


def digits(s):
    return "".join(c for c in (s or "") if c.isdigit())


def same_person(a, b):
    """The same number (the last 10 digits: +91 98… and 098… are one person)."""
    da, db = digits(a)[-10:], digits(b)[-10:]
    return bool(da) and da == db


class Calls(View):
    hints = [Hint("Enter", "open / call"), Hint("i", "dial"), Hint("Space s", "search")]

    def build(self):
        self.filter, self.sort, self.sel, self.dialing = "all", "newest", None, False
        root = Gtk.Box(spacing=12, vexpand=True)
        root.add_css_class("ek-page")

        left = card(cls="ek-list-card", spacing=8)
        left.set_size_request(400, -1)
        left.set_hexpand(False)
        top = Gtk.Box(spacing=8)
        self.search = search_box("Search a name or number", self.update)
        self.search.set_valign(Gtk.Align.CENTER)
        top.append(self.search)
        top.append(sort_menu(SORTS, self.set_sort))
        left.append(top)
        self.chips = Chips([("all", "All"), ("missed", "Missed"), ("in", "Incoming"), ("out", "Outgoing")],
                           self.set_filter)
        left.append(self.chips)
        self.list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        left.append(scroller(self.list))
        root.append(left)

        self.right = card(cls="ek-person", spacing=12)
        self.right.set_hexpand(True)
        self.stack = Gtk.Stack(vexpand=True, transition_type=Gtk.StackTransitionType.CROSSFADE)
        self.person = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, vexpand=True)
        self.stack.add_named(self.person, "person")
        self.stack.add_named(self.build_dialer(), "dial")
        self.right.append(self.stack)
        root.append(self.right)
        return root

    def build_dialer(self):
        d = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, vexpand=True)
        head = Gtk.Box(spacing=8)
        head.append(L("CALL FROM THE PHONE", "ek-eyebrow", xalign=0, hexpand=True, valign=Gtk.Align.CENTER))
        head.append(button("Close", lambda: self.show_dialer(False), "ek-btn-s"))
        d.append(head)
        self.entry = Gtk.Entry(placeholder_text="A number, or a name", xalign=0.5)
        self.entry.add_css_class("ek-number")
        self.entry.connect("activate", lambda *_: self.dial())
        self.entry.connect("changed", lambda *_: self.match())
        d.append(self.entry)
        self.who = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        d.append(self.who)
        grid = Gtk.Grid(row_spacing=8, column_spacing=12, halign=Gtk.Align.CENTER, margin_top=4)
        for i, (n, letters) in enumerate(PAD):
            b = Gtk.Button()
            b.add_css_class("ek-key")
            b.set_can_focus(False)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER)
            box.append(L(n, "ek-key-d"))
            box.append(L(letters or " ", "ek-key-l"))
            b.set_child(box)
            b.connect("clicked", lambda _b, n=n: self.press(n))
            grid.attach(b, i % 3, i // 3, 1, 1)
        d.append(grid)
        row = Gtk.Box(spacing=18, halign=Gtk.Align.CENTER, margin_top=6)
        call = Gtk.Button()
        call.add_css_class("ek-dial")
        call.set_child(glyph("call"))
        call.set_tooltip_text("Call (Enter)")
        call.connect("clicked", lambda *_: self.dial())
        row.append(call)
        back = Gtk.Button(valign=Gtk.Align.CENTER)
        back.add_css_class("ek-icon-btn")
        back.set_child(glyph("back"))
        back.set_can_focus(False)
        back.set_tooltip_text("Delete a digit")
        back.connect("clicked", lambda *_: self.entry.set_text(self.entry.get_text()[:-1]))
        row.append(back)
        d.append(row)
        return d

    def editables(self):
        return [self.entry, self.search]

    def insert_target(self):
        """i opens the keypad and types the number (Space s still searches)."""
        self.show_dialer(True)
        return self.entry

    # ------------------------------------------------------------ choices
    def set_filter(self, key):
        self.filter = key
        self.update()

    def set_sort(self, key):
        self.sort = key
        self.update()

    def pick(self, number):
        self.sel = number
        self.show_dialer(False)
        self.update()

    def focus_dialer(self):
        self.show_dialer(True)
        self.p.set_vim_mode("insert")

    def show_dialer(self, on):
        self.dialing = on
        self.stack.set_visible_child_name("dial" if on else "person")

    # ------------------------------------------------------------ the keypad
    def press(self, n):
        self.entry.set_text((self.entry.get_text() + n)[:20])

    def match(self):
        """People whose name or number matches what's typed: a tap calls them."""
        clear(self.who)
        q = self.entry.get_text().strip()
        if len(q) < 2:
            return
        seen = []
        for c in self.p.call_log or []:
            n = c.get("number")
            if not n or any(same_person(n, s) for s in seen):
                continue
            if matches(q, c.get("contact"), n):
                seen.append(n)
                who = c.get("contact") or n
                b = Gtk.Button()
                b.add_css_class("ek-row")
                box = Gtk.Box(spacing=10)
                box.append(avatar(who))
                t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True, valign=Gtk.Align.CENTER)
                t.append(ellipsized(who, "ek-row-t"))
                t.append(ellipsized(n, "ek-row-s"))
                box.append(t)
                box.append(glyph("call", "ek-back", valign=Gtk.Align.CENTER))
                b.set_child(box)
                b.connect("clicked", lambda _b, n=n, w=who: self.call_number(n, w))
                self.who.append(b)
            if len(seen) >= 3:
                break

    def dial(self):
        q = self.entry.get_text().strip()
        if not q:
            return self.p.say("Type a number first", bad=True)
        if not digits(q):   # a name: the first person it finds
            first = self.who.get_first_child()
            if first is not None:
                first.activate()
                return
            return self.p.say(f"No one called “{q}” in the call history", bad=True)
        self.call_number(q, next((c.get("contact") for c in self.p.call_log or []
                                  if c.get("contact") and same_person(c.get("number"), q)), None) or q)

    def call_number(self, number, who):
        def done(_r):
            self.entry.set_text("")
            self.show_dialer(False)
        self.p.phone_do("calls.dial", {"number": number}, f"Calling {who} on the phone", done)

    def message(self, number, who):
        """Their conversation in Messages (or a word, when there's none)."""
        t = next((t for t in self.p.threads or []
                  if (who and t.get("contact") == who)
                  or same_person((t.get("last") or {}).get("from"), number)), None)
        self.p.go("msgs")
        msgs = self.p.view("msgs")
        if t and msgs is not None:
            msgs.open(t["thread"])
        elif not t:
            self.p.say(f"No messages with {who} yet: write from the phone's Messages")

    # ------------------------------------------------------------ data
    def shown(self, force=False):
        p = self.p
        self.update()
        if not p.online():
            return
        if force or p.call_log is None or time.time() - p.calls_at > STALE:
            p.preload_calls()

    def rows(self):
        q = self.search.get_text()
        out = [c for c in self.p.call_log or []
               if (self.filter == "all"
                   or (self.filter == "missed" and c.get("kind") in MISSED)
                   or c.get("kind") == self.filter)
               and (matches(q, c.get("contact"), c.get("number")) or words_match(q, c.get("contact"), c.get("number")))]
        by = {
            "newest": lambda c: (-(c.get("at") or 0), c.get("number") or ""),
            "oldest": lambda c: ((c.get("at") or 0), c.get("number") or ""),
            "name": lambda c: ((c.get("contact") or c.get("number") or "").lower(), -(c.get("at") or 0)),
            "longest": lambda c: (-(c.get("seconds") or 0), -(c.get("at") or 0)),
        }[self.sort]
        return sorted(out, key=by)

    def update(self):
        log, problem = self.p.call_log, self.p.calls_problem
        missed = sum(1 for c in log or [] if c.get("kind") in MISSED)
        self.chips.label("missed", f"Missed {missed}" if missed else "Missed")
        q = self.search.get_text()
        rows = self.rows()
        if self.sel is None and rows:
            self.sel = rows[0].get("number")
        if self.changed("list", self.filter, self.sort, q, log, problem, self.sel, bool(self.p.online())):
            self.draw_list(rows, log, problem, q)
        if self.changed("person", self.sel, log):
            self.draw_person()

    def draw_list(self, rows, log, problem, q):
        clear(self.list)
        if problem:
            self.list.append(L(problem, "ek-empty", "t-yellow", xalign=0, wrap=True))
        if log is None:
            if not problem:
                self.list.append(L("Loading…" if self.p.online() else "The phone isn't connected",
                                   "ek-empty", xalign=0))
            return
        day = None
        for c in rows:
            if self.sort in ("newest", "oldest"):
                d = day_of(c.get("at"))
                if d != day:
                    day = d
                    self.list.append(day_head(d))
            self.list.append(self.row(c))
        if not rows:
            self.list.append(L(f"No calls match “{q.strip()}”" if q.strip() else
                               "No missed calls" if self.filter == "missed" else "No calls yet", "ek-empty",
                               xalign=0))

    def row(self, c):
        arrow, color, word = KIND.get(c.get("kind"), KIND["in"])
        who = c.get("contact") or c.get("number") or "Unknown"
        number = c.get("number")
        line = Gtk.Box(spacing=6)
        b = Gtk.Button(hexpand=True)
        b.add_css_class("ek-row")
        if number and same_person(number, self.sel):
            b.add_css_class("on")
        b.set_tooltip_text(f"{who}: their calls")
        box = Gtk.Box(spacing=12)
        box.append(L(arrow, "ek-dir", f"t-{color}", valign=Gtk.Align.CENTER))
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True, valign=Gtk.Align.CENTER)
        t = ellipsized(who, "ek-row-t")
        if color == "red":
            t.add_css_class("t-red")
        text.append(t)
        bits = [word] + ([duration(c["seconds"])] if c.get("seconds") else []) + [_when(c.get("at"))]
        text.append(ellipsized(" · ".join(bits), "ek-row-s"))
        box.append(text)
        b.set_child(box)
        b.connect("clicked", lambda *_: number and self.pick(number))
        line.append(b)
        if number:
            call = Gtk.Button(valign=Gtk.Align.CENTER)
            call.add_css_class("ek-call-btn")
            call.set_child(glyph("call"))
            call.set_tooltip_text(f"Call {who} back from the phone")
            call.connect("clicked", lambda *_: self.call_number(number, who))
            line.append(call)
        return line

    def draw_person(self):
        clear(self.person)
        log = self.p.call_log or []
        mine = [c for c in log if same_person(c.get("number"), self.sel)]
        if not mine:
            self.person.append(L("Pick a call to see who it was, and every call with them",
                                 "ek-empty", xalign=0, wrap=True))
            self.person.append(Gtk.Box(vexpand=True))
            self.person.append(self.dial_row())
            return
        mine.sort(key=lambda c: -(c.get("at") or 0))
        who = next((c.get("contact") for c in mine if c.get("contact")), None) or self.sel
        head = Gtk.Box(spacing=14)
        av = avatar(who)
        av.add_css_class("ek-av-big")
        head.append(av)
        names = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True, valign=Gtk.Align.CENTER)
        names.append(ellipsized(who, "ek-big", chars=12))
        names.append(L(self.sel or "", "ek-mono", xalign=0))
        head.append(names)
        head.append(button("Call", lambda: self.call_number(self.sel, who), "ok", icon="call"))
        head.append(button("Message", lambda: self.message(self.sel, who), "", icon="chat"))
        self.person.append(head)

        week = [c for c in mine if (c.get("at") or 0) / 1000 > time.time() - 7 * 86400]
        talked = sum(c.get("seconds") or 0 for c in week)
        missed = sum(1 for c in mine if c.get("kind") in MISSED)
        facts = Gtk.Box(spacing=8, homogeneous=True)
        facts.append(fact("Calls this week", f"{len(week)}" + (f" · {duration(talked)}" if talked else "")))
        last = mine[0]
        facts.append(fact("Last", f"{KIND.get(last.get('kind'), KIND['in'])[2]}, {_when(last.get('at'), long=True)}"))
        facts.append(fact("Missed", str(missed), "t-red" if missed else ""))
        self.person.append(facts)

        self.person.append(L(f"WITH {who.upper()}", "ek-eyebrow", xalign=0, margin_top=4))
        hist = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        for c in mine[:40]:
            arrow, color, word = KIND.get(c.get("kind"), KIND["in"])
            r = Gtk.Box(spacing=12)
            r.add_css_class("ek-hist")
            r.append(L(arrow, "ek-dir", f"t-{color}", valign=Gtk.Align.CENTER))
            t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True)
            tt = ellipsized(word + (f" · {duration(c['seconds'])}" if c.get("seconds") else ""), "ek-row-t")
            if color == "red":
                tt.add_css_class("t-red")
            t.append(tt)
            t.append(ellipsized(f"{day_of(c.get('at'))}, {time.strftime('%-I:%M %p', time.localtime((c.get('at') or 0) / 1000))}",
                                "ek-row-s"))
            r.append(t)
            hist.append(r)
        self.person.append(scroller(hist))
        self.person.append(self.dial_row())

    def dial_row(self):
        row = Gtk.Box(halign=Gtk.Align.END)
        row.append(button("Dial a number", self.focus_dialer, "", icon="keypad"))
        return row


def _when(ms, long=False):
    """'12 min ago', '4:32 PM' (today), else the day and time."""
    if not ms:
        return ""
    s = time.time() - ms / 1000
    if s < 3600:
        return "just now" if s < 60 else f"{int(s // 60)} min ago"
    d = day_of(ms)
    t = time.strftime("%-I:%M %p", time.localtime(ms / 1000))
    return t if d == "Today" else (f"{d}, {t}" if long else d)
