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
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard

# ─────────────────────────────────────────────
#  Responsive: escala según ancho de pantalla
#  Funciona en celulares pequeños, medianos y tablets
# ─────────────────────────────────────────────
def _w():
    """Ancho actual de ventana en px."""
    return Window.width

def _rp(pct):
    """Porcentaje del ancho de pantalla."""
    return _w() * pct

def pad_h():
    """Padding horizontal responsivo."""
    w = _w()
    if w < 400:
        return dp(18)
    elif w < 700:
        return dp(28)
    else:
        return dp(60)

def pad_v():
    """Padding vertical superior responsivo."""
    h = Window.height
    if h < 600:
        return dp(24)
    elif h < 900:
        return dp(48)
    else:
        return dp(72)

def btn_height():
    h = Window.height
    return dp(44) if h < 650 else dp(52)

def field_height():
    h = Window.height
    return dp(48) if h < 650 else dp(56)

def font_titulo():
    w = _w()
    return sp(22) if w < 400 else sp(28)

def font_boton():
    w = _w()
    return sp(13) if w < 400 else sp(15)

# ─────────────────────────────────────────────
#  MathForest — paleta de colores
# ─────────────────────────────────────────────
C_VERDE       = get_color_from_hex("#16a34a")
C_VERDE_CLARO = get_color_from_hex("#dcfce7")
C_VERDE_TEXTO = get_color_from_hex("#14532d")
C_AMBAR       = get_color_from_hex("#d97706")
C_FONDO       = get_color_from_hex("#f0fdf4")
C_BLANCO      = get_color_from_hex("#ffffff")

# ─────────────────────────────────────────────
#  KV: fondo de pantalla + ScrollView base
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
    btn = MDFlatButton(
        text=texto,
        theme_text_color="Custom",
        text_color=C_BLANCO,
        size_hint=(1, None),
        height=btn_height(),
        font_size=font_boton(),
    )
    btn.bind(on_release=callback)
    return btn


def boton_secundario(texto, callback):
    btn = MDRaisedButton(
        text=texto,
        md_bg_color=C_AMBAR,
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
        md_bg_color=(0, 0, 0, 0),  # transparente
        elevation=0,  # opcional: quita sombra
        padding=dp(20),
        spacing=dp(12),
        radius=[16, 16, 16, 16],
        size_hint_y=None,
    )

def pantalla_scroll(screen):
    """
    Devuelve (scroll, inner_box).
    inner_box es donde se agregan los widgets.
    El scroll ya está añadido a screen.
    """
    scroll = MDScrollView(size_hint=(1, 1))

    inner = MDBoxLayout(
        orientation="vertical",
        size_hint_y=None,
        spacing=dp(16),
    )
    inner.bind(minimum_height=inner.setter("height"))

    scroll.add_widget(inner)
    screen.add_widget(scroll)
    return scroll, inner


def spacer(h=16):
    lbl = MDLabel(size_hint_y=None, height=dp(h))
    return lbl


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
        _, inner = pantalla_scroll(self.login_screen)
        inner.padding = [ph, pv, ph, dp(24)]

        inner.add_widget(titulo(" Mathplay"))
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
        _, inner2 = pantalla_scroll(self.reg_screen)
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

        # ── Menú ───────────────────────────────────────────
        self.menu_screen = MDScreen(name="menu")
        _, inner3 = pantalla_scroll(self.menu_screen)
        inner3.padding = [ph, pv, ph, dp(24)]

        inner3.add_widget(titulo("🦉 Mathplay"))
        inner3.add_widget(spacer(20))

        card3 = card_contenedor()
        card3.add_widget(boton_primario("Cursos", lambda x: self.cambiar("cursos")))
        card3.add_widget(boton_secundario("Mis cursos", self.ver_cursos))
        card3.add_widget(boton_outline("Cerrar sesion", lambda x: self.cambiar("login")))
        card3.bind(minimum_height=card3.setter("height"))

        inner3.add_widget(card3)
        self.sm.add_widget(self.menu_screen)

        # ── Cursos ─────────────────────────────────────────
        self.cursos_screen = MDScreen(name="cursos")
        _, inner4 = pantalla_scroll(self.cursos_screen)
        inner4.padding = [ph, pv, ph, dp(24)]

        inner4.add_widget(titulo("🌲 Elige tu curso"))
        inner4.add_widget(spacer(20))

        card4 = card_contenedor()
        cursos = ["Suma", "Resta", "Multiplicacion", "Division"]
        for curso in cursos:
            card4.add_widget(
                boton_primario(curso, lambda x, c=curso: self.inscribirse(c))
            )
        card4.add_widget(boton_outline("Volver", lambda x: self.cambiar("menu")))
        card4.bind(minimum_height=card4.setter("height"))

        inner4.add_widget(card4)
        self.sm.add_widget(self.cursos_screen)

        # ── Mis cursos ─────────────────────────────────────
        self.mis_cursos_screen = MDScreen(name="mis_cursos")
        _, self._inner_mis = pantalla_scroll(self.mis_cursos_screen)
        self._inner_mis.padding = [ph, pv, ph, dp(24)]
        self._inner_mis.add_widget(titulo("🌟 Mis cursos"))
        self._inner_mis.add_widget(spacer(20))

        self.layout_mis = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(12),
        )
        self.layout_mis.bind(minimum_height=self.layout_mis.setter("height"))
        self._inner_mis.add_widget(self.layout_mis)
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
                height=btn_height(),
                radius=[12, 12, 12, 12],
            )
            lbl = MDLabel(
                text=nombre,
                theme_text_color="Custom",
                text_color=C_VERDE_TEXTO,
                font_style="Body1",
                font_size=font_boton(),
            )
            card.add_widget(lbl)
            self.layout_mis.add_widget(card)

        self.layout_mis.add_widget(
            boton_outline("Volver", lambda x: self.cambiar("menu"))
        )
        self.cambiar("mis_cursos")


if __name__ == "__main__":
    mathplay().run()
