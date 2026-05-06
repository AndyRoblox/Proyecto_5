import sqlite3
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard

# ─────────────────────────────────────────────
#  MathForest — paleta de colores
# ─────────────────────────────────────────────
C_VERDE       = get_color_from_hex("#16a34a")   # botones principales
C_VERDE_CLARO = get_color_from_hex("#dcfce7")   # botones secundarios / cards
C_VERDE_TEXTO = get_color_from_hex("#14532d")   # texto verde oscuro
C_AMBAR       = get_color_from_hex("#d97706")   # acento ámbar
C_FONDO       = get_color_from_hex("#f0fdf4")   # fondo crema-verde
C_BLANCO      = get_color_from_hex("#ffffff")   # cards principales

# ─────────────────────────────────────────────
#  KV: solo fondo de pantalla
# ─────────────────────────────────────────────
Builder.load_string("""
#:import get_color_from_hex kivy.utils.get_color_from_hex

<MDScreen>:
    canvas.before:
        Color:
            rgba: get_color_from_hex("#f0fdf4")
        Rectangle:
            pos: self.pos
            size: self.size
""")


# ─────────────────────────────────────────────
#  Helpers de diseño (pure Python)
# ─────────────────────────────────────────────

def titulo(texto):
    return MDLabel(
        text=texto,
        theme_text_color="Custom",
        text_color=C_VERDE_TEXTO,
        font_style="H5",
        bold=True,
        halign="center",
        size_hint_y=None,
        height=dp(48),
    )


def subtitulo(texto):
    return MDLabel(
        text=texto,
        theme_text_color="Custom",
        text_color=C_AMBAR,
        font_style="Caption",
        halign="center",
        size_hint_y=None,
        height=dp(28),
    )


def campo(hint, password=False):
    return MDTextField(
        hint_text=hint,
        password=password,
        mode="rectangle",
        size_hint_y=None,
        height=dp(52),
        line_color_focus=C_VERDE,
        hint_text_color_focus=C_AMBAR,
    )


def boton_primario(texto, callback):
    btn = MDRaisedButton(
        text=texto,
        md_bg_color=C_VERDE,
        size_hint=(1, None),
        height=dp(50),
        elevation=2,
    )
    btn.bind(on_release=callback)
    return btn


def boton_secundario(texto, callback):
    btn = MDRaisedButton(
        text=texto,
        md_bg_color=C_AMBAR,
        size_hint=(1, None),
        height=dp(50),
        elevation=2,
    )
    btn.bind(on_release=callback)
    return btn


def boton_outline(texto, callback):
    btn = MDRaisedButton(
        text=texto,
        md_bg_color=C_VERDE_CLARO,
        text_color=C_VERDE_TEXTO,
        size_hint=(1, None),
        height=dp(50),
        elevation=0,
    )
    btn.bind(on_release=callback)
    return btn


def card_contenedor():
    return MDCard(
        orientation="vertical",
        md_bg_color=C_BLANCO,
        elevation=3,
        padding=dp(24),
        spacing=dp(14),
        radius=[18, 18, 18, 18],
    )


def contenedor_pantalla():
    return MDBoxLayout(
        orientation="vertical",
        padding=[dp(24), dp(48), dp(24), dp(24)],
        spacing=dp(16),
    )


# ─────────────────────────────────────────────
#  App
# ─────────────────────────────────────────────

class mathplay(MDApp):

    def build(self):
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue     = "700"
        self.theme_cls.accent_palette  = "Amber"
        self.theme_cls.theme_style     = "Light"

        self.inicializar_db()
        self.sm = MDScreenManager()

        # ── Login ──────────────────────────────────────────
        self.login_screen = MDScreen(name="login")
        outer = contenedor_pantalla()
        outer.add_widget(titulo("🌿 MathForest"))
        outer.add_widget(subtitulo("Aprende matemáticas en el bosque"))

        card = card_contenedor()
        self.login_user = campo("Usuario")
        self.login_pass = campo("Contraseña", password=True)
        card.add_widget(self.login_user)
        card.add_widget(self.login_pass)
        card.add_widget(boton_primario("Iniciar Sesión", self.login))
        card.add_widget(boton_outline("Crear cuenta", lambda x: self.cambiar("registro")))

        outer.add_widget(card)
        self.login_screen.add_widget(outer)
        self.sm.add_widget(self.login_screen)

        # ── Registro ───────────────────────────────────────
        self.reg_screen = MDScreen(name="registro")
        outer2 = contenedor_pantalla()
        outer2.add_widget(titulo("🍃 Nueva cuenta"))
        outer2.add_widget(subtitulo("Únete al bosque matemático"))

        card2 = card_contenedor()
        self.reg_user = campo("Nuevo Usuario")
        self.reg_pass = campo("Nueva Contraseña", password=True)
        card2.add_widget(self.reg_user)
        card2.add_widget(self.reg_pass)
        card2.add_widget(boton_primario("Registrarse", self.registrar))
        card2.add_widget(boton_outline("Volver", lambda x: self.cambiar("login")))

        outer2.add_widget(card2)
        self.reg_screen.add_widget(outer2)
        self.sm.add_widget(self.reg_screen)

        # ── Menú ───────────────────────────────────────────
        self.menu_screen = MDScreen(name="menu")
        outer3 = contenedor_pantalla()
        outer3.add_widget(titulo("🦉 Hola, explorador!"))
        outer3.add_widget(subtitulo("¿Qué quieres aprender hoy?"))

        card3 = card_contenedor()
        card3.add_widget(boton_primario("Cursos", lambda x: self.cambiar("cursos")))
        card3.add_widget(boton_secundario("Mis cursos", self.ver_cursos))
        card3.add_widget(boton_outline("Cerrar sesion", lambda x: self.cambiar("login")))

        outer3.add_widget(card3)
        self.menu_screen.add_widget(outer3)
        self.sm.add_widget(self.menu_screen)

        # ── Cursos ─────────────────────────────────────────
        self.cursos_screen = MDScreen(name="cursos")
        outer4 = contenedor_pantalla()
        outer4.add_widget(titulo("🌲 Elige tu curso"))
        outer4.add_widget(subtitulo("Cada operacion es una aventura"))

        card4 = card_contenedor()
        cursos = ["Suma", "Resta", "Multiplicacion", "Division"]
        for curso in cursos:
            card4.add_widget(
                boton_primario(curso, lambda x, c=curso: self.inscribirse(c))
            )
        card4.add_widget(boton_outline("Volver", lambda x: self.cambiar("menu")))

        outer4.add_widget(card4)
        self.cursos_screen.add_widget(outer4)
        self.sm.add_widget(self.cursos_screen)

        # ── Mis cursos ─────────────────────────────────────
        self.mis_cursos_screen = MDScreen(name="mis_cursos")
        outer5 = contenedor_pantalla()
        outer5.add_widget(titulo("🌟 Mis cursos"))
        outer5.add_widget(subtitulo("Tu progreso en el bosque"))

        self.layout_mis = MDBoxLayout(
            orientation="vertical",
            spacing=dp(12),
        )
        outer5.add_widget(self.layout_mis)
        self.mis_cursos_screen.add_widget(outer5)
        self.sm.add_widget(self.mis_cursos_screen)

        return self.sm

    # ── Lógica original intacta ────────────────────────────

    def inicializar_db(self):
        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            usuario_nombre TEXT PRIMARY KEY,
            usuario_contrasena TEXT
        )""")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS cursos (
            curso_id INTEGER PRIMARY KEY AUTOINCREMENT,
            curso_nombre TEXT
        )""")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS inscripciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT,
            curso TEXT
        )""")
        conn.commit()
        conn.close()

    def cambiar(self, pantalla):
        self.sm.current = pantalla

    def registrar(self, instance):
        user     = self.reg_user.text
        password = self.reg_pass.text
        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO usuarios VALUES (?, ?)", (user, password))
            conn.commit()
            print("Usuario registrado")
        except Exception:
            print("Usuario ya existe")
        conn.close()

    def login(self, instance):
        user     = self.login_user.text
        password = self.login_pass.text
        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM usuarios WHERE usuario_nombre=? AND usuario_contrasena=?",
            (user, password),
        )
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
        cursor.execute(
            "INSERT INTO inscripciones (usuario, curso) VALUES (?, ?)",
            (self.usuario_actual, curso),
        )
        conn.commit()
        conn.close()
        print(f"Inscrito en {curso}")

    def ver_cursos(self, instance):
        self.layout_mis.clear_widgets()
        conn = sqlite3.connect("mathplay.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT curso FROM inscripciones WHERE usuario=?",
            (self.usuario_actual,),
        )
        cursos = cursor.fetchall()
        conn.close()

        for c in cursos:
            nombre = c[0]
            card = MDCard(
                orientation="vertical",
                md_bg_color=C_VERDE_CLARO,
                elevation=1,
                padding=[dp(16), dp(10), dp(16), dp(10)],
                size_hint_y=None,
                height=dp(52),
                radius=[12, 12, 12, 12],
            )
            lbl = MDLabel(
                text=nombre,
                theme_text_color="Custom",
                text_color=C_VERDE_TEXTO,
                font_style="Body1",
            )
            card.add_widget(lbl)
            self.layout_mis.add_widget(card)

        self.layout_mis.add_widget(
            boton_outline("Volver", lambda x: self.cambiar("menu"))
        )
        self.cambiar("mis_cursos")


if __name__ == "__main__":
    mathplay().run()
