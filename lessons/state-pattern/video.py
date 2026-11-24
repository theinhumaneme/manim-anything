"""The State Pattern — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   .venv/bin/manim -ql --disable_caching lessons/state-pattern/video.py S1Hook
Render everything:  LESSON=state-pattern ./render.sh [l|m|h|k]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Shared builders
# ═════════════════════════════════════════════════════════════════════


def machine_in(state, with_slot=False):
    """A VendingMachine frozen in a given outcome (for side-by-side comparisons)."""
    vm = VendingMachine(with_slot=with_slot)
    if state == "NoCoin":
        vm.lcd_text.become(vm._lcd_text("INSERT COIN", HILITE))
    elif state == "HasCoin":
        vm.lcd_text.become(vm._lcd_text("ENJOY!"))
        vm.snacks[4].set_opacity(0.15)
        s = vm.snacks[4].copy().set_opacity(1).move_to(vm.tray)
        vm.add(s)
    elif state == "SoldOut":
        vm.lcd_text.become(vm._lcd_text("REFUNDED", HILITE))
        vm.snacks.set_fill(GREY_D).set_stroke(GREY_B)
        vm.add(make_coin().move_to(vm.ret))
    return vm


def vending_diagram(node_size=18, edge_size=15):
    nodes = {
        "NoCoin": ((-4.2, 0.8, 0), C_NOCOIN, "No Coin"),
        "HasCoin": ((4.2, 0.8, 0), C_HASCOIN, "Has Coin"),
        "SoldOut": ((0, -2.4, 0), C_SOLDOUT, "Sold Out"),
    }
    edges = [
        ("NoCoin", "HasCoin", "insertCoin()", -0.5),
        ("HasCoin", "NoCoin", "pressButton()", -0.5),
        ("HasCoin", "SoldOut", "pressButton() [stock=0]", -0.35),
        ("SoldOut", "NoCoin", "refill()", -0.35),
    ]
    return StateDiagram(nodes, edges, r=0.75, node_size=node_size, edge_size=edge_size)


def cartridge_set(scale=1.0):
    return {
        "NoCoin": Cartridge("NoCoinState", C_NOCOIN).scale(scale),
        "HasCoin": Cartridge("HasCoinState", C_HASCOIN).scale(scale),
        "SoldOut": Cartridge("SoldOutState", C_SOLDOUT).scale(scale),
    }


def sticky(text, color="#FFE98A", width=4.2):
    t = T(text, 20, "#2B2B2B")
    if t.width > width - 0.4:
        t.scale_to_fit_width(width - 0.4)
    box = Rectangle(width=width, height=t.height + 0.6, fill_color=color, fill_opacity=1, stroke_width=0)
    pin = Dot(radius=0.08, color=WARN).move_to(box.get_top() + DOWN * 0.15)
    return VGroup(box, t.move_to(box), pin).rotate(-2 * DEGREES)


def check(color=OK, size=36):
    return C("✓", size, color, weight=BOLD)


def cross(color=WARN, size=36):
    return C("✗", size, color, weight=BOLD)


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — One button, three behaviors
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        vm = VendingMachine().shift(DOWN * 0.2)

        with self.voice("s1_a") as v:
            self.play(FadeIn(vm, shift=UP * 0.3), run_time=1.2)
            self.wait_until(v, 0.72)
            self.play(vm.press(), Flash(vm.button, color=WHITE, line_length=0.18, flash_radius=0.4))

        with self.voice("s1_b"):
            self.play(vm.set_lcd("INSERT COIN", HILITE), run_time=0.5)
            self.play(Indicate(VGroup(vm.lcd, vm.lcd_text), color=HILITE, scale_factor=1.05))

        with self.voice("s1_c") as v:
            coin = make_coin().move_to(vm.slot.get_center() + RIGHT * 3 + UP * 1.2)
            self.play(FadeIn(coin, scale=0.5), run_time=0.4)
            self.play(vm.coin_in(coin))
            self.wait_until(v, 0.5)
            self.play(vm.press())
            snack, drop = vm.dispense(4)
            self.add(snack)
            self.play(vm.snacks[4].animate.set_opacity(0.15), drop, vm.set_lcd("ENJOY!"))

        with self.voice("s1_d") as v:
            self.play(FadeOut(snack), vm.sold_out(), vm.set_lcd("SOLD OUT", C_SOLDOUT), run_time=1.0)
            self.wait_until(v, 0.25)
            coin = make_coin().move_to(vm.slot.get_center() + RIGHT * 3 + UP * 1.2)
            self.play(FadeIn(coin, scale=0.5), run_time=0.4)
            self.play(vm.coin_in(coin))
            self.wait_until(v, 0.55)
            self.play(vm.press())
            back = make_coin().move_to(vm.slot)
            self.play(back.animate.move_to(vm.ret), vm.set_lcd("REFUNDED", HILITE), run_time=0.8)

        with self.voice("s1_e") as v:
            minis = VGroup(machine_in("NoCoin"), machine_in("HasCoin"), machine_in("SoldOut"))
            minis.scale(0.62).arrange(RIGHT, buff=1.3).shift(DOWN * 0.45)
            vm.add(back)
            self.play(vm.animate.scale(0.62).move_to(minis[2].get_center() + (vm.get_center() - vm.body.get_center()) * 0.62),
                      FadeIn(minis[0], shift=RIGHT), FadeIn(minis[1], shift=RIGHT), run_time=1.2)
            self.remove(vm)
            self.add(minis[2])
            labels = VGroup(*[
                T(s, 22, c, weight=BOLD).next_to(m, DOWN, buff=0.25)
                for s, c, m in zip(["no coin", "has coin", "sold out"], [C_NOCOIN, C_HASCOIN, C_SOLDOUT], minis)
            ])
            self.play(LaggedStart(*[FadeIn(l, shift=UP * 0.2) for l in labels], lag_ratio=0.3))
            same = T("same button", 26, HILITE, weight=BOLD).next_to(minis, UP, buff=0.4)
            rings = VGroup(*[Circle(radius=m.button.width / 2 + 0.08, stroke_color=HILITE, stroke_width=4)
                             .move_to(m.button) for m in minis])
            eqs = VGroup(*[T("=", 44, HILITE, weight=BOLD).move_to(
                [(minis[i].get_right()[0] + minis[i + 1].get_left()[0]) / 2, minis[0].button.get_center()[1], 0])
                for i in range(2)])
            links = VGroup(rings, eqs)
            self.play(FadeIn(same, shift=DOWN * 0.15), LaggedStart(*[Create(r) for r in rings], lag_ratio=0.25),
                      FadeIn(eqs, scale=0.6))
            self.wait_until(v, 0.62)
            q = T("How should we write this?", 34, FG, weight=BOLD).to_edge(UP, buff=0.5)
            self.play(Write(q), run_time=1.2)

        with self.voice("s1_f") as v:
            self.play(FadeOut(VGroup(minis, labels, same, links, q)), run_time=0.8)
            title = title_card("The State Pattern", "when an object changes its mind")
            self.play(Write(title[0]), run_time=1.4)
            self.play(FadeIn(title[1], shift=UP * 0.2))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — Traffic light: states, events, transitions
# ═════════════════════════════════════════════════════════════════════
class S2TrafficLight(VoiceScene):
    def construct(self):
        tl = TrafficLight().scale(0.9).move_to(LEFT * 4.6 + DOWN * 0.4)
        heading = T("A simpler machine", 34, FG, weight=BOLD).to_edge(UP, buff=0.5)

        with self.voice("s2_a"):
            self.play(Write(heading), FadeIn(tl, shift=UP * 0.3), run_time=1.4)

        with self.voice("s2_b") as v:
            for i, name in enumerate(["green", "yellow", "red", "green"]):
                self.wait_until(v, 0.05 + i * 0.22)
                self.play(tl.turn_on(name))

        sd = StateDiagram(
            {"G": ((0.4, 1.3, 0), TrafficLight.COLORS["green"], "GREEN"),
             "Y": ((4.8, 1.3, 0), TrafficLight.COLORS["yellow"], "YELLOW"),
             "R": ((2.6, -2.2, 0), TrafficLight.COLORS["red"], "RED")},
            [("G", "Y", "timer", -0.5), ("Y", "R", "timer", -0.5), ("R", "G", "timer", -0.5)],
            r=0.7, node_size=20, edge_size=20, label_buff=0.3,
        )
        with self.voice("s2_c") as v:
            self.play(LaggedStart(*[DrawBorderThenFill(n) for n in sd.node_group], lag_ratio=0.35), run_time=1.6)
            self.wait_until(v, 0.55)
            self.play(LaggedStart(*[Create(e[0]) for e in sd.edge_group], lag_ratio=0.3), run_time=1.5)
            self.play(LaggedStart(*[FadeIn(e[1]) for e in sd.edge_group], lag_ratio=0.2), run_time=0.6)
            self.play(sd.enter("G"))

        with self.voice("s2_d") as v:
            for nxt, lamp in [("Y", "yellow"), ("R", "red"), ("G", "green")]:
                self.play(sd.goto(nxt), tl.turn_on(lamp))
                self.wait(0.25)
            self.wait_until(v, 0.35)
            labels = [sd.edge_labels[k] for k in sd.edge_labels]
            self.play(LaggedStart(*[Indicate(l, color=HILITE, scale_factor=1.4) for l in labels], lag_ratio=0.3))
            self.play(*[l.animate.set_color(HILITE) for l in labels])
            self.wait_until(v, 0.6)
            note = T("one event · different reactions", 22, HILITE).to_edge(DOWN, buff=0.45).shift(RIGHT * 2.6)
            self.play(FadeIn(note, shift=UP * 0.2))
            for nxt, lamp in [("Y", "yellow"), ("R", "red")]:
                self.play(sd.goto(nxt), tl.turn_on(lamp))

        def vocab_card(term, color, definition, icon):
            box = RoundedRectangle(width=4.1, height=3.6, corner_radius=0.2, stroke_color=color,
                                   stroke_width=3, fill_color=PANEL, fill_opacity=1)
            t = T(term, 32, color, weight=BOLD)
            d = T(definition, 19, FG, line_spacing=1.2)
            g = VGroup(icon, t, d).arrange(DOWN, buff=0.3).move_to(box)
            return VGroup(box, g)

        with self.voice("s2_e") as v:
            self.play(FadeOut(VGroup(tl, sd, sd.ring, heading, note)), run_time=0.8)
            icon_state = Circle(radius=0.32, stroke_color=C_NOCOIN, stroke_width=4, fill_color=C_NOCOIN,
                                fill_opacity=0.2)
            icon_event = C("f( )", 30, C_AMBER, weight=BOLD)
            icon_trans = Arrow(LEFT * 0.6, RIGHT * 0.6, color=HILITE, buff=0, stroke_width=6)
            cards = VGroup(
                vocab_card("State", C_NOCOIN, "the situation an\nobject is in\nright now", icon_state),
                vocab_card("Event", C_AMBER, "something that\nhappens to it\n(a method call)", icon_event),
                vocab_card("Transition", HILITE, "moving from one\nstate to another\nin response", icon_trans),
            ).arrange(RIGHT, buff=0.4)
            for i, frac in enumerate([0.12, 0.38, 0.72]):
                self.wait_until(v, frac)
                self.play(FadeIn(cards[i], shift=UP * 0.3), run_time=0.7)

        with self.voice("s2_f") as v:
            self.play(FadeOut(cards), run_time=0.6)
            vd = vending_diagram()
            title = C("VendingMachine", 30, FG, weight=BOLD).to_edge(UP, buff=0.4)
            self.play(FadeIn(title))
            self.play(LaggedStart(*[DrawBorderThenFill(n) for n in vd.node_group], lag_ratio=0.4), run_time=1.6)
            self.wait_until(v, 0.55)
            self.play(LaggedStart(*[Create(e[0]) for e in vd.edge_group], lag_ratio=0.25), run_time=1.6)
            self.play(LaggedStart(*[Write(e[1]) for e in vd.edge_group], lag_ratio=0.25), run_time=1.6)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — The obvious way (and why it rots)
# ═════════════════════════════════════════════════════════════════════
NAIVE = [
    ("class VendingMachine {", 0),
    ("    static final int NO_COIN = 0, HAS_COIN = 1, SOLD_OUT = 2;", 0),
    ("    static final int MAINTENANCE = 3;", 1),
    ("    int state = NO_COIN, stock = 5;", 0),
    ("", 0),
    ("    void pressButton() {", 0),
    ("        switch (state) {", 0),
    ('            case NO_COIN  -> show("Insert coin");', 0),
    ("            case HAS_COIN -> {", 0),
    ("                dispense(); stock--;", 0),
    ("                state = (stock == 0) ? SOLD_OUT : NO_COIN;", 0),
    ("            }", 0),
    ("            case SOLD_OUT -> refund();", 0),
    ('            case MAINTENANCE -> show("Out of service");', 2),
    ("        }", 0),
    ("    }", 0),
    ("    void insertCoin() {", 0),
    ("        switch (state) {", 0),
    ("            case NO_COIN  -> state = HAS_COIN;", 0),
    ('            case HAS_COIN -> show("Already paid");', 0),
    ("            case SOLD_OUT -> refund();", 0),
    ("            case MAINTENANCE -> refund();", 3),
    ("        }", 0),
    ("    }", 0),
    ("    void refill(int n) {", 0),
    ("        switch (state) {", 0),
    ("            case NO_COIN, HAS_COIN -> stock += n;", 0),
    ("            case SOLD_OUT -> { stock += n; state = NO_COIN; }", 0),
    ('            case MAINTENANCE -> show("Out of service");', 4),
    ("        }", 0),
    ("    }", 0),
    ("    void cancel() {", 5),
    ("        switch (state) {", 5),
    ("            case HAS_COIN -> { refund(); state = NO_COIN; }", 5),
    ("            case NO_COIN, SOLD_OUT, MAINTENANCE -> {}", 5),
    ("        }", 5),
    ("    }", 5),
    ("}", 0),
]


class S3NaiveSwitch(VoiceScene):
    def place(self, block):
        block.scale_to_fit_height(min(7.4, block.height))
        if block.width > 8.6:
            block.scale_to_fit_width(8.6)
        block.to_corner(UL, buff=0.3)
        return block

    def construct(self):
        blocks = [self.place(CodeBlock(version_code(NAIVE, k), font_size=22)) for k in range(6)]
        code = blocks[0]

        with self.voice("s3_a") as v:
            self.play(FadeIn(code.bg), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.15) for l in code.lines], lag_ratio=0.08),
                      run_time=min(4.0, v.duration * 0.6))
            sw = VGroup(*[code.line_box(i, HILITE, 0.22) for i in code.find("switch (state)")])
            self.play(FadeIn(sw))
            self.wait_until(v, 0.92)
            self.play(FadeOut(sw))

        with self.voice("s3_b") as v:
            pb = code.find("NO_COIN  -> show")[0]
            hc = code.find("case HAS_COIN -> {")[0]
            so = code.find("case SOLD_OUT -> refund();")[0]
            box = code.line_box(pb, C_NOCOIN, 0.3)
            self.play(FadeIn(box))
            self.wait_until(v, 0.25)
            self.play(Transform(box, code.line_box(hc, C_HASCOIN, 0.3, j=hc + 3)))
            self.wait_until(v, 0.55)
            self.play(Transform(box, code.line_box(so, C_SOLDOUT, 0.3)))
            self.wait_until(v, 0.75)
            ic = code.find("void insertCoin")[0]
            rf = code.find("void refill")[0]
            self.play(Transform(box, VGroup(code.line_box(ic, GREY_B, 0.25, j=ic + 7),
                                            code.line_box(rf, GREY_B, 0.25, j=rf + 6))))
            self.wait_until(v, 0.97)
            self.play(FadeOut(box), run_time=0.4)

        with self.voice("s3_c") as v:
            fine = T("…and that's fine.\nFor now.", 24, OK).move_to(RIGHT * 4.9 + UP * 1.5)
            self.play(FadeIn(fine, shift=UP * 0.2))
            self.wait_until(v, 0.7)
            pm = VGroup(Circle(radius=0.3, fill_color=C_AMBER, fill_opacity=1, stroke_width=0),
                        RoundedRectangle(width=0.9, height=0.8, corner_radius=0.3, fill_color=C_AMBER,
                                         fill_opacity=1, stroke_width=0))
            pm.arrange(DOWN, buff=0.08).move_to(RIGHT * 5.8 + DOWN * 1.8)
            pm_label = T("product manager", 16, DIM).next_to(pm, DOWN, buff=0.15)
            self.play(FadeIn(pm, shift=LEFT), FadeIn(pm_label), FadeOut(fine))

        with self.voice("s3_d") as v:
            note = sticky("NEW: MAINTENANCE mode\nevery button → \"Out of service\"").move_to(RIGHT * 4.6 + UP * 2.2)
            self.play(FadeIn(note, shift=LEFT * 0.5, scale=0.9), Wiggle(pm))

        with self.voice("s3_e") as v:
            fracs = [0.02, 0.16, 0.27, 0.38, 0.62]
            flashes = VGroup()
            for k in range(1, 6):
                self.wait_until(v, fracs[k - 1])
                if k == 5:
                    note2 = sticky("ALSO: add cancel()", width=3.4).move_to(RIGHT * 4.9 + UP * 0.3)
                    self.play(FadeIn(note2, shift=LEFT * 0.5, scale=0.9), run_time=0.5)
                anim, fl = morph_code(code, blocks[k], version_mapping(NAIVE, k - 1, k), run_time=0.9)
                self.play(anim, flashes.animate.set_opacity(0.0))
                self.remove(code, code.bg, code.text, *code.lines)
                code = blocks[k]
                self.add(code, fl)
                self.remove(*flashes)
                flashes = fl
            self.wait_until(v, 0.9)
            self.play(FadeOut(flashes), FadeOut(note), FadeOut(note2), FadeOut(pm), FadeOut(pm_label))

        with self.voice("s3_f") as v:
            px = 4.4
            pairs = VGroup(*[
                VGroup(T(h, 26, c, weight=BOLD), T(d, 18, FG, line_spacing=1.1)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
                for h, c, d in [("① Scattered", C_HASCOIN, "one state's logic lives\nin every method"),
                                ("② Fragile", WARN, "every switch must stay\ncomplete, or: silent bug"),
                                ("③ Hidden transitions", HILITE, "state = … buried\ninside branches")]
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to(RIGHT * px)
            items = VGroup(*[m for pr in pairs for m in pr])
            green = VGroup(*[code.line_box(i, C_HASCOIN, 0.3) for i in code.find("HAS_COIN")
                             if "static" not in code.src_lines[i] and "case" in code.src_lines[i]])
            red = VGroup(*[code.line_box(i, WARN, 0.3) for i in code.find("switch (state)")])
            yel = VGroup(*[code.line_box(i, HILITE, 0.3) for i in range(len(code.src_lines))
                           if "state =" in code.src_lines[i] and "int state" not in code.src_lines[i]])
            self.play(FadeIn(items[0:2], shift=LEFT * 0.3), LaggedStart(*[FadeIn(g) for g in green], lag_ratio=0.15))
            self.wait_until(v, 0.33)
            self.play(FadeOut(green), FadeIn(items[2:4], shift=LEFT * 0.3),
                      LaggedStart(*[FadeIn(r) for r in red], lag_ratio=0.15))
            self.wait_until(v, 0.6)
            self.play(FadeOut(red), FadeIn(items[4:6], shift=LEFT * 0.3),
                      LaggedStart(*[FadeIn(y) for y in yel], lag_ratio=0.15))
            self.wait_until(v, 0.97)
            self.play(FadeOut(yel))

        with self.voice("s3_g") as v:
            self.wait_until(v, 0.45)
            dim = Rectangle(width=config.frame_width, height=config.frame_height, fill_color=BG,
                            fill_opacity=0.82, stroke_width=0)
            q = T("What if we organized it\nthe other way around?", 36, FG, weight=BOLD, line_spacing=1.2)
            self.play(FadeIn(dim), FadeOut(items), run_time=0.8)
            self.play(Write(q), run_time=1.5)
        self.wait(0.4)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — The behavior table, re-sliced (the aha moment)
# ═════════════════════════════════════════════════════════════════════
STATES = [("NoCoin", C_NOCOIN), ("HasCoin", C_HASCOIN), ("SoldOut", C_SOLDOUT)]
EVENTS = ["insertCoin()", "pressButton()", "refill()"]
CELLS = [
    [("accept coin", "→ HasCoin"), ('"Already paid"', None), ("refund", None)],
    [('"Insert coin"', None), ("dispense", "→ NoCoin/SoldOut"), ("refund", None)],
    [("stock += n", None), ("stock += n", None), ("stock += n", "→ NoCoin")],
]
CARD_LINES = {
    "NoCoin": ["insertCoin:  accept, → HasCoin", 'pressButton: "Insert coin"', "refill:      stock += n"],
    "HasCoin": ['insertCoin:  "Already paid"', "pressButton: dispense, → next", "refill:      stock += n"],
    "SoldOut": ["insertCoin:  refund", "pressButton: refund", "refill:      stock += n, → NoCoin"],
}


def build_table(cw=3.1, ch=1.15, lw=2.9, hh=0.8):
    tbl = VGroup()
    headers, rows_lbl, cells = VGroup(), VGroup(), [[None] * 3 for _ in range(3)]
    x0 = -(lw + 3 * cw) / 2
    y0 = (hh + 3 * ch) / 2
    for j, (name, color) in enumerate(STATES):
        h = T(name, 24, color, weight=BOLD).move_to([x0 + lw + cw * (j + 0.5), y0 - hh / 2, 0])
        headers.add(h)
    for i, ev in enumerate(EVENTS):
        lbl = C(ev, 21, FG)
        lbl.move_to([x0 + lw - 0.2 - lbl.width / 2, y0 - hh - ch * (i + 0.5), 0])
        rows_lbl.add(lbl)
        for j, (name, color) in enumerate(STATES):
            rect = Rectangle(width=cw - 0.08, height=ch - 0.08, fill_color=color, fill_opacity=0.16,
                             stroke_color=color, stroke_width=1.5)
            rect.move_to([x0 + lw + cw * (j + 0.5), y0 - hh - ch * (i + 0.5), 0])
            a, b = CELLS[i][j]
            txt = VGroup(A(a, 19, FG))
            if b:
                txt.add(T(b, 17, HILITE))
            txt.arrange(DOWN, buff=0.08).move_to(rect)
            cells[i][j] = VGroup(rect, txt)
    tbl.add(headers, rows_lbl, *[c for row in cells for c in row])
    return tbl, headers, rows_lbl, cells


def state_card(name, color, width=4.25, height=2.5):
    box = RoundedRectangle(width=width, height=height, corner_radius=0.18, stroke_color=color, stroke_width=3,
                           fill_color=color, fill_opacity=0.1)
    title = C(f"class {name}State", 20, color, weight=BOLD)
    lines = VGroup(*[C(s, 14, FG) for s in CARD_LINES[name]]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    if lines.width > width - 0.35:
        lines.scale_to_fit_width(width - 0.35)
    VGroup(title, lines).arrange(DOWN, buff=0.35).move_to(box)
    return VGroup(box, title, lines)


class S4BehaviorTable(VoiceScene):
    def construct(self):
        tbl, headers, rows_lbl, cells = build_table()
        tbl.shift(DOWN * 0.35)
        heading = T("The hidden behavior table", 30, FG, weight=BOLD).to_edge(UP, buff=0.4)

        with self.voice("s4_a") as v:
            self.play(Write(heading), run_time=1.0)
            self.wait_until(v, 0.25)
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in rows_lbl], lag_ratio=0.25))
            self.wait_until(v, 0.42)
            self.play(LaggedStart(*[FadeIn(h, shift=DOWN * 0.2) for h in headers], lag_ratio=0.25))
            self.wait_until(v, 0.6)
            self.play(LaggedStart(*[FadeIn(c, scale=0.9) for row in cells for c in row], lag_ratio=0.08),
                      run_time=2.2)

        with self.voice("s4_b") as v:
            bars = VGroup()
            for i in range(3):
                row = VGroup(rows_lbl[i], *cells[i])
                bars.add(SurroundingRectangle(row, color=HILITE, buff=0.07, stroke_width=4, corner_radius=0.08))
            cap = T("one method  =  one row  (a switch across the states)", 20, HILITE).to_edge(DOWN, buff=0.35)
            self.play(Create(bars[0]), FadeIn(cap))
            self.wait_until(v, 0.35)
            self.play(Create(bars[1]))
            self.play(Create(bars[2]))
            self.wait_until(v, 0.65)
            for j in range(3):
                self.play(Indicate(cells[1][j], color=STATES[j][1], scale_factor=1.06), run_time=0.5)

        with self.voice("s4_c") as v:
            cap2 = T("every row is a rainbow: each method mixes all states", 20, WARN).to_edge(DOWN, buff=0.35)
            self.play(Transform(cap, cap2))
            for i in range(3):
                self.play(LaggedStart(*[Indicate(cells[i][j], color=STATES[j][1], scale_factor=1.08)
                                        for j in range(3)], lag_ratio=0.25), run_time=0.9)

        with self.voice("s4_d") as v:
            self.play(FadeOut(bars), FadeOut(cap))
            colbars = VGroup()
            for j in range(3):
                col = VGroup(headers[j], *[cells[i][j] for i in range(3)])
                colbars.add(SurroundingRectangle(col, color=STATES[j][1], buff=0.08, stroke_width=5,
                                                 corner_radius=0.1))
            self.play(LaggedStart(*[Create(b) for b in colbars], lag_ratio=0.4), run_time=1.8)
            cap = T("one state  =  one column", 22, HILITE).to_edge(DOWN, buff=0.35)
            self.play(FadeIn(cap))
            self.wait_until(v, 0.6)
            cards = VGroup(*[state_card(n, c) for n, c in STATES]).arrange(RIGHT, buff=0.22).shift(DOWN * 0.3)
            self.play(FadeOut(rows_lbl), FadeOut(cap), run_time=0.5)
            for j in range(3):
                col = VGroup(headers[j], *[cells[i][j] for i in range(3)], colbars[j])
                self.play(ReplacementTransform(col, cards[j]), run_time=1.0)

        with self.voice("s4_e") as v:
            self.play(FadeOut(cards), FadeOut(heading), run_time=0.6)
            ltitle = T("Sliced by event", 26, FG, weight=BOLD)
            lsub = T("switch in every method", 17, DIM)
            rtitle = T("Sliced by state", 26, FG, weight=BOLD)
            rsub = T("one class per state", 17, DIM)
            lhead = VGroup(ltitle, lsub).arrange(DOWN, buff=0.12).move_to(LEFT * 3.6 + UP * 2.8)
            rhead = VGroup(rtitle, rsub).arrange(DOWN, buff=0.12).move_to(RIGHT * 3.6 + UP * 2.8)
            divider = DashedLine(UP * 3.4, DOWN * 3.4, stroke_color=GREY_D)
            rows = VGroup()
            for i, ev in enumerate(["insertCoin", "pressButton", "refill"]):
                sq = VGroup(*[Square(0.55, fill_color=c, fill_opacity=0.8, stroke_width=0) for _, c in STATES])
                sq.arrange(RIGHT, buff=0.1)
                lab = C(ev, 16, FG)
                rows.add(VGroup(lab, sq).arrange(RIGHT, buff=0.3))
            for r in rows:
                r[0].align_to(rows[1][0], RIGHT)
            rows.arrange(DOWN, buff=0.45, aligned_edge=RIGHT).move_to(LEFT * 3.9 + DOWN * 0.2)
            cols = VGroup(*[
                VGroup(RoundedRectangle(width=1.05, height=2.6, corner_radius=0.1, fill_color=c, fill_opacity=0.3,
                                        stroke_color=c, stroke_width=3),
                       T(n, 13, c, weight=BOLD).rotate(PI / 2))
                for n, c in STATES
            ])
            for cl in cols:
                cl[1].move_to(cl[0])
            cols.arrange(RIGHT, buff=0.22).move_to(RIGHT * 3.1 + DOWN * 0.2)
            self.play(FadeIn(lhead), FadeIn(rhead), Create(divider), FadeIn(rows), FadeIn(cols))
            self.wait_until(v, 0.2)
            new_sqs = VGroup()
            for r in rows:
                s = Square(0.55, fill_color=C_MAINT, fill_opacity=0.9, stroke_width=0).next_to(r[1], RIGHT, buff=0.1)
                new_sqs.add(s)
            for s in new_sqs:
                self.play(FadeIn(s, scale=1.4), Flash(s, color=WARN, flash_radius=0.45), run_time=0.55)
            lmark = VGroup(cross(), T("3 edits", 20, WARN)).arrange(RIGHT, buff=0.15).next_to(rows, DOWN, buff=0.5)
            self.play(FadeIn(lmark))
            self.wait_until(v, 0.58)
            newcol = VGroup(RoundedRectangle(width=1.05, height=2.6, corner_radius=0.1, fill_color=C_MAINT,
                                             fill_opacity=0.3, stroke_color=C_MAINT, stroke_width=3),
                            T("Maintenance", 13, C_MAINT, weight=BOLD).rotate(PI / 2))
            newcol[1].move_to(newcol[0])
            newcol.next_to(cols, RIGHT, buff=0.22)
            self.play(FadeIn(newcol, shift=LEFT * 1.5), run_time=0.9)
            rmark = VGroup(check(), T("1 new class", 20, OK)).arrange(RIGHT, buff=0.15).next_to(
                VGroup(cols, newcol), DOWN, buff=0.5)
            self.play(FadeIn(rmark), Indicate(cols, color=WHITE, scale_factor=1.0))

        with self.voice("s4_f") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.7)
            l1 = T("Same table.", 30, DIM)
            l2 = T("Cut the other way.", 30, DIM)
            g12 = VGroup(l1, l2).arrange(DOWN, buff=0.25).shift(UP * 1.4)
            self.play(FadeIn(l1, shift=UP * 0.2))
            self.wait_until(v, 0.22)
            self.play(FadeIn(l2, shift=UP * 0.2))
            self.wait_until(v, 0.5)
            big = VGroup(
                MarkupText(f'Group code by <span foreground="{HILITE}">state</span>,', font_size=46, weight=BOLD),
                MarkupText(f'not by <span foreground="{DIM}">event</span>.', font_size=46, weight=BOLD),
            ).arrange(DOWN, buff=0.3).shift(DOWN * 0.6)
            self.play(Write(big), run_time=2.0)
        self.wait(1.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — Building the pattern (the cartridge slot)
# ═════════════════════════════════════════════════════════════════════
CODE_INTERFACE = """
interface State {
    void insertCoin(VendingMachine m);
    void pressButton(VendingMachine m);
    void refill(VendingMachine m, int n);
}"""

CODE_CONTEXT = """
class VendingMachine {
    private State state = new NoCoinState();
    int stock = 5;

    void setState(State s) { this.state = s; }

    void insertCoin()  { state.insertCoin(this); }
    void pressButton() { state.pressButton(this); }
    void refill(int n) { state.refill(this, n); }
}"""

CODE_HASCOIN = """
class HasCoinState implements State {
    public void insertCoin(VendingMachine m) {
        m.show("Already paid");
    }
    public void pressButton(VendingMachine m) {
        m.dispense();
        m.stock--;
        m.setState(m.stock == 0 ? new SoldOutState()
                                : new NoCoinState());
    }
    public void refill(VendingMachine m, int n) {
        m.stock += n;
    }
}"""


class S5Cartridges(VoiceScene):
    def construct(self):
        # ── console analogy ──
        with self.voice("s5_a") as v:
            tv = RoundedRectangle(width=4.2, height=2.6, corner_radius=0.15, fill_color="#0B0D10",
                                  fill_opacity=1, stroke_color=GREY_B, stroke_width=4).shift(UP * 1.6)
            console = RoundedRectangle(width=3.4, height=1.0, corner_radius=0.2, fill_color="#4A4F5C",
                                       fill_opacity=1, stroke_color=GREY_B, stroke_width=3).shift(DOWN * 1.4)
            cslot = Rectangle(width=1.6, height=0.14, fill_color="#111", fill_opacity=1,
                              stroke_width=1.5, stroke_color=GREY_B).move_to(console.get_top() + DOWN * 0.18)
            ctitle = T("console", 18, DIM).next_to(console, DOWN, buff=0.2)
            self.play(FadeIn(tv), FadeIn(console), FadeIn(cslot), FadeIn(ctitle))
            gA = Cartridge("GAME A", C_NOCOIN, mono=False).rotate(PI / 2).scale(0.8).move_to(LEFT * 4.2 + DOWN * 1.2)
            gB = Cartridge("GAME B", C_SOLDOUT, mono=False).rotate(PI / 2).scale(0.8).move_to(RIGHT * 4.2 + DOWN * 1.2)
            self.play(FadeIn(gA), FadeIn(gB))
            self.wait_until(v, 0.3)
            slot_pos = cslot.get_center() + UP * 0.55
            scrA = VGroup(Triangle(fill_color=C_NOCOIN, fill_opacity=1, stroke_width=0).scale(0.6),
                          T("A", 28, BG, weight=BOLD)).move_to(tv)
            scrA[1].move_to(scrA[0]).shift(DOWN * 0.1)
            scrB = VGroup(Circle(radius=0.6, fill_color=C_SOLDOUT, fill_opacity=1, stroke_width=0),
                          T("B", 28, BG, weight=BOLD)).move_to(tv)
            self.play(gA.animate.move_to(slot_pos), run_time=0.8)
            self.play(FadeIn(scrA, scale=0.5))
            self.wait_until(v, 0.62)
            self.play(gA.animate.move_to(LEFT * 4.2 + DOWN * 1.2), FadeOut(scrA), run_time=0.7)
            self.play(gB.animate.move_to(slot_pos), run_time=0.8)
            self.play(FadeIn(scrB, scale=0.5))
            line = T("same console · different cartridge · different behavior", 20, HILITE).to_edge(DOWN, buff=0.35)
            self.play(FadeIn(line))
            console_grp = VGroup(tv, console, cslot, ctitle, gA, gB, scrB, line)

        # ── machine + cartridges ──
        vm = VendingMachine(with_slot=True).scale(0.74)
        vm.shift(LEFT * 5.55 + UP * 0.6 - vm.body.get_center())
        carts = cartridge_set(0.74)
        homes = {"NoCoin": LEFT * 6.2 + DOWN * 2.85, "HasCoin": LEFT * 4.55 + DOWN * 2.85,
                 "SoldOut": LEFT * 2.9 + DOWN * 2.85}
        for k, c in carts.items():
            c.move_to(homes[k])
        with self.voice("s5_b") as v:
            self.play(FadeOut(console_grp), run_time=0.6)
            self.play(FadeIn(vm, shift=RIGHT * 0.3), run_time=0.9)
            self.wait_until(v, 0.25)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in carts.values()], lag_ratio=0.3))
            self.wait_until(v, 0.6)
            self.play(Circumscribe(vm.cart_slot[0], color=HILITE, buff=0.08))
            self.play(carts["NoCoin"].animate.move_to(vm.slot_center()), run_time=0.9)
        current = "NoCoin"

        # ── interface + context code ──
        panel_x = 2.75
        left_x = -1.45
        intf = CodeBlock(CODE_INTERFACE, font_size=21)
        ctx = CodeBlock(CODE_CONTEXT, font_size=21)
        for b in (intf, ctx):
            if b.width > 8.3:
                b.scale_to_fit_width(8.3)
        intf.to_edge(UP, buff=0.65)
        ctx.next_to(intf, DOWN, buff=0.3)
        for b in (intf, ctx):
            b.shift(RIGHT * (left_x - b.get_left()[0]))
        with self.voice("s5_c") as v:
            lbl = T("the slot's shape", 16, DIM).next_to(intf, UP, buff=0.08).align_to(intf, LEFT)
            self.play(FadeIn(intf, shift=LEFT * 0.3), FadeIn(lbl))
            self.wait_until(v, 0.35)
            rows = [intf.line_box(i, HILITE, 0.2) for i in (1, 2, 3)]
            for r in rows:
                self.play(FadeIn(r), run_time=0.35)
            self.wait_until(v, 0.72)
            ms = VGroup(*[intf.line_box(i, C_NOCOIN, 0.25) for i in (1, 2, 3)])
            self.play(FadeOut(VGroup(*rows)), FadeIn(ms))
            self.play(FadeOut(ms), run_time=0.4)

        with self.voice("s5_d") as v:
            self.play(FadeIn(ctx, shift=UP * 0.3), FadeOut(lbl))
            self.play(FadeIn(ctx.line_box(1, C_NOCOIN, 0.25)), run_time=0.5)
            self.wait_until(v, 0.4)
            dele = VGroup(*[ctx.line_box(i, HILITE, 0.22) for i in (6, 7, 8)])
            self.play(LaggedStart(*[FadeIn(d) for d in dele], lag_ratio=0.3))
            tag = T("no ifs · no switches · just delegate", 18, HILITE).next_to(ctx, DOWN, buff=0.2)
            self.wait_until(v, 0.7)
            self.play(FadeIn(tag, shift=UP * 0.2))

        with self.voice("s5_e") as v:
            hc = CodeBlock(CODE_HASCOIN, font_size=20)
            if hc.height > 6.6:
                hc.scale_to_fit_height(6.6)
            if hc.width > 8.3:
                hc.scale_to_fit_width(8.3)
            hc.move_to([panel_x, 0.35, 0])
            ghost = carts["HasCoin"].copy()
            self.play(FadeOut(Group(*[m for m in self.mobjects if m not in (vm, *carts.values())])),
                      run_time=0.6)
            self.play(Indicate(carts["HasCoin"], color=C_HASCOIN))
            self.play(ghost.animate.scale(3).set_opacity(0).move_to(hc), FadeIn(hc), run_time=1.0)
            self.remove(ghost)
            self.wait_until(v, 0.25)
            self.play(FadeIn(hc.line_box(5, C_HASCOIN, 0.22, j=6)))
            self.wait_until(v, 0.6)
            trans = hc.line_box(7, HILITE, 0.3, j=8)
            self.play(FadeIn(trans), Indicate(VGroup(hc.lines[7], hc.lines[8]), color=HILITE, scale_factor=1.03))
            tlabel = T("the state picks the next state", 18, HILITE).next_to(hc, DOWN, buff=0.25)
            self.play(FadeIn(tlabel, shift=UP * 0.2))
            code_grp = [m for m in self.mobjects if m not in (vm, *carts.values())]

        # ── live run with call log + mini diagram ──
        vd = vending_diagram(node_size=22, edge_size=19).scale(0.62).move_to([panel_x, 1.95, 0])
        vd.ring.scale(1)  # ring is built at unscaled size; rebuild to match
        vd.ring = Circle(radius=vd.nodes["NoCoin"][0].width / 2 + 0.07, stroke_color=HILITE, stroke_width=4)
        log_box = RoundedRectangle(width=8.2, height=3.4, corner_radius=0.15, fill_color=CODE_BG, fill_opacity=1,
                                   stroke_color=CODE_STROKE, stroke_width=2).move_to([panel_x, -1.9, 0])
        log_title = T("call log", 16, DIM).next_to(log_box, UP, buff=0.08).align_to(log_box, LEFT)
        log = VGroup()
        stock_txt = C("stock: 5", 18, FG).next_to(vm, UP, buff=0.2)

        def show_log(entries):
            cw = C("M" * 20, 19).width / 20
            new = VGroup(*[C(s.lstrip(" "), 19, c) for s, c in entries]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            new.move_to(log_box).align_to(log_box, LEFT).shift(RIGHT * 0.35)
            for t, (s, _) in zip(new, entries):
                t.shift(RIGHT * cw * (len(s) - len(s.lstrip(" "))))
            anims = [FadeOut(log)] if len(log) else []
            return new, anims

        def forward(cart):
            ln = Line(vm.button.get_center(), cart.get_center()).set_stroke(HILITE, 7)
            return ShowPassingFlash(ln, time_width=0.7, run_time=0.6)

        def swap(old, new):
            return Succession(
                carts[old].animate(run_time=0.6).move_to(homes[old]),
                carts[new].animate(run_time=0.7).move_to(vm.slot_center()),
            )

        with self.voice("s5_f") as v:
            self.play(FadeOut(Group(*code_grp)), run_time=0.6)
            self.play(FadeIn(vd), FadeIn(log_box), FadeIn(log_title), FadeIn(stock_txt))
            self.play(vd.enter("NoCoin"))
            self.wait_until(v, 0.35)
            new, an = show_log([("machine.pressButton()", FG), ("  → NoCoinState.pressButton(m)", C_NOCOIN),
                                ('      m.show("Insert coin")', GREY_A)])
            self.play(vm.press())
            self.play(forward(carts["NoCoin"]), FadeIn(new[0]), *an)
            log = new
            self.play(Indicate(carts["NoCoin"], color=C_NOCOIN), FadeIn(new[1]))
            self.play(vm.set_lcd("INSERT COIN", HILITE), FadeIn(new[2]))

        with self.voice("s5_g") as v:
            new, an = show_log([("machine.insertCoin()", FG), ("  → NoCoinState.insertCoin(m)", C_NOCOIN),
                                ("      m.setState(new HasCoinState())", HILITE)])
            coin = make_coin().move_to(vm.slot.get_center() + UP * 1.5 + RIGHT * 0.5)
            self.play(FadeIn(coin), run_time=0.3)
            self.play(vm.coin_in(coin), *an, FadeIn(new[0]))
            log = new
            self.play(forward(carts["NoCoin"]), FadeIn(new[1]))
            self.wait_until(v, 0.45)
            self.play(FadeIn(new[2]))
            self.play(swap("NoCoin", "HasCoin"), vd.goto("HasCoin", run_time=1.3))
            current = "HasCoin"

        with self.voice("s5_h") as v:
            new, an = show_log([("machine.pressButton()", FG), ("  → HasCoinState.pressButton(m)", C_HASCOIN),
                                ("      m.dispense(); m.stock--;", GREY_A),
                                ("      m.setState(new NoCoinState())", HILITE)])
            self.play(vm.press(), *an, FadeIn(new[0]))
            log = new
            self.play(forward(carts["HasCoin"]), FadeIn(new[1]))
            self.wait_until(v, 0.45)
            snack, drop = vm.dispense(4)
            self.add(snack)
            self.play(drop, FadeIn(new[2]), vm.set_lcd("ENJOY!"),
                      Transform(stock_txt, C("stock: 4", 18, FG).move_to(stock_txt)))
            self.play(FadeIn(new[3]))
            self.play(swap("HasCoin", "NoCoin"), vd.goto("NoCoin", "pressButton()", run_time=1.3), FadeOut(snack))

        with self.voice("s5_i") as v:
            # fast-forward: sell out
            ff = T("⏩  …3 more sales…", 18, DIM).next_to(stock_txt, UP, buff=0.15)
            self.play(FadeIn(ff), Transform(stock_txt, C("stock: 1", 18, FG).move_to(stock_txt)),
                      *[vm.snacks[i].animate.set_opacity(0.15) for i in (0, 2, 7)], run_time=0.8)
            self.play(swap("NoCoin", "HasCoin"), vd.goto("HasCoin", run_time=1.0), run_time=1.0)
            new, an = show_log([("machine.pressButton()   // stock 1 → 0", FG),
                                ("  → HasCoinState.pressButton(m)", C_HASCOIN),
                                ("      m.setState(new SoldOutState())", HILITE)])
            self.play(vm.press(), *an, FadeIn(new))
            log = new
            self.play(vm.sold_out(), vm.set_lcd("SOLD OUT", C_SOLDOUT),
                      Transform(stock_txt, C("stock: 0", 18, WARN).move_to(stock_txt)), FadeOut(ff))
            self.play(swap("HasCoin", "SoldOut"), vd.goto("SoldOut", run_time=1.3))

        with self.voice("s5_j") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
            q1 = T("“Allow an object to alter its behavior", 28, FG)
            q2 = T(" when its internal state changes.", 28, FG)
            q3a = T(" The object will ", 28, FG)
            q3b = T("appear to change its class.”", 28, HILITE)
            q3 = VGroup(q3a, q3b).arrange(RIGHT, buff=0.12)
            q3b.align_to(q3a, DOWN)
            quote = VGroup(q1, q2, q3).arrange(DOWN, aligned_edge=LEFT, buff=0.3).shift(UP * 0.6)
            cite = T("— Gamma, Helm, Johnson & Vlissides, Design Patterns (1994)", 17, DIM)
            cite.next_to(quote, DOWN, buff=0.5).align_to(quote, RIGHT)
            self.play(FadeIn(q1, shift=UP * 0.2), run_time=1.0)
            self.wait_until(v, 0.45)
            self.play(FadeIn(q2, shift=UP * 0.2), run_time=0.8)
            self.wait_until(v, 0.7)
            self.play(FadeIn(q3, shift=UP * 0.2), FadeIn(cite), run_time=0.8)
            self.play(Create(Underline(q3b, color=HILITE, buff=0.08)))

        with self.voice("s5_k") as v:
            quote_grp = Group(*self.mobjects)
            self.play(quote_grp.animate.scale(0.7).to_edge(UP, buff=0.4), run_time=0.8)
            vm2 = VendingMachine(with_slot=True).scale(0.55).move_to(LEFT * 0.6 + DOWN * 1.6)
            c2 = cartridge_set(0.55)
            for c in c2.values():
                c.move_to(vm2.slot_center() + RIGHT * 2.2)
                c.set_opacity(0)
            c2["NoCoin"].set_opacity(1).move_to(vm2.slot_center())
            self.play(FadeIn(vm2), FadeIn(c2["NoCoin"]))
            order = ["NoCoin", "HasCoin", "SoldOut"]
            for a, b in zip(order, order[1:]):
                self.play(c2[a].animate.shift(RIGHT * 2.2).set_opacity(0), run_time=0.45)
                c2[b].set_opacity(1)
                self.play(FadeIn(c2[b], shift=LEFT * 0.4), c2[b].animate.move_to(vm2.slot_center()), run_time=0.5)
        self.wait(0.4)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — The pattern's anatomy + design choices
# ═════════════════════════════════════════════════════════════════════
class S6Anatomy(VoiceScene):
    def construct(self):
        vm = VendingMachine(with_slot=True).scale(0.7).move_to(LEFT * 4.8 + UP * 0.6)
        carts = cartridge_set(0.7)
        cl = VGroup(*carts.values()).arrange(RIGHT, buff=0.3).move_to(RIGHT * 2.4 + DOWN * 1.8)
        heading = T("The anatomy", 30, FG, weight=BOLD).to_edge(UP, buff=0.35)

        ctx = UMLClass("Context", ["- state: State", "+ setState(s)", "+ request()"], width=3.0).move_to(
            LEFT * 4.6 + UP * 0.9)
        intf = UMLClass("State", ["handle(ctx)"], color=HILITE, stereotype="interface", width=3.0).move_to(
            RIGHT * 2.4 + UP * 1.3)
        concs = VGroup(*[UMLClass(n, ["handle(ctx)"], color=c, width=2.6, size=18)
                         for n, c in [("ConcreteStateA", C_NOCOIN), ("ConcreteStateB", C_HASCOIN),
                                      ("ConcreteStateC", C_SOLDOUT)]]).arrange(RIGHT, buff=0.3)
        concs.move_to(RIGHT * 2.4 + DOWN * 1.6)
        agg = has_arrow(ctx, intf)
        inh = VGroup(*[inherit_arrow(c, intf) for c in concs])
        ex_ctx = C("(VendingMachine)", 15, DIM).next_to(ctx, UP, buff=0.12)
        ex_concs = VGroup(*[C(f"({n})", 14, DIM).next_to(c, DOWN, buff=0.12)
                            for n, c in zip(["NoCoinState", "HasCoinState", "SoldOutState"], concs)])

        with self.voice("s6_a") as v:
            self.play(FadeIn(vm), FadeIn(cl), Write(heading), run_time=1.0)
            self.play(ReplacementTransform(vm, ctx), ReplacementTransform(cl, concs), run_time=1.4)
            self.play(FadeIn(intf, shift=DOWN * 0.2), Create(agg), LaggedStart(*[Create(a) for a in inh]),
                      FadeIn(ex_ctx), FadeIn(ex_concs))

        with self.voice("s6_b") as v:
            d1 = T("what clients talk to;\nholds a State, delegates", 17, FG, line_spacing=1.1)
            d1.next_to(ctx, DOWN, buff=0.35)
            d2 = T("the contract every state agrees on", 17, HILITE).next_to(intf, UP, buff=0.25)
            d3 = T("one state's behavior + its outgoing transitions", 17, FG).next_to(ex_concs, DOWN, buff=0.2)
            self.play(Indicate(ctx, color=WHITE, scale_factor=1.04), FadeIn(d1, shift=UP * 0.2))
            self.wait_until(v, 0.42)
            self.play(Indicate(intf, color=HILITE, scale_factor=1.04), FadeIn(d2, shift=DOWN * 0.2))
            self.wait_until(v, 0.62)
            self.play(LaggedStart(*[Circumscribe(c, color=c.box.get_stroke_color(), buff=0.06)
                                    for c in concs], lag_ratio=0.2), FadeIn(d3, shift=UP * 0.2))

        def mini_nodes(x):
            ns = VGroup(*[
                VGroup(Circle(radius=0.42, stroke_color=c, stroke_width=4, fill_color=c, fill_opacity=0.15),
                       T(n, 14, c, weight=BOLD))
                for n, c in [("NoCoin", C_NOCOIN), ("HasCoin", C_HASCOIN), ("SoldOut", C_SOLDOUT)]
            ])
            for n in ns:
                n[1].move_to(n[0])
            ns[0].move_to([x - 1.5, -0.3, 0])
            ns[1].move_to([x + 1.5, -0.3, 0])
            ns[2].move_to([x, -2.2, 0])
            return ns

        with self.voice("s6_c") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.7)
            q = T("Choice 1: who decides the transitions?", 26, FG, weight=BOLD).to_edge(UP, buff=0.4)
            self.play(Write(q), run_time=1.0)
            lt = T("States decide", 24, C_HASCOIN, weight=BOLD).move_to(LEFT * 3.6 + UP * 2.2)
            ln = mini_nodes(-3.6)
            larrs = VGroup(
                CurvedArrow(ln[0].get_right() + UP * 0.1, ln[1].get_left() + UP * 0.1, angle=-0.6, color=HILITE),
                CurvedArrow(ln[1].get_bottom(), ln[2].get_right(), angle=-0.4, color=HILITE),
                CurvedArrow(ln[2].get_left(), ln[0].get_bottom(), angle=-0.4, color=HILITE),
            )
            lcode = C("m.setState(new SoldOutState());", 15, HILITE).move_to(LEFT * 3.6 + DOWN * 3.2)
            self.wait_until(v, 0.3)
            self.play(FadeIn(lt), LaggedStart(*[FadeIn(n) for n in ln], lag_ratio=0.2))
            self.play(LaggedStart(*[Create(a) for a in larrs], lag_ratio=0.3), FadeIn(lcode))
            self.wait_until(v, 0.7)
            lnote = VGroup(T("+ flexible", 17, OK), T("− states know each other", 17, WARN)).arrange(
                DOWN, aligned_edge=LEFT, buff=0.1).next_to(lt, DOWN, buff=0.2)
            self.play(FadeIn(lnote[0]))
            self.play(FadeIn(lnote[1]), *[Indicate(a, color=WARN) for a in larrs])

        with self.voice("s6_d") as v:
            div = DashedLine(UP * 2.6, DOWN * 3.6, stroke_color=GREY_D)
            rt = T("Context decides", 24, C_NOCOIN, weight=BOLD).move_to(RIGHT * 3.6 + UP * 2.2)
            table = VGroup(*[C(s, 14, FG) for s in [
                "(NoCoin,  insertCoin)  → HasCoin",
                "(HasCoin, pressButton) → NoCoin",
                "(SoldOut, refill)      → NoCoin",
            ]]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            tbox = SurroundingRectangle(table, buff=0.2, corner_radius=0.1, fill_color=CODE_BG, fill_opacity=1,
                                        stroke_color=HILITE, stroke_width=2)
            tgroup = VGroup(tbox, table).move_to(RIGHT * 3.6 + UP * 0.2)
            ttl = T("transitions (in Context)", 14, HILITE).next_to(tbox, UP, buff=0.08)
            rn = mini_nodes(3.6).shift(DOWN * 0.75)
            self.play(Create(div), FadeIn(rt))
            self.play(FadeIn(tgroup, shift=DOWN * 0.2), FadeIn(ttl), LaggedStart(*[FadeIn(n) for n in rn]))
            rarrs = VGroup(*[Arrow(tbox.get_bottom(), n.get_top(), buff=0.1, color=GREY_B, stroke_width=3,
                                   max_tip_length_to_length_ratio=0.12) for n in rn])
            self.play(LaggedStart(*[GrowArrow(a) for a in rarrs], lag_ratio=0.2))
            self.wait_until(v, 0.55)
            rnote = VGroup(T("+ states independent", 17, OK), T("+ rules in one place", 17, OK)).arrange(
                DOWN, aligned_edge=LEFT, buff=0.1).next_to(rt, DOWN, buff=0.2)
            ttl.next_to(tbox, UP, buff=0.08)
            self.play(FadeIn(rnote), ttl.animate.set_opacity(0))
            self.wait_until(v, 0.72)
            verdict = T("Neither is wrong.", 24, FG, weight=BOLD).to_edge(DOWN, buff=0.25)
            self.play(FadeIn(verdict, shift=UP * 0.2), FadeOut(lcode))

        with self.voice("s6_e") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.7)
            q = T("Choice 2: a new object on every transition?", 26, FG, weight=BOLD).to_edge(UP, buff=0.4)
            self.play(Write(q), run_time=1.0)
            copies = VGroup(*[Cartridge("new NoCoinState()", C_NOCOIN, width=2.9, size=15).scale(0.75)
                              for _ in range(6)])
            copies.arrange_in_grid(2, 3, buff=0.25).move_to(LEFT * 3.4 + UP * 0.6)
            self.play(LaggedStart(*[FadeIn(c, scale=0.6) for c in copies], lag_ratio=0.15), run_time=1.4)
            self.wait_until(v, 0.42)
            one = Cartridge("NO_COIN", C_NOCOIN, width=2.4, size=20).move_to(LEFT * 3.4 + UP * 0.6)
            one_lbl = T("one shared instance", 18, HILITE).next_to(one, DOWN, buff=0.25)
            self.play(*[ReplacementTransform(c, one) for c in copies], run_time=1.0)
            self.play(FadeIn(one_lbl))
            code = CodeBlock("""
final class States {
    static final State NO_COIN  = new NoCoinState();
    static final State HAS_COIN = new HasCoinState();
    static final State SOLD_OUT = new SoldOutState();
}
// inside a state:
m.setState(States.HAS_COIN);""", font_size=19)
            if code.width > 7.2:
                code.scale_to_fit_width(7.2)
            code.move_to(RIGHT * 3.0 + UP * 0.3)
            self.play(FadeIn(code, shift=LEFT * 0.3))
            self.wait_until(v, 0.75)
            caveat = T("works when states hold no fields of their own", 18, DIM).to_edge(DOWN, buff=0.6)
            self.play(FadeIn(caveat))
        self.wait(0.4)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — Document workflow
# ═════════════════════════════════════════════════════════════════════
C_DRAFT = "#A0A7B4"


def doc_diagram(with_archive=False):
    nodes = {
        "Draft": ((-4.6, 1.9, 0), C_DRAFT, "Draft"),
        "Moderation": ((0, 1.9, 0), C_AMBER, "Moderation"),
        "Published": ((4.6, 1.9, 0), C_HASCOIN, "Published"),
    }
    edges = [
        ("Draft", "Moderation", "publish()", -0.45),
        ("Moderation", "Draft", "reject()", -0.45),
        ("Moderation", "Published", "publish() [admin]", -0.45),
    ]
    if with_archive:
        nodes["Archived"] = ((4.6, -1.0, 0), C_MAINT, "Archived")
        edges.append(("Published", "Archived", "expire()", 0))
    return StateDiagram(nodes, edges, r=0.8, node_size=17, edge_size=16)


def doc_icon(label, color):
    page = Polygon([-0.55, 0.75, 0], [0.3, 0.75, 0], [0.55, 0.5, 0], [0.55, -0.75, 0], [-0.55, -0.75, 0],
                   fill_color="#F1F1F1", fill_opacity=1, stroke_color=GREY_B, stroke_width=2)
    fold = Polygon([0.3, 0.75, 0], [0.3, 0.5, 0], [0.55, 0.5, 0], fill_color="#CFCFCF", fill_opacity=1,
                   stroke_width=1, stroke_color=GREY_B)
    lines = VGroup(*[Line([-0.38, y, 0], [0.38, y, 0], stroke_color=GREY_B, stroke_width=3)
                     for y in (0.3, 0.05, -0.2, -0.45)])
    badge = RoundedRectangle(width=1.6, height=0.38, corner_radius=0.12, fill_color=color, fill_opacity=1,
                             stroke_width=0).next_to(page, DOWN, buff=0.15)
    btxt = T(label, 15, BG, weight=BOLD).move_to(badge)
    g = VGroup(page, fold, lines, badge, btxt)
    g.badge, g.btxt = badge, btxt
    return g


class S7DocumentWorkflow(VoiceScene):
    def construct(self):
        heading = T("Example 2: a publishing workflow", 28, FG, weight=BOLD).to_edge(UP, buff=0.35)
        dd = doc_diagram()
        dd.shift(DOWN * 0.3)

        with self.voice("s7_a") as v:
            self.play(Write(heading), run_time=1.0)
            self.wait_until(v, 0.35)
            self.play(LaggedStart(*[DrawBorderThenFill(n) for n in dd.node_group], lag_ratio=0.3),
                      LaggedStart(*[Create(e) for e in dd.edge_group], lag_ratio=0.3), run_time=1.8)
            doc = doc_icon("DRAFT", C_DRAFT).move_to([-4.6, -1.6, 0])
            self.play(FadeIn(doc, shift=UP * 0.3), dd.enter("Draft"))
            for name, col, x in [("Moderation", C_AMBER, 0), ("Published", C_HASCOIN, 4.6)]:
                newdoc = doc_icon(name.upper(), col).move_to([x, -1.6, 0])
                self.play(dd.goto(name, run_time=1.0), Transform(doc, newdoc, run_time=1.0))

        with self.voice("s7_b") as v:
            self.play(FadeOut(doc), dd.animate.scale(0.75).shift(UP * 0.8), FadeOut(dd.ring), run_time=0.8)
            cols = [-4.2, 0.2, 4.2]
            hdr = VGroup(T("state", 18, DIM), T("publish() by Author", 18, DIM), T("publish() by Admin", 18, DIM))
            rows_data = [
                ("Draft", C_DRAFT, "→ Moderation", "→ Published"),
                ("Moderation", C_AMBER, '"Waiting for review"', "→ Published"),
                ("Published", C_HASCOIN, "no-op", "no-op"),
            ]
            y = -0.8
            for t, x in zip(hdr, cols):
                t.move_to([x, y, 0])
            hline = Line([-6.2, y - 0.3, 0], [6.2, y - 0.3, 0], stroke_color=GREY_D)
            self.play(FadeIn(hdr), Create(hline))
            rows = VGroup()
            for i, (s, c, a, b) in enumerate(rows_data):
                yy = y - 0.8 - i * 0.7
                r = VGroup(T(s, 20, c, weight=BOLD).move_to([cols[0], yy, 0]),
                           A(a, 18, HILITE if a.startswith("→") else FG).move_to([cols[1], yy, 0]),
                           A(b, 18, HILITE if b.startswith("→") else FG).move_to([cols[2], yy, 0]))
                rows.add(r)
            for i, frac in enumerate([0.22, 0.45, 0.75]):
                self.wait_until(v, frac)
                self.play(FadeIn(rows[i], shift=UP * 0.2), Indicate(dd.nodes[rows_data[i][0]], color=rows_data[i][1]))

        with self.voice("s7_c") as v:
            self.play(*[FadeOut(m) for m in self.mobjects if m is not heading], run_time=0.6)
            code = CodeBlock("""
class ModerationState implements DocState {
    public void publish(Document d, User u) {
        if (u.isAdmin()) d.setState(new PublishedState());
        else d.notifyAuthor("Waiting for review");
    }
    public void reject(Document d) {
        d.setState(new DraftState());
    }
}""", font_size=22)
            if code.width > 12:
                code.scale_to_fit_width(12)
            code.shift(UP * 0.3)
            self.play(FadeIn(code, shift=UP * 0.3))
            self.wait_until(v, 0.3)
            box = code.line_box(2, C_AMBER, 0.3)
            role = T("branching on the user's role: fine", 20, C_AMBER).next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(box), FadeIn(role))
            self.wait_until(v, 0.6)
            gone = T("branching on the document's own state: gone", 20, OK).next_to(role, DOWN, buff=0.2)
            self.play(FadeIn(gone, shift=UP * 0.2))

        with self.voice("s7_d") as v:
            self.play(*[FadeOut(m) for m in self.mobjects if m is not heading], run_time=0.6)
            req = sticky("NEW: published docs expire\nafter 30 days → Archived", width=4.6)
            req.move_to(LEFT * 3.6 + DOWN * 1.2)
            dd2 = doc_diagram(with_archive=True).shift(DOWN * 0.2)
            old_nodes = VGroup(*[dd2.nodes[n] for n in ("Draft", "Moderation", "Published")])
            old_edges = VGroup(*[e for e in dd2.edge_group][:3])
            arch_node = dd2.nodes["Archived"]
            arch_edge = dd2.edge_group[3]
            self.play(FadeIn(old_nodes), FadeIn(old_edges), FadeIn(req, shift=LEFT * 0.3))
            self.wait_until(v, 0.3)
            dim_anims = []
            for n in old_nodes:
                dim_anims += [n[0].animate.set_stroke(opacity=0.35).set_fill(opacity=0.04), n[1].animate.set_opacity(0.35)]
            self.play(*dim_anims, old_edges.animate.set_opacity(0.3), FadeOut(req))
            plus1 = T("+1 class", 18, C_MAINT).next_to(arch_node, RIGHT, buff=0.2)
            self.play(DrawBorderThenFill(arch_node), FadeIn(plus1))
            arch_edge[0].set_color(HILITE)
            arch_edge[1].set_color(HILITE)
            self.play(Create(arch_edge))
            self.wait_until(v, 0.55)
            pcode = CodeBlock("""
class PublishedState implements DocState {
    public void publish(Document d, User u) { }  // no-op
    public void expire(Document d) {
        d.setState(new ArchivedState());
    }
}""", font_size=20)
            if pcode.width > 8.4:
                pcode.scale_to_fit_width(8.4)
            pcode.move_to(LEFT * 2.3 + DOWN * 2.15)
            pub = dd2.nodes["Published"]
            self.play(FadeIn(pcode, shift=UP * 0.3), pub[0].animate.set_stroke(opacity=1).set_fill(opacity=0.12),
                      pub[1].animate.set_opacity(1))
            self.play(FadeIn(pcode.line_box(2, OK, 0.3, j=4)))
            self.wait_until(v, 0.82)
            untouched = T("everything else: untouched", 20, OK).next_to(arch_node, LEFT, buff=1.2).shift(DOWN * 0.1)
            self.play(FadeIn(untouched), Indicate(old_nodes, color=GREY_B, scale_factor=1.0))

        with self.voice("s7_e") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
            title = T("The same shape, everywhere", 28, FG, weight=BOLD).to_edge(UP, buff=0.5)
            self.play(FadeIn(title))
            examples = [
                ("TCP connection", ["Listen", "Established", "Closed"]),
                ("Order", ["Placed", "Paid", "Shipped"]),
                ("Game character", ["Idle", "Running", "Jumping"]),
                ("Traffic light", ["Green", "Yellow", "Red"]),
            ]
            palette = [C_NOCOIN, C_HASCOIN, C_SOLDOUT]
            rows = VGroup()
            for name, states in examples:
                chain = VGroup()
                for k, s in enumerate(states):
                    pill = VGroup(RoundedRectangle(width=2.3, height=0.6, corner_radius=0.3, stroke_color=palette[k],
                                                   fill_color=palette[k], fill_opacity=0.18, stroke_width=3),
                                  T(s, 17, palette[k], weight=BOLD))
                    pill[1].move_to(pill[0])
                    chain.add(pill)
                chain.arrange(RIGHT, buff=0.6)
                arrows = VGroup(*[Arrow(chain[k].get_right(), chain[k + 1].get_left(), buff=0.05, color=GREY_B,
                                        stroke_width=3, max_tip_length_to_length_ratio=0.3) for k in range(2)])
                lab = T(name, 20, FG).set_width(min(T(name, 20).width, 3.2))
                rows.add(VGroup(lab, VGroup(chain, arrows)))
            for r in rows:
                r[0].move_to([-4.6, 0, 0])
                r[1].move_to([1.8, 0, 0])
            for i, r in enumerate(rows):
                r.shift(UP * (1.5 - i * 1.25))
            for i, frac in enumerate([0.12, 0.3, 0.48, 0.7]):
                self.wait_until(v, frac)
                self.play(FadeIn(rows[i][0], shift=RIGHT * 0.2),
                          LaggedStart(*[FadeIn(p, shift=RIGHT * 0.2) for p in rows[i][1][0]], lag_ratio=0.2),
                          FadeIn(rows[i][1][1]), run_time=0.8)
        self.wait(0.4)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — State vs Strategy
# ═════════════════════════════════════════════════════════════════════
def mini_uml(title, title_color, ctx_name, intf_name, concretes):
    head = T(title, 28, title_color, weight=BOLD)
    ctx = UMLClass(ctx_name, [], width=2.9, size=18)
    intf = UMLClass(intf_name, [], stereotype="interface", width=2.9, size=18, color=title_color)
    concs = VGroup(*[UMLClass(n, [], width=1.75, size=14, color=c) for n, c in concretes]).arrange(RIGHT, buff=0.18)
    ctx.move_to(UP * 1.0 + LEFT * 1.7)
    intf.move_to(UP * 1.0 + RIGHT * 1.7)
    ctx.shift(LEFT * 0.0)
    concs.move_to(DOWN * 0.9 + RIGHT * 0.9)
    agg = Arrow(ctx.get_right(), intf.get_left(), buff=0.05, color=GREY_B, stroke_width=3,
                max_tip_length_to_length_ratio=0.25)
    inh = VGroup(*[inherit_arrow(c, intf) for c in concs])
    g = VGroup(ctx, intf, concs, agg, inh)
    head.next_to(g, UP, buff=0.3)
    return VGroup(head, g)


class S8StateVsStrategy(VoiceScene):
    def construct(self):
        left = mini_uml("State", C_HASCOIN, "VendingMachine", "State",
                        [("NoCoin", C_NOCOIN), ("HasCoin", C_HASCOIN), ("SoldOut", C_SOLDOUT)])
        right = mini_uml("Strategy", C_NOCOIN, "Navigator", "RouteStrategy",
                         [("Fastest", GREY_A), ("Shortest", GREY_A), ("NoTolls", GREY_A)])
        for g, x in ((left, -3.6), (right, 3.6)):
            g.scale(0.92).move_to([x, 1.95, 0])

        with self.voice("s8_a") as v:
            self.play(FadeIn(left, shift=RIGHT * 0.3))
            self.wait_until(v, 0.22)
            self.play(FadeIn(right, shift=LEFT * 0.3))
            self.wait_until(v, 0.5)
            self.play(Indicate(left[1], color=WHITE, scale_factor=1.03), Indicate(right[1], color=WHITE, scale_factor=1.03))
            eq = T("same shape", 22, HILITE).move_to(UP * 0.25)
            self.play(FadeIn(eq))
            self.wait_until(v, 0.8)
            eq2 = T("different intent", 22, WARN).move_to(UP * 0.25)
            self.play(Transform(eq, eq2))

        xs = [-4.3, 0.3, 4.4]
        top = -0.35
        hdr = VGroup(T("", 18), T("State", 22, C_HASCOIN, weight=BOLD), T("Strategy", 22, C_NOCOIN, weight=BOLD))
        for t, x in zip(hdr, xs):
            t.move_to([x, top, 0])
        hline = Line([-6.5, top - 0.3, 0], [6.5, top - 0.3, 0], stroke_color=GREY_D)
        data = [
            ("Who picks it?", "the object itself", "the client, from outside"),
            ("Know each other?", "often (transitions)", "no, independent"),
            ("Changes over time?", "constantly", "usually set once"),
            ("Answers…", "what situation am I in?", "how should I do this?"),
        ]
        rows = VGroup()
        for i, (a, b, c) in enumerate(data):
            yy = top - 0.8 - i * 0.68
            rows.add(VGroup(T(a, 18, DIM).move_to([xs[0], yy, 0]), T(b, 19, FG).move_to([xs[1], yy, 0]),
                            T(c, 19, FG).move_to([xs[2], yy, 0])))

        with self.voice("s8_b") as v:
            self.play(FadeOut(eq), FadeIn(hdr), Create(hline))
            self.play(FadeIn(rows[0], shift=UP * 0.2))
            self.play(Indicate(rows[0][2], color=C_NOCOIN))
            self.wait_until(v, 0.55)
            self.play(Indicate(rows[0][1], color=C_HASCOIN))
        with self.voice("s8_c") as v:
            self.play(FadeIn(rows[1], shift=UP * 0.2))
            self.wait_until(v, 0.5)
            self.play(Indicate(left[1][4], color=HILITE))
        with self.voice("s8_d") as v:
            self.play(FadeIn(rows[2], shift=UP * 0.2))
            self.wait_until(v, 0.4)
            self.play(FadeIn(rows[3], shift=UP * 0.2))

        with self.voice("s8_e") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
            phone = RoundedRectangle(width=3.2, height=4.6, corner_radius=0.35, fill_color="#101418", fill_opacity=1,
                                     stroke_color=GREY_B, stroke_width=4).move_to(LEFT * 3.6 + DOWN * 0.1)
            ptitle = T("Route options", 18, DIM).move_to(phone.get_top() + DOWN * 0.6)
            opts = VGroup()
            for s in ["Fastest", "Shortest", "Avoid tolls"]:
                pill = VGroup(RoundedRectangle(width=2.5, height=0.62, corner_radius=0.3, stroke_color=GREY_B,
                                               fill_color=PANEL, fill_opacity=1, stroke_width=2), T(s, 18, FG))
                pill[1].move_to(pill[0])
                opts.add(pill)
            opts.arrange(DOWN, buff=0.3).next_to(ptitle, DOWN, buff=0.4)
            lcap = VGroup(T("Strategy", 24, C_NOCOIN, weight=BOLD), T("you choose it, it stays", 18, FG)).arrange(
                DOWN, buff=0.12).next_to(phone, DOWN, buff=0.3)
            tl = TrafficLight().scale(0.85).move_to(RIGHT * 3.6 + DOWN * 0.1)
            rcap = VGroup(T("State", 24, C_HASCOIN, weight=BOLD), T("it changes itself", 18, FG)).arrange(
                DOWN, buff=0.12).next_to(tl, DOWN, buff=0.3)
            self.play(FadeIn(phone), FadeIn(ptitle), FadeIn(opts))
            self.wait_until(v, 0.12)
            tap = Circle(radius=0.2, stroke_color=C_NOCOIN, stroke_width=4).move_to(opts[2])
            self.play(Create(tap), opts[2][0].animate.set_fill(C_NOCOIN, 0.35).set_stroke(C_NOCOIN))
            self.play(tap.animate.scale(3).set_opacity(0), run_time=0.5)
            self.play(FadeIn(lcap))
            self.wait_until(v, 0.5)
            self.play(FadeIn(tl), FadeIn(rcap), tl.turn_on("green"))
            seq = ["yellow", "red", "green", "yellow"]
            k = 0
            while v.remaining > 0.9:
                self.wait(0.45)
                self.play(tl.turn_on(seq[k % 4]))
                k += 1

        with self.voice("s8_f") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
            l1 = MarkupText(f'<span foreground="{C_NOCOIN}">Strategy</span> is chosen.', font_size=44, weight=BOLD)
            l2 = MarkupText(f'<span foreground="{C_HASCOIN}">State</span> is lived.', font_size=44, weight=BOLD)
            g = VGroup(l1, l2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
            self.play(FadeIn(l1, shift=UP * 0.2))
            self.play(FadeIn(l2, shift=UP * 0.2))
        self.wait(1.2)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — When to use it + recap
# ═════════════════════════════════════════════════════════════════════
class S9Recap(VoiceScene):
    def construct(self):
        heading = T("When to use it", 30, FG, weight=BOLD).to_edge(UP, buff=0.45)
        use = [
            "behavior changes a lot\nwith state",
            "the same switch(state)\nin many methods",
            "new states will\nkeep arriving",
        ]
        skip = [
            "two states, one boolean",
            "the logic is tiny",
            "mostly data, little behavior\n(an enum may do)",
        ]

        def items(texts, mark):
            g = VGroup()
            for s in texts:
                g.add(VGroup(mark(), T(s, 20, FG, line_spacing=1.1)).arrange(RIGHT, buff=0.3, aligned_edge=UP))
            return g.arrange(DOWN, aligned_edge=LEFT, buff=0.45)

        use_g = items(use, check)
        skip_g = items(skip, cross)
        use_h = T("Use it when", 24, OK, weight=BOLD)
        skip_h = T("Skip it when", 24, WARN, weight=BOLD)
        lcol = VGroup(use_h, use_g).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(LEFT * 3.4 + DOWN * 0.3)
        rcol = VGroup(skip_h, skip_g).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(RIGHT * 3.4 + DOWN * 0.3)
        lcol.align_to(rcol, UP)

        with self.voice("s9_a") as v:
            self.play(Write(heading), FadeIn(use_h))
            for i, frac in enumerate([0.22, 0.48, 0.78]):
                self.wait_until(v, frac)
                self.play(FadeIn(use_g[i], shift=RIGHT * 0.2))
        with self.voice("s9_b") as v:
            self.play(FadeIn(skip_h))
            for i, frac in enumerate([0.15, 0.48, 0.66]):
                self.wait_until(v, frac)
                self.play(FadeIn(skip_g[i], shift=RIGHT * 0.2))

        with self.voice("s9_c") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
            grid = VGroup(*[VGroup(*[Square(0.7, fill_color=c, fill_opacity=0.75, stroke_color=BG, stroke_width=3)
                                     for _ in range(3)]).arrange(DOWN, buff=0.06) for _, c in STATES])
            grid.arrange(RIGHT, buff=0.06).move_to(LEFT * 4.5)
            glabel = T("behavior table", 18, DIM).next_to(grid, DOWN, buff=0.3)
            self.play(FadeIn(grid, scale=0.8), FadeIn(glabel))
            self.wait_until(v, 0.25)
            self.play(grid.animate.arrange(RIGHT, buff=0.5).move_to(LEFT * 4.3),
                      Transform(glabel, T("slice by state", 18, HILITE).next_to(grid, DOWN, buff=0.3)))
            self.wait_until(v, 0.42)
            classes = VGroup(*[
                VGroup(RoundedRectangle(width=2.2, height=0.7, corner_radius=0.1, stroke_color=c, fill_color=c,
                                        fill_opacity=0.15, stroke_width=3), C(f"{n}State", 15, c, weight=BOLD))
                for n, c in STATES]).arrange(DOWN, buff=0.25).move_to(LEFT * 0.6)
            for c in classes:
                c[1].move_to(c[0])
            self.play(*[ReplacementTransform(grid[i], classes[i]) for i in range(3)], FadeOut(glabel))
            self.wait_until(v, 0.6)
            carts = cartridge_set(0.7)
            cl = VGroup(*carts.values()).arrange(DOWN, buff=0.25).move_to(RIGHT * 1.6)
            self.play(*[ReplacementTransform(classes[i], list(carts.values())[i]) for i in range(3)],
                      VGroup(*carts.values()).animate.move_to(RIGHT * 1.6))
            self.wait_until(v, 0.78)
            vm = VendingMachine(with_slot=True).scale(0.7).move_to(RIGHT * 4.6)
            vm.shift(LEFT * (vm.cart_slot.get_right()[0] - vm.get_right()[0]))
            self.play(FadeIn(vm))
            self.play(carts["HasCoin"].animate.move_to(vm.slot_center()), run_time=0.9)

        with self.voice("s9_d") as v:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
            minis = VGroup()
            for s in ("NoCoin", "HasCoin", "SoldOut"):
                m = machine_in(s, with_slot=True)
                c = Cartridge(f"{s}State", STATE_COLORS[s]).move_to(m.slot_center())
                minis.add(VGroup(m, c))
            minis.scale(0.48).arrange(RIGHT, buff=0.55).shift(UP * 0.8)
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in minis], lag_ratio=0.3), run_time=1.5)
            self.wait_until(v, 0.5)
            big = VGroup(
                MarkupText(f'Group code by <span foreground="{HILITE}">state</span>,', font_size=40, weight=BOLD),
                MarkupText(f'not by <span foreground="{DIM}">event</span>.', font_size=40, weight=BOLD),
            ).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.6)
            self.play(Write(big), run_time=1.8)
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)
        end = title_card("The State Pattern", "Context · State · ConcreteStates")
        self.play(FadeIn(end, shift=UP * 0.2), run_time=1.0)
        self.wait(2.5)
        self.play(FadeOut(end), run_time=1.0)


SCENES = ["S1Hook", "S2TrafficLight", "S3NaiveSwitch", "S4BehaviorTable", "S5Cartridges",
          "S6Anatomy", "S7DocumentWorkflow", "S8StateVsStrategy", "S9Recap"]
