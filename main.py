import ast
import json
import math
import operator
import os
import random

import flet as ft

DIR = os.getenv("FLET_APP_STORAGE_DATA") or os.path.join(os.path.expanduser("~"), ".math_friend")
FILE = os.path.join(DIR, "data.json")
DEFAULT = {"dark": True, "total": 0, "correct": 0, "streak": 0, "best": 0}


def load():
    d = dict(DEFAULT)
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        for k, v in DEFAULT.items():
            if k in raw and type(raw[k]) is type(v):
                d[k] = raw[k]
    except Exception:
        pass
    return d


def save(d):
    try:
        os.makedirs(DIR, exist_ok=True)
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
    except Exception:
        pass


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
       ast.USub: operator.neg, ast.UAdd: operator.pos}


def ev(n):
    if isinstance(n, ast.Expression):
        return ev(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
        return n.value
    if isinstance(n, ast.BinOp) and type(n.op) in OPS:
        a, b = ev(n.left), ev(n.right)
        if isinstance(n.op, ast.Pow) and abs(b) > 100:
            raise ValueError("katta daraja")
        return OPS[type(n.op)](a, b)
    if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
        return OPS[type(n.op)](ev(n.operand))
    raise ValueError("xato")


def calc(s):
    s = s.replace("×", "*").replace("÷", "/").replace("^", "**")
    return ev(ast.parse(s, mode="eval"))


def fmt(x):
    if isinstance(x, float):
        if x.is_integer() and abs(x) < 1e15:
            return int(x)
        return round(x, 10)
    return x


FORMULAS = [
    ("Qisqa ko'paytirish formulalari", [
        "(a + b)² = a² + 2ab + b²",
        "(a − b)² = a² − 2ab + b²",
        "a² − b² = (a − b)(a + b)",
        "(a + b)³ = a³ + 3a²b + 3ab² + b³",
        "(a − b)³ = a³ − 3a²b + 3ab² − b³",
        "a³ + b³ = (a + b)(a² − ab + b²)",
        "a³ − b³ = (a − b)(a² + ab + b²)",
    ]),
    ("Tez hisoblash usullari", [
        "5 ga ko'paytirish: 10 ga ko'paytirib, 2 ga bo'ling (48×5 = 480÷2 = 240).",
        "9 ga ko'paytirish: 10 ga ko'paytirib, sonning o'zini ayiring (7×9 = 70−7 = 63).",
        "11 ga ko'paytirish (ikki xonali ab): a, (a+b), b → 23×11 = 2 (2+3) 3 = 253.",
        "25 ga ko'paytirish: 100 ga ko'paytirib, 4 ga bo'ling (36×25 = 3600÷4 = 900).",
        "5 bilan tugaydigan son kvadrati: n5² = n(n+1) va 25 (35² = 3·4 | 25 = 1225).",
        "99 ga ko'paytirish: 100 ga ko'paytirib, sonni ayiring.",
    ]),
    ("Bo'linish belgilari", [
        "2: oxirgi raqam juft.  5: oxirgi raqam 0 yoki 5.",
        "3: raqamlar yig'indisi 3 ga bo'linadi.  9: yig'indi 9 ga bo'linadi.",
        "4: oxirgi ikki raqam 4 ga bo'linadi.  8: oxirgi uch raqam 8 ga bo'linadi.",
        "6: son 2 ga ham, 3 ga ham bo'linadi.",
        "10: oxirgi raqam 0.  11: toq va juft o'rindagi raqamlar yig'indisi farqi 11 ga bo'linadi.",
    ]),
    ("Foiz va proporsiya", [
        "a ning p% i = a · p / 100",
        "Foizga o'zgarish = (yangi − eski) / eski · 100%",
        "Proporsiya: a/b = c/d  ⇒  a·d = b·c",
    ]),
    ("Tenglamalar va progressiyalar", [
        "Kvadrat tenglama ax² + bx + c = 0:  D = b² − 4ac",
        "x₁,₂ = (−b ± √D) / (2a)",
        "Arifmetik progressiya: aₙ = a₁ + (n−1)d;  Sₙ = (a₁ + aₙ)·n / 2",
        "Geometrik progressiya: bₙ = b₁·qⁿ⁻¹;  Sₙ = b₁(qⁿ − 1)/(q − 1)",
    ]),
    ("Geometriya", [
        "Kvadrat: S = a²,  P = 4a",
        "To'g'ri to'rtburchak: S = a·b,  P = 2(a + b)",
        "Uchburchak: S = a·h / 2",
        "Doira: S = πr²,  uzunlik = 2πr",
        "To'g'ri burchakli uchburchak: a² + b² = c²",
        "Kub hajmi: V = a³;  Parallelepiped: V = a·b·c",
    ]),
]


def main(page: ft.Page):
    data = load()
    page.title = "Math Friend"
    page.padding = 0
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO, use_material3=True)
    page.theme_mode = ft.ThemeMode.DARK if data["dark"] else ft.ThemeMode.LIGHT
    body = ft.Container(expand=True, padding=ft.padding.symmetric(horizontal=16, vertical=12))

    def snack(msg):
        page.open(ft.SnackBar(ft.Text(msg)))

    def card(content):
        return ft.Container(content=content, padding=16, border_radius=14,
                            border=ft.border.all(1, ft.Colors.OUTLINE_VARIANT))

    def row_text(left, right):
        return ft.Container(
            padding=ft.padding.symmetric(vertical=10, horizontal=4),
            border=ft.border.only(bottom=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)),
            content=ft.Row([ft.Text(left, size=16), ft.Text(right, size=16, weight=ft.FontWeight.W_600)],
                           alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

    # ---------- Bosh sahifa ----------
    def home_view():
        acc = round(100 * data["correct"] / data["total"]) if data["total"] else 0

        def stat(title, val):
            return ft.Container(expand=True, content=card(ft.Column(
                [ft.Text(title, size=12, color=ft.Colors.OUTLINE),
                 ft.Text(str(val), size=24, weight=ft.FontWeight.W_700)], spacing=4)))

        def go(i):
            return lambda e: nav(i)

        def action(icon, label, i):
            return ft.FilledTonalButton(label, icon=icon, on_click=go(i), height=48, expand=True)

        return ft.Column([
            ft.Text("Math Friend", size=28, weight=ft.FontWeight.W_700),
            ft.Text("Matematikani yodlash uchun ishchi vosita", color=ft.Colors.OUTLINE),
            ft.Row([stat("Javoblar", data["total"]), stat("Aniqlik", f"{acc}%"),
                    stat("Eng uzun seriya", data["best"])], spacing=8),
            ft.Row([action(ft.Icons.GRID_ON, "Jadvallar", 1)]),
            ft.Row([action(ft.Icons.FUNCTIONS, "Formulalar", 2)]),
            ft.Row([action(ft.Icons.QUIZ_OUTLINED, "Mashq boshlash", 3)]),
            ft.Row([action(ft.Icons.CALCULATE_OUTLINED, "Kalkulator", 4)]),
        ], spacing=12, scroll=ft.ScrollMode.AUTO)

    # ---------- Jadvallar ----------
    def karra_tab():
        lst = ft.ListView(expand=True, spacing=0)
        tf = ft.TextField(label="Son (1–100)", value="7", keyboard_type=ft.KeyboardType.NUMBER,
                          border_radius=12, height=56)

        def render(e=None):
            try:
                n = int(tf.value.strip())
                if not 1 <= n <= 100:
                    raise ValueError
            except Exception:
                tf.error_text = "1 dan 100 gacha butun son kiriting"
                lst.controls = []
                page.update()
                return
            tf.error_text = None
            lst.controls = [row_text(f"{n} × {k}", str(n * k)) for k in range(1, 21)]
            page.update()

        tf.on_change = render
        lst.controls = [row_text(f"7 × {k}", str(7 * k)) for k in range(1, 21)]
        return ft.Column([tf, lst], expand=True, spacing=8)

    def power_tab(p):
        lst = ft.ListView(expand=True, spacing=0)
        tf = ft.TextField(label="Qidirish (son)", keyboard_type=ft.KeyboardType.NUMBER,
                          border_radius=12, height=56)

        def render(e=None):
            q = (tf.value or "").strip()
            if q and (not q.isdigit() or not 1 <= int(q) <= 100):
                tf.error_text = "1 dan 100 gacha son kiriting"
                lst.controls = []
                page.update()
                return
            tf.error_text = None
            nums = [int(q)] if q else range(1, 101)
            lst.controls = [row_text(f"{n}{'²' if p == 2 else '³'}", f"{n ** p:,}".replace(",", " ")) for n in nums]
            page.update()

        tf.on_change = render
        lst.controls = [row_text(f"{n}{'²' if p == 2 else '³'}", f"{n ** p:,}".replace(",", " ")) for n in range(1, 101)]
        return ft.Column([tf, lst], expand=True, spacing=8)

    def tables_view():
        return ft.Tabs(selected_index=0, expand=True, tabs=[
            ft.Tab(text="Karra", content=karra_tab()),
            ft.Tab(text="Kvadrat", content=power_tab(2)),
            ft.Tab(text="Kub", content=power_tab(3)),
        ])

    # ---------- Formulalar ----------
    def formulas_view():
        tiles = [ft.ExpansionTile(
            title=ft.Text(t, weight=ft.FontWeight.W_600),
            controls=[ft.ListTile(title=ft.Text(l, selectable=True)) for l in lines])
            for t, lines in FORMULAS]
        return ft.Column([ft.Text("Formulalar", size=24, weight=ft.FontWeight.W_700),
                          ft.ListView(tiles, expand=True)], expand=True)

    # ---------- Mashq ----------
    def quiz_view():
        st = {"mode": "karra", "ans": 0, "answered": False}
        q = ft.Text("", size=34, weight=ft.FontWeight.W_700, text_align=ft.TextAlign.CENTER)
        tf = ft.TextField(label="Javob", keyboard_type=ft.KeyboardType.NUMBER, border_radius=12, autofocus=False)
        fb = ft.Text("", size=16)
        sc = ft.Text("")
        btn = ft.FilledButton("Tekshirish", height=48, expand=True)

        def score():
            sc.value = f"Seriya: {data['streak']}   Eng yaxshi: {data['best']}   To'g'ri: {data['correct']}/{data['total']}"

        def new_q():
            m = st["mode"]
            if m == "karra":
                a, b = random.randint(1, 100), random.randint(2, 10)
                q.value, st["ans"] = f"{a} × {b}", a * b
            elif m == "kvadrat":
                a = random.randint(1, 100)
                q.value, st["ans"] = f"{a}²", a * a
            else:
                a = random.randint(1, 100)
                q.value, st["ans"] = f"{a}³", a ** 3
            tf.value, tf.error_text, fb.value = "", None, ""
            st["answered"] = False
            btn.text = "Tekshirish"
            score()

        def on_btn(e):
            if st["answered"]:
                new_q()
                page.update()
                return
            try:
                v = int((tf.value or "").strip())
            except Exception:
                tf.error_text = "Butun son kiriting"
                page.update()
                return
            tf.error_text = None
            data["total"] += 1
            if v == st["ans"]:
                data["correct"] += 1
                data["streak"] += 1
                data["best"] = max(data["best"], data["streak"])
                fb.value, fb.color = "To'g'ri", ft.Colors.GREEN
            else:
                data["streak"] = 0
                fb.value, fb.color = f"Noto'g'ri. Javob: {st['ans']}", ft.Colors.RED
            save(data)
            st["answered"] = True
            btn.text = "Keyingi savol"
            score()
            page.update()

        def on_mode(e):
            st["mode"] = e.control.value
            new_q()
            page.update()

        btn.on_click = on_btn
        tf.on_submit = on_btn
        dd = ft.Dropdown(value="karra", border_radius=12, on_change=on_mode, options=[
            ft.dropdown.Option("karra", "Karra jadvali"),
            ft.dropdown.Option("kvadrat", "Kvadratga oshirish"),
            ft.dropdown.Option("kub", "Kubga oshirish")])
        new_q()
        return ft.Column([
            ft.Text("Mashq", size=24, weight=ft.FontWeight.W_700), dd,
            card(ft.Column([q], horizontal_alignment=ft.CrossAxisAlignment.CENTER)),
            tf, ft.Row([btn]), fb, sc], spacing=12, scroll=ft.ScrollMode.AUTO)

    # ---------- Kalkulator ----------
    def calc_view():
        ex = {"s": ""}
        disp = ft.Text("", size=20, color=ft.Colors.OUTLINE, text_align=ft.TextAlign.RIGHT)
        res = ft.Text("0", size=40, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.RIGHT)

        def press(e):
            k = e.control.data
            try:
                if k == "C":
                    ex["s"], res.value = "", "0"
                elif k == "⌫":
                    ex["s"] = ex["s"][:-1]
                elif k == "=":
                    if ex["s"]:
                        r = fmt(calc(ex["s"]))
                        ex["s"], res.value = str(r), str(r)
                elif k == "x²":
                    ex["s"] += "^2"
                elif k == "√":
                    v = calc(ex["s"])
                    if v < 0:
                        raise ValueError
                    r = fmt(math.sqrt(v))
                    ex["s"], res.value = str(r), str(r)
                else:
                    ex["s"] += k
            except ZeroDivisionError:
                res.value = "0 ga bo'lib bo'lmaydi"
            except Exception:
                res.value = "Xato ifoda"
            disp.value = ex["s"]
            page.update()

        keys = [["C", "(", ")", "÷"], ["7", "8", "9", "×"], ["4", "5", "6", "-"],
                ["1", "2", "3", "+"], ["0", ".", "⌫", "="], ["x²", "√", "^", "%"]]
        rows = []
        for r in keys:
            cs = []
            for k in r:
                cls = ft.FilledButton if k == "=" else ft.FilledTonalButton
                cs.append(cls(k, data=k, on_click=press, expand=True, height=54))
            rows.append(ft.Row(cs, spacing=8))
        return ft.Column([card(ft.Column([disp, res], horizontal_alignment=ft.CrossAxisAlignment.END)),
                          *rows], spacing=8, scroll=ft.ScrollMode.AUTO)

    # ---------- Sozlamalar ----------
    def settings(e=None):
        def theme(ev):
            data["dark"] = ev.control.value
            page.theme_mode = ft.ThemeMode.DARK if data["dark"] else ft.ThemeMode.LIGHT
            save(data)
            page.update()

        def close(ev=None):
            page.close(dlg)

        def do_export(ev):
            close()
            box = ft.TextField(value=json.dumps(data, ensure_ascii=False), multiline=True, read_only=True)

            def cp(x):
                page.set_clipboard(box.value)
                snack("Nusxalandi")

            d2 = ft.AlertDialog(title=ft.Text("Eksport"), content=box, actions=[
                ft.TextButton("Nusxalash", on_click=cp),
                ft.TextButton("Yopish", on_click=lambda x: page.close(d2))])
            page.open(d2)

        def do_import(ev):
            close()
            box = ft.TextField(label="JSON ni shu yerga joylang", multiline=True)

            def ok(x):
                try:
                    raw = json.loads(box.value)
                    if not isinstance(raw, dict):
                        raise ValueError
                    for k, v in DEFAULT.items():
                        if k in raw and type(raw[k]) is type(v):
                            data[k] = raw[k]
                    save(data)
                    page.theme_mode = ft.ThemeMode.DARK if data["dark"] else ft.ThemeMode.LIGHT
                    page.close(d3)
                    show(page.navigation_bar.selected_index)
                    snack("Import qilindi")
                except Exception:
                    box.error_text = "Noto'g'ri JSON"
                    page.update()

            d3 = ft.AlertDialog(title=ft.Text("Import"), content=box, actions=[
                ft.TextButton("Import", on_click=ok),
                ft.TextButton("Bekor qilish", on_click=lambda x: page.close(d3))])
            page.open(d3)

        def do_reset(ev):
            close()

            def yes(x):
                for k, v in DEFAULT.items():
                    if k != "dark":
                        data[k] = v
                save(data)
                page.close(d4)
                show(page.navigation_bar.selected_index)
                snack("Statistika tozalandi")

            d4 = ft.AlertDialog(title=ft.Text("Statistikani tozalash?"),
                                content=ft.Text("Barcha natijalar o'chadi."), actions=[
                ft.TextButton("Ha, tozalash", on_click=yes),
                ft.TextButton("Yo'q", on_click=lambda x: page.close(d4))])
            page.open(d4)

        dlg = ft.AlertDialog(title=ft.Text("Sozlamalar"), content=ft.Column([
            ft.Switch(label="Qorong'i rejim", value=data["dark"], on_change=theme),
            ft.TextButton("Ma'lumotni eksport qilish", icon=ft.Icons.UPLOAD, on_click=do_export),
            ft.TextButton("Ma'lumotni import qilish", icon=ft.Icons.DOWNLOAD, on_click=do_import),
            ft.TextButton("Statistikani tozalash", icon=ft.Icons.DELETE_OUTLINE, on_click=do_reset),
        ], tight=True), actions=[ft.TextButton("Yopish", on_click=close)])
        page.open(dlg)

    views = [home_view, tables_view, formulas_view, quiz_view, calc_view]

    def show(i):
        body.content = views[i]()
        page.update()

    def nav(i):
        page.navigation_bar.selected_index = i
        show(i)

    page.appbar = ft.AppBar(title=ft.Text("Math Friend", weight=ft.FontWeight.W_600), center_title=False,
                            actions=[ft.IconButton(ft.Icons.SETTINGS_OUTLINED, on_click=settings)])
    page.navigation_bar = ft.NavigationBar(
        selected_index=0, on_change=lambda e: show(e.control.selected_index),
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED, selected_icon=ft.Icons.HOME, label="Bosh"),
            ft.NavigationBarDestination(icon=ft.Icons.GRID_ON, label="Jadval"),
            ft.NavigationBarDestination(icon=ft.Icons.FUNCTIONS, label="Formula"),
            ft.NavigationBarDestination(icon=ft.Icons.QUIZ_OUTLINED, selected_icon=ft.Icons.QUIZ, label="Mashq"),
            ft.NavigationBarDestination(icon=ft.Icons.CALCULATE_OUTLINED, selected_icon=ft.Icons.CALCULATE, label="Hisob"),
        ])
    page.add(ft.SafeArea(body, expand=True))
    show(0)


ft.app(target=main)
