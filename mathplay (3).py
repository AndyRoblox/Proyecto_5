import sqlite3
from kivy.lang import Builder
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex
from kivy.core.window import Window
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard

# ─────────────────────────────────────────────
#  Responsive
# ─────────────────────────────────────────────
def pad_h():
    w = Window.width
    if w < 400:   return dp(18)
    elif w < 700: return dp(28)
    else:         return dp(60)

def pad_v():
    h = Window.height
    if h < 600:   return dp(24)
    elif h < 900: return dp(56)
    else:         return dp(80)

def btn_height():
    return dp(44) if Window.height < 650 else dp(52)

def field_height():
    return dp(48) if Window.height < 650 else dp(56)

def font_titulo():
    return sp(22) if Window.width < 400 else sp(28)

def font_boton():
    return sp(13) if Window.width < 400 else sp(15)

# ─────────────────────────────────────────────
#  MathForest — paleta
# ─────────────────────────────────────────────
C_VERDE       = get_color_from_hex("#16a34a")
C_VERDE_CLARO = get_color_from_hex("#dcfce7")
C_VERDE_TEXTO = get_color_from_hex("#14532d")
C_AMBAR       = get_color_from_hex("#d97706")
C_BLANCO      = get_color_from_hex("#ffffff")

# ─────────────────────────────────────────────
#  KV: fondo + scrollview sin barra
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

<MDScrollView>:
    bar_width: 0
    do_scroll_x: False
""")

# ─────────────────────────────────────────────
#  Helpers de diseño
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
        height=dp(52),
        font_size=font_titulo(),
    )

def campo(hint, password=False):
    return MDTextField(
        hint_text=hint,
        password=password,
        mode="rectangle",
        size_hint_y=None,
        height=field_height(),
        line_color_focus=C_VERDE,
        hint_text_color_focus=C_AMBAR,
        font_size=font_boton(),
    )

def boton_primario(texto, callback):
    btn = MDRaisedButton(
        text=texto,
        md_bg_color=C_VERDE,
        size_hint=(1, None),
        height=btn_height(),
        elevation=2,
        font_size=font_boton(),
    )
    btn.bind(on_release=callback)
    return btn

def boton_outline(texto, callback):
    btn = MDRaisedButton(
        text=texto,
        md_bg_color=C_VERDE_CLARO,
        text_color=C_VERDE_TEXTO,
        size_hint=(1, None),
        height=btn_height(),
        elevation=0,
        font_size=font_boton(),
    )
    btn.bind(on_release=callback)
    return btn

def card_contenedor():
    return MDCard(
        orientation="vertical",
        md_bg_color=C_BLANCO,
        elevation=3,
        padding=dp(20),
        spacing=dp(12),
        radius=[16, 16, 16, 16],
        size_hint_y=None,
    )

def pantalla_scroll(screen):
    scroll = MDScrollView(size_hint=(1, 1))
    inner = MDBoxLayout(
        orientation="vertical",
        size_hint_y=None,
        spacing=dp(16),
    )
    inner.bind(minimum_height=inner.setter("height"))
    scroll.add_widget(inner)
    screen.add_widget(scroll)
    return inner

def spacer(h=16):
    return MDLabel(size_hint_y=None, height=dp(h))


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

        ph = pad_h()
        pv = pad_v()

        # ── Login ──────────────────────────────────────────
        self.login_screen = MDScreen(name="login")
        inner = pantalla_scroll(self.login_screen)
        inner.padding = [ph, pv, ph, dp(24)]

        inner.add_widget(titulo("🌿 Mathplay"))
        inner.add_widget(spacer(20))

        card = card_contenedor()
        self.login_user = campo("Usuario")
        self.login_pass = campo("Contraseña", password=True)
        card.add_widget(self.login_user)
        card.add_widget(spacer(4))
        card.add_widget(self.login_pass)
        card.add_widget(spacer(4))
        card.add_widget(boton_primario("Iniciar Sesión", self.login))
        card.add_widget(boton_outline("Crear cuenta", lambda x: self.cambiar("registro")))
        card.bind(minimum_height=card.setter("height"))

        inner.add_widget(card)
        self.sm.add_widget(self.login_screen)

        # ── Registro ───────────────────────────────────────
        self.reg_screen = MDScreen(name="registro")
        inner2 = pantalla_scroll(self.reg_screen)
        inner2.padding = [ph, pv, ph, dp(24)]

        inner2.add_widget(titulo("🍃 Nueva cuenta"))
        inner2.add_widget(spacer(20))

        card2 = card_contenedor()
        self.reg_user = campo("Nuevo Usuario")
        self.reg_pass = campo("Nueva Contraseña", password=True)
        card2.add_widget(self.reg_user)
        card2.add_widget(spacer(4))
        card2.add_widget(self.reg_pass)
        card2.add_widget(spacer(4))
        card2.add_widget(boton_primario("Registrarse", self.registrar))
        card2.add_widget(boton_outline("Volver", lambda x: self.cambiar("login")))
        card2.bind(minimum_height=card2.setter("height"))

        inner2.add_widget(card2)
        self.sm.add_widget(self.reg_screen)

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
        else:
            print("Datos incorrectos")


if __name__ == "__main__":
    mathplay().run()
