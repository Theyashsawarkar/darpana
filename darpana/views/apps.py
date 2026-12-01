"""Apps: the Vayu apps linked through ekatva. What waits for you comes
first: an app asking to link (once, then for good), or a route (an app or
agent wanting to use another app). Then this laptop's linked apps, with what
each offers and which phones may reach it, the phone's (linked on the phone
itself), and the routes you allowed. Every answer asks once more, so a
stray key or click never links anything.

A phone reaches a laptop app only with two grants: "apps", and the app's
own "app:<id>". The switch here sets both on, and takes just the app's
off, so the phone keeps the others."""
from gi.repository import Gtk
from vyom import Hint

from ..rpc import RpcError
from ..widgets import L, button, card, clear, ellipsized, glyph, scroller
from . import View
from .devices import switch

RISK = {"low": "green", "medium": "yellow", "high": "red"}


class Apps(View):
    hints = [Hint("Enter", "toggle"), Hint("Space r", "reload the phone's apps")]

    def build(self):
        self.sel = None
        self.phone_apps = None
        self.phone_error = None
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, vexpand=True)
        page.add_css_class("ek-page")
        self.asks = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        page.append(self.asks)
        root = Gtk.Box(spacing=12, vexpand=True)
        page.append(root)
        left = card(cls="ek-devcard", spacing=8)
        left.set_size_request(300, -1)
        left.set_hexpand(False)
        left.append(L("On this laptop", "ek-section", xalign=0))
        self.list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        left.append(self.list)
        left.append(Gtk.Box(vexpand=True))
        left.append(L("On the phone", "ek-section", xalign=0))
        self.phone = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        left.append(self.phone)
        self.extra = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        left.append(self.extra)
        root.append(left)
        self.right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True)
        root.append(self.right)
        return page

    def app(self):
        apps = self.p.apps or []
        return next((a for a in apps if a["id"] == self.sel), apps[0] if apps else None)

    def shown(self, force=False):
        if force or self.phone_apps is None:
            self.reload()
        self.update()

    def reload(self):
        p = self.p

        def ask():
            try:
                return p.rpc.query("apps.phone", {"device": None}) or [], None
            except RpcError as e:   # no phone connected, or its ekatva is older
                return [], str(e)

        def got(r):
            self.phone_apps, self.phone_error = r
            self.update()
        p.run(ask, got, quiet=True)

    # ------------------------------------------------------------ drawing
    def update(self):
        p = self.p
        if not self.changed("all", p.apps, p.apps_state, p.devices, self.sel, self.phone_apps, self.phone_error):
            return
        self.draw_asks()
        self.draw_extra()
        clear(self.list)
        for a in p.apps or []:
            b = Gtk.Button()
            b.add_css_class("ek-row")
            if self.app() is a:
                b.add_css_class("on")
            box = Gtk.Box(spacing=12)
            box.append(glyph("apps", "ek-dev-ic"))
            text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True, valign=Gtk.Align.CENTER)
            text.append(ellipsized(a["name"], "ek-row-t"))
            n = len(a.get("grantedTo") or [])
            sub = ("Running" if a.get("online") else "Not running") + \
                  (f", {n} phone{'s' if n != 1 else ''} may reach it" if n else ", no phone may reach it")
            s = ellipsized(sub, "ek-row-s")
            if a.get("online"):
                s.add_css_class("t-green")
            text.append(s)
            box.append(text)
            b.set_child(box)
            b.connect("clicked", lambda _b, i=a["id"]: self.pick(i))
            self.list.append(b)
        if not p.apps:
            self.list.append(L("None linked yet. A Vayu app asks to link the first time it "
                               "runs, and you accept it here.", "ek-empty",
                               xalign=0, wrap=True))
        clear(self.phone)
        if self.phone_apps is None:
            self.phone.append(L("Asking the phone…", "ek-row-s", xalign=0))
        elif self.phone_error:
            self.phone.append(L(self.phone_error, "ek-row-s", xalign=0, wrap=True))
        elif not self.phone_apps:
            self.phone.append(L("None linked on the phone yet.", "ek-row-s", xalign=0, wrap=True))
        for a in self.phone_apps or []:
            row = Gtk.Box(spacing=8)
            dot = Gtk.Box(valign=Gtk.Align.CENTER)
            dot.add_css_class("ek-dot")
            dot.add_css_class("ok" if a.get("online") else "off")
            row.append(dot)
            row.append(ellipsized(f"{a['name']} ({'open' if a.get('online') else 'not open'})", "ek-row-s"))
            self.phone.append(row)
        clear(self.right)
        a = self.app()
        self.right.append(self.detail(a) if a else card(
            L("Nothing to show yet.", "ek-empty"), cls="ek-list-card"))

    def pick(self, app_id):
        self.sel = app_id
        self.update()

    def detail(self, a):
        p = self.p
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        head = Gtk.Box(spacing=8)
        head.append(L(a["name"], "ek-section", xalign=0, hexpand=True))
        head.append(L(f"{a['id']} {a['version']}", "ek-mono"))
        box.append(head)
        for title, items in (("What phones may ask of it", a.get("methods") or []),
                             ("What it takes from phones", a.get("events") or [])):
            if not items:
                continue
            box.append(L(title, "ek-group", xalign=0, margin_top=10))
            for m in items:
                row = Gtk.Box(spacing=10)
                row.add_css_class("ek-perm")
                row.append(L("", "ek-risk-dot", f"ek-bg-{RISK.get(m.get('risk'), 'green')}",
                             valign=Gtk.Align.CENTER))
                text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True)
                text.append(ellipsized(m.get("why") or m["name"], "ek-row-t"))
                text.append(ellipsized(m["name"], "ek-row-s", "ek-mono"))
                row.append(text)
                box.append(row)
        box.append(L("Which phones may reach it", "ek-group", xalign=0, margin_top=12))
        if not p.devices:
            box.append(L("No phone paired yet.", "ek-empty", xalign=0))
        for d in p.devices:
            row = Gtk.Box(spacing=12)
            row.add_css_class("ek-perm")
            row.append(ellipsized(d["name"].replace(" by Nothing", ""), "ek-row-t"))
            on = f"app:{a['id']}" in d.get("grants", []) and "apps" in d.get("grants", [])
            sw = switch(on)
            sw.connect("state-set", lambda _s, v, dev=d: self.grant(dev, a, v))
            row.append(sw)
            box.append(row)
        if a.get("program"):
            box.append(L("Linked by", "ek-group", xalign=0, margin_top=12))
            box.append(L(a["program"], "ek-mono", xalign=0, wrap=True))
        b = button(f"Unlink {a['name']}", lambda: self.forget(a), "danger soft")
        b.set_margin_top(14)
        box.append(b)
        return card(scroller(box), cls="ek-list-card")

    def grant(self, d, a, on):
        grants = set(d.get("grants", []))
        if on:
            grants |= {"apps", f"app:{a['id']}"}
        else:
            grants.discard(f"app:{a['id']}")
        p = self.p
        name = d["name"].replace(" by Nothing", "")
        p.run(lambda: p.rpc.mutate("admin.devices.grant", {"key": d["key"], "grants": sorted(grants)}),
              done=f"{name} may reach {a['name']}" if on else f"{name} may not reach {a['name']} any more")
        return False

    def forget(self, a):
        p = self.p
        p.confirm(f"Unlink {a['name']}? Phones can't reach it until it asks and you accept it again.",
                  lambda: p.run(lambda: p.rpc.mutate("apps.forget", {"id": a["id"]}),
                                done=f"Unlinked {a['name']}"))

    # ------------------------------------------------- waiting for an answer
    def draw_asks(self):
        st = self.p.apps_state
        clear(self.asks)
        for r in st.get("requests") or []:
            can = ", ".join(m.get("why") or m["name"] for m in r.get("methods") or [])
            self.asks.append(self.ask(
                f"{r['name']} asks to link", [r.get("program") or "", can],
                [("Accept", "ok", lambda r=r: self.answer(
                    f"Link {r['name']}? Your paired phones may then use it.",
                    "apps.accept", {"id": r["id"]}, f"Linked {r['name']}")),
                 ("Refuse", "danger soft", lambda r=r: self.answer(
                     f"Refuse {r['name']}?", "apps.refuse", {"id": r["id"]}, f"Refused {r['name']}"))]))
        for r in st.get("routeRequests") or []:
            where = "on your phone" if r["to"].startswith("phone:") else "on this laptop"
            files = ", ".join(f["name"] for f in r.get("files") or [])
            who, what = r["callerName"], f"{r['toName']} {where}"

            def say(a, q, r=r):
                return lambda: self.answer(q, "apps.route", {"id": r["id"], "answer": a}, "Answered")
            acts = [] if r.get("risk") == "high" else [
                ("Allow always", "ok", say("always", f"Always let {who} use {what}?"))]
            acts += [("Just this once", "", say("once", f"Let {who} use {what} this once?")),
                     ("Refuse", "danger soft", say("refuse", f"Refuse {who}?"))]
            self.asks.append(self.ask(f"{who} wants to use {what}",
                                      [r["why"] + (f", with {files}" if files else "")], acts))

    def ask(self, title, lines, actions):
        row = Gtk.Box(spacing=12)
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True, valign=Gtk.Align.CENTER)
        t = ellipsized(title, "ek-row-t")
        t.add_css_class("t-yellow")
        text.append(t)
        for line in lines:
            if line:
                text.append(ellipsized(line, "ek-row-s"))
        row.append(text)
        for label, cls, fn in actions:
            b = button(label, fn, cls) if cls else button(label, fn)
            b.set_valign(Gtk.Align.CENTER)
            row.append(b)
        return card(row, cls="ek-list-card")

    def answer(self, question, path, inp, done):
        p = self.p
        p.confirm(question, lambda: p.run(lambda: p.rpc.mutate(path, inp), done=done))

    def draw_extra(self):
        st = self.p.apps_state
        clear(self.extra)

        def line(text, label, fn):
            row = Gtk.Box(spacing=8)
            row.append(ellipsized(text, "ek-row-s"))
            row.append(button(label, fn, "soft"))
            self.extra.append(row)
        if st.get("routes"):
            self.extra.append(L("Allowed to use another app", "ek-section", xalign=0, margin_top=8))
        for r in st.get("routes") or []:
            name = f"{r['caller'].replace('agent:', '')} → {r['to']}"
            line(name, "Remove", lambda r=r, n=name: self.answer(
                f"Ask again before {n}?", "apps.unroute", {"caller": r["caller"], "to": r["to"]},
                "It asks again now"))
        if st.get("refused"):
            self.extra.append(L("Refused", "ek-section", xalign=0, margin_top=8))
        for i in st.get("refused") or []:
            line(i, "Let it ask", lambda i=i: self.answer(
                f"Let {i} ask to link again?", "apps.unrefuse", {"id": i}, f"{i} may ask again"))
