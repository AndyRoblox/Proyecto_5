import sqlite3
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivy.metrics import dp
from kivy.lang import Builder

# ── MathForest Design System ───────────────────────────────────────────────
# Paleta: verde bosque (#16a34a), ámbar (#d97706), crema (#f0fdf4)
# Tipografía: redondeada y amigable via font_style y size_hint
# Todos los botones: verde bosque con texto blanco y bordes redondeados
# Todos los campos: borde verde suave con hint ámbar
# Fondos: crema muy suave para pantallas, blanco para cards
KV = """
#:import get_color_from_hex kivy.utils.get_color_from_hex

<MDScreen>:
    canvas.before:
        Color:
            rgba: get_color_from_hex("#f0fdf4")
        Rectangle:
            pos: self.pos
            size: self.size

<ForestCard@MDCard>:
    elevation: 3
    radius: [18, 18, 18, 18]
    md_bg_color: get_color_from_hex("#ffffff")
    padding: dp(24)
    spacing: dp(16)

<ForestTextField@MDTextField>:
    mode: "rectangle"
    line_color_focus: get_color_from_hex("#16a34a")
    hint_text_color_focus: get_color_from_hex("#d97706")
    text_color_focus: get_color_from_hex("#14532d")
    radius: [10, 10, 10, 10]
    font_size: "15sp"

<ForestButton@MDRaisedButton>:
    md_bg_color: get_color_from_hex("#16a34a")
    text_color: get_color_from_hex("#ffffff")
    elevation: 2
    radius: [12, 12, 12, 12]
    font_size: "15sp"
    size_hint_y: None
    height: dp(48)

<ForestSecondaryButton@MDRaisedButton>:
    md_bg_color: get_color_from_hex("#d97706")
    text_color: get_color_from_hex("#ffffff")
    elevation: 2
    radius: [12, 12, 12, 12]
    font_size: "15sp"
    size_hint_y: None
    height: dp(48)

<ForestOutlineButton@MDRaisedButton>:
    md_bg_color: get_color_from_hex("#dcfce7")
    text_color: get_color_from_hex("#15803d")
    elevation: 0
    radius: [12, 12, 12, 12]
    font_size: "15sp"
    size_hint_y: None
    height: dp(48)

<ForestLabel@MDLabel>:
    theme_text_color: "Custom"
    text_color: get_color_from_hex("#14532d")
    font_size: "15sp"

<ForestTitle@MDLabel>:
    theme_text_color: "Custom"
    text_color: get_color_from_hex("#14532d")
    font_size: "26sp"
    bold: True
    halign: "center"
    size_hint_y: None
    height: dp(40)

<ForestSubtitle@MDLabel>:
    theme_text_color: "Custom"
    text_color: get_color_from_hex("#d97706")
    font_size: "13sp"
    halign: "center"
    size_hint_y: None
    height: dp(24)
"""

Builder.load_string(KV)
# ──────────────────────────────────────────────────────────────────────────


class mathplay(MDApp):

    # ── Tema global KivyMD ────────────────────────────────────────────────
    def on_start(self):
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue = "700"
        self.theme_cls.accent_palette = "Amber"
        self.theme_cls.accent_hue = "700"
        self.theme_cls.theme_style = "Light"

    def build(self):
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue = "700"
        self.theme_cls.accent_palette = "Amber"
        self.theme_cls.theme_style = "Light"

        self.inicializar_db()

        self.sm = MDScreenManager()

        # ── Pantalla: Login ────────────────────────────────────────────────
        self.login_screen = MDScreen(name="login")

        outer_login = MDBoxLayout(
            orientation="vertical",
            padding=[dp(28), dp(60), dp(28), dp(40)],
            spacing=dp(20),
        )

        # Encabezado decorativo
        outer_login.add_widget(Builder.load_string(
            "ForestTitle:\n    text: '🌿 MathForest'"
        ))
        outer_login.add_widget(Builder.load_string(
            "ForestSubtitle:\n    text: 'Aprende matemáticas en el bosque'"
        ))

        # Card contenedora
        card_login = Builder.load_string("ForestCard:\n    orientation: 'vertical'")
        card_login.orientation = "vertical"
        card_login.spacing = dp(14)

        self.login_user = Builder.load_string(
            "ForestTextField:\n    hint_text: 'Usuario'"
        )
        self.login_pass = Builder.load_string(
            "ForestTextField:\n    hint_text: 'Contraseña'\n    password: True"
        )

        card_login.add_widget(self.login_user)
        card_login.add_widget(self.login_pass)
        card_login.add_widget(Builder.load_string(
            "ForestButton:\n    text: 'Iniciar Sesión'"
        ))
        card_login.children[0].bind(on_release=self.login)

        card_login.add_widget(Builder.load_string(
            "ForestOutlineButton:\n    text: 'Crear cuenta'"
        ))
        card_login.children[0].bind(
            on_release=lambda x: self.cambiar("registro")
        )

        outer_login.add_widget(card_login)
        self.login_screen.add_widget(outer_login)
        self.sm.add_widget(self.login_screen)

        # ── Pantalla: Registro ─────────────────────────────────────────────
        self.reg_screen = MDScreen(name="registro")

        outer_reg = MDBoxLayout(
            orientation="vertical",
            padding=[dp(28), dp(60), dp(28), dp(40)],
            spacing=dp(20),
        )
        outer_reg.add_widget(Builder.load_string(
            "ForestTitle:\n    text: '🍃 Nueva cuenta'"
        ))
        outer_reg.add_widget(Builder.load_string(
            "ForestSubtitle:\n    text: 'Únete al bosque matemático'"
        ))

        card_reg = Builder.load_string("ForestCard:\n    orientation: 'vertical'")
        card_reg.orientation = "vertical"
        card_reg.spacing = dp(14)

        self.reg_user = Builder.load_string(
            "ForestTextField:\n    hint_text: 'Nuevo Usuario'"
        )
        self.reg_pass = Builder.load_string(
            "ForestTextField:\n    hint_text: 'Nueva Contraseña'\n    password: True"
        )

        card_reg.add_widget(self.reg_user)
        card_reg.add_widget(self.reg_pass)
        card_reg.add_widget(Builder.load_string(
            "ForestButton:\n    text: 'Registrarse'"
        ))
        card_reg.children[0].bind(on_release=self.registrar)

        card_reg.add_widget(Builder.load_string(
            "ForestOutlineButton:\n    text: 'Volver'"
        ))
        card_reg.children[0].bind(
            on_release=lambda x: self.cambiar("login")
        )

        outer_reg.add_widget(card_reg)
        self.reg_screen.add_widget(outer_reg)
        self.sm.add_widget(self.reg_screen)

        # ── Pantalla: Menú ─────────────────────────────────────────────────
        self.menu_screen = MDScreen(name="menu")

        outer_menu = MDBoxLayout(
            orientation="vertical",
            padding=[dp(28), dp(60), dp(28), dp(40)],
            spacing=dp(20),
        )
        outer_menu.add_widget(Builder.load_string(
            "ForestTitle:\n    text: '🦉 ¡Hola, explorador!'"
        ))
        outer_menu.add_widget(Builder.load_string(
            "ForestSubtitle:\n    text: '¿Qué quieres aprender hoy?'"
        ))

        card_menu = Builder.load_string("ForestCard:\n    orientation: 'vertical'")
        card_menu.orientation = "vertical"
        card_menu.spacing = dp(14)

        btn_cursos = Builder.load_string(
            "ForestButton:\n    text: '📚 Cursos'"
        )
        btn_cursos.bind(on_release=lambda x: self.cambiar("cursos"))

        btn_mis = Builder.load_string(
            "ForestSecondaryButton:\n    text: '🌟 Mis cursos'"
        )
        btn_mis.bind(on_release=self.ver_cursos)

        btn_salir = Builder.load_string(
            "ForestOutlineButton:\n    text: 'Cerrar sesión'"
        )
        btn_salir.bind(on_release=lambda x: self.cambiar("login"))

        card_menu.add_widget(btn_cursos)
        card_menu.add_widget(btn_mis)
        card_menu.add_widget(btn_salir)

        outer_menu.add_widget(card_menu)
        self.menu_screen.add_widget(outer_menu)
        self.sm.add_widget(self.menu_screen)

        # ── Pantalla: Cursos ───────────────────────────────────────────────
        self.cursos_screen = MDScreen(name="cursos")

        outer_cursos = MDBoxLayout(
            orientation="vertical",
            padding=[dp(28), dp(50), dp(28), dp(40)],
            spacing=dp(20),
        )
        outer_cursos.add_widget(Builder.load_string(
            "ForestTitle:\n    text: '🌲 Elige tu curso'"
        ))
        outer_cursos.add_widget(Builder.load_string(
            "ForestSubtitle:\n    text: 'Cada operación es una aventura'"
        ))

        card_cursos = Builder.load_string("ForestCard:\n    orientation: 'vertical'")
        card_cursos.orientation = "vertical"
        card_cursos.spacing = dp(14)

        iconos = {"Suma": "➕", "Resta": "➖", "Multiplicación": "✖️", "División": "➗"}
        cursos = ["Suma", "Resta", "Multiplicación", "División"]

        for curso in cursos:
            icono = iconos.get(curso, "📖")
            btn = Builder.load_string(
                f"ForestButton:\n    text: '{icono}  {curso}'"
            )
            btn.bind(on_release=lambda x, c=curso: self.inscribirse(c))
            card_cursos.add_widget(btn)

        btn_volver_cursos = Builder.load_string(
            "ForestOutlineButton:\n    text: 'Volver'"
        )
        btn_volver_cursos.bind(on_release=lambda x: self.cambiar("menu"))
        card_cursos.add_widget(btn_volver_cursos)

        outer_cursos.add_widget(card_cursos)
        self.cursos_screen.add_widget(outer_cursos)
        self.sm.add_widget(self.cursos_screen)

        # ── Pantalla: Mis Cursos ───────────────────────────────────────────
        self.mis_cursos_screen = MDScreen(name="mis_cursos")

        outer_mis = MDBoxLayout(
            orientation="vertical",
            padding=[dp(28), dp(50), dp(28), dp(40)],
            spacing=dp(20),
        )
        outer_mis.add_widget(Builder.load_string(
            "ForestTitle:\n    text: '🌟 Mis cursos'"
        ))
        outer_mis.add_widget(Builder.load_string(
            "ForestSubtitle:\n    text: 'Tu progreso en el bosque'"
        ))

        self.layout_mis = MDBoxLayout(
            orientation="vertical",
            spacing=dp(14),
        )

        outer_mis.add_widget(self.layout_mis)
        self.mis_cursos_screen.add_widget(outer_mis)
        self.sm.add_widget(self.mis_cursos_screen)

        return self.sm

    # ── Lógica sin modificar ───────────────────────────────────────────────

    def inicializar_db(self):
        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            usuario_nombre TEXT PRIMARY KEY,
            usuario_contrasena TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS cursos (
            curso_id INTEGER PRIMARY KEY AUTOINCREMENT,
            curso_nombre TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS inscripciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT,
            curso TEXT
        )
        """)

        conn.commit()
        conn.close()

    def cambiar(self, pantalla):
        self.sm.current = pantalla

    def registrar(self, instance):
        user = self.reg_user.text
        password = self.reg_pass.text

        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO usuarios VALUES (?, ?)", (user, password))
            conn.commit()
            print("Usuario registrado")
        except:
            print("Usuario ya existe")

        conn.close()

    def login(self, instance):
        user = self.login_user.text
        password = self.login_pass.text

        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM usuarios WHERE usuario_nombre=? AND usuario_contrasena=?", (user, password))
        resultado = cursor.fetchone()

        conn.close()

        if resultado:
            self.usuario_actual = user
            print("Login correcto")
            self.cambiar("menu")
        else:
            print("Datos incorrectos")

    def inscribirse(self, curso):
        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()

        cursor.execute("INSERT INTO inscripciones (usuario, curso) VALUES (?, ?)", (self.usuario_actual, curso))
        conn.commit()
        conn.close()

        print(f"Inscrito en {curso}")

    def ver_cursos(self, instance):
        self.layout_mis.clear_widgets()

        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()

        cursor.execute("SELECT curso FROM inscripciones WHERE usuario=?", (self.usuario_actual,))
        cursos = cursor.fetchall()

        conn.close()

        iconos = {"Suma": "➕", "Resta": "➖", "Multiplicación": "✖️", "División": "➗"}

        for c in cursos:
            nombre = c[0]
            icono = iconos.get(nombre, "📖")
            card = MDCard(
                elevation=2,
                radius=[12, 12, 12, 12],
                padding=[dp(16), dp(12), dp(16), dp(12)],
                size_hint_y=None,
                height=dp(52),
                md_bg_color=(0.94, 1.0, 0.96, 1),
            )
            lbl = MDLabel(
                text=f"{icono}  {nombre}",
                theme_text_color="Custom",
                text_color=(0.08, 0.33, 0.18, 1),
                font_size="15sp",
            )
            card.add_widget(lbl)
            self.layout_mis.add_widget(card)

        btn_volver = Builder.load_string(
            "ForestOutlineButton:\n    text: 'Volver'"
        )
        btn_volver.bind(on_release=lambda x: self.cambiar("menu"))
        self.layout_mis.add_widget(btn_volver)

        self.cambiar("mis_cursos")


if __name__ == "__main__":
    mathplay().run()