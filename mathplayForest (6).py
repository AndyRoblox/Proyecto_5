# mathplayForest.py  — archivo unico, sin dependencias externas
# Logica base + capa visual MathForest en un solo archivo.
# Disenio: ambiente de bosque animado, sin bordes en botones,
#           particulas de hojas, buho animado, sonidos PCM.

import math
import random
import random as rd
import struct
import wave
import io
import os
import tempfile
import sqlite3
from datetime import datetime

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import (
    Color, Ellipse, Rectangle, RoundedRectangle, Triangle, Line
)
from kivy.lang import Builder
from kivy.metrics import dp, sp
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard

from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.pagesizes import letter

# ══════════════════════════════════════════════════════════════════════════════
#  PALETA  MathForest
# ══════════════════════════════════════════════════════════════════════════════
C_VERDE        = get_color_from_hex("#16a34a")
C_VERDE_CLARO  = get_color_from_hex("#DAEFE1")
C_VERDE_TEXTO  = get_color_from_hex("#14532d")
C_AMBAR        = get_color_from_hex("#F0A820")
C_NARANJA      = get_color_from_hex("#E08020")
C_BLANCO       = get_color_from_hex("#ffffff")

CF_BOSQUE  = get_color_from_hex("#2E7D32")
CF_MENTA   = get_color_from_hex("#6CC17A")
CF_CAFE    = get_color_from_hex("#D2691E")
CF_SOL     = get_color_from_hex("#F5C842")
CF_PALIDO  = get_color_from_hex("#E8F5E9")
CF_LIMA    = get_color_from_hex("#9CCC65")
CF_TIERRA  = get_color_from_hex("#795548")
CF_CIELO   = get_color_from_hex("#C8E6C9")

# ══════════════════════════════════════════════════════════════════════════════
#  KV — sin bordes en botones, colores bosque
# ══════════════════════════════════════════════════════════════════════════════
Builder.load_string("""
#:import get_color_from_hex kivy.utils.get_color_from_hex

<MDScreen>:
    canvas.before:
        Color:
            rgba: 0, 0, 0, 0

<MDScrollView>:
    bar_width: 0
    do_scroll_x: False
    canvas.before:
        Color:
            rgba: 0, 0, 0, 0

<MDTextField>:
    line_color_normal: get_color_from_hex("#6CC17A")
    line_color_focus: get_color_from_hex("#2E7D32")
    hint_text_color_normal: get_color_from_hex("#6CC17A")
    hint_text_color_focus: get_color_from_hex("#2E7D32")
    text_color_normal: get_color_from_hex("#14532d")
    text_color_focus: get_color_from_hex("#14532d")
    fill_color_normal: get_color_from_hex("#F1FAF3")
    fill_color_focus: get_color_from_hex("#E8F5E9")
    radius: [12, 12, 0, 0]
""")

# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS DE LAYOUT
# ══════════════════════════════════════════════════════════════════════════════
def _sonido_texto(self):
    snd = self._sfx.get('click')
    if snd:
        snd.pitch = 1.2
        snd.play()

def _w():
    return Window.width

def pad_h():
    w = _w()
    if w < 400:   return dp(18)
    elif w < 700: return dp(28)
    else:         return dp(60)

def pad_v():
    h = Window.height
    if h < 600:   return dp(24)
    elif h < 900: return dp(48)
    else:         return dp(72)

def btn_height():   return dp(44) if Window.height < 650 else dp(52)
def field_height(): return dp(48) if Window.height < 650 else dp(56)
def font_titulo():  return sp(22) if _w() < 400 else sp(28)
def font_boton():   return sp(13) if _w() < 400 else sp(15)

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
        mode="fill",
        size_hint_y=None,
        height=field_height(),
        font_size=font_boton(),
    )

def card_contenedor():
    c = MDCard(
        orientation="vertical",
        md_bg_color=(0, 0, 0, 0),
        elevation=0,
        shadow_softness=0,
        padding=dp(20),
        spacing=dp(12),
        radius=[16, 16, 16, 16],
        size_hint_y=None,
    )
    c.bind(minimum_height=c.setter("height"))
    return c

def pantalla_scroll(screen):
    scroll = MDScrollView(size_hint=(1, 1))
    inner  = MDBoxLayout(
        orientation="vertical",
        size_hint_y=None,
        spacing=dp(16),
        md_bg_color=(0, 0, 0, 0),
    )
    inner.bind(minimum_height=inner.setter("height"))
    scroll.add_widget(inner)
    screen.add_widget(scroll)
    return scroll, inner

def spacer(h=16):
    return MDLabel(size_hint_y=None, height=dp(h))

def label_texto(texto, alto=None, halign="center"):
    lbl = MDLabel(
        text=texto,
        halign=halign,
        valign="top",
        text_size=(Window.width - dp(40), None),
        size_hint_y=None,
        theme_text_color="Custom",
        text_color=C_VERDE_TEXTO,
        font_size=sp(14),
    )
    if alto:
        lbl.height = dp(alto)
    else:
        lbl.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1] + dp(16)))
    return lbl

def forest_btn(texto, bg, fg, callback, height=None):
    """
    Boton de bosque: MDCard sin elevation visible, sin bordes,
    esquinas redondeadas, ripple effect.
    """
    h = height or btn_height()
    card = MDCard(
        orientation="vertical",
        md_bg_color=(*bg[:3], 1),
        elevation=0,               # sin sombra/borde
        shadow_softness=0,
        radius=[14, 14, 14, 14],
        size_hint=(1, None),
        height=h,
        ripple_behavior=True,
    )
    card.add_widget(MDLabel(
        text=texto,
        theme_text_color="Custom",
        text_color=(*fg[:3], 1),
        halign="center",
        bold=True,
        font_size=sp(15),
        size_hint=(1, 1),
    ))
    card.bind(on_release=callback)
    return card

def badge_etapa(nivel):
    """Devuelve un MDCard pequenio con la etapa y color correspondiente."""
    etapa = _etapa_texto_global(nivel)
    colores = {
        "Principiante": (CF_MENTA, C_VERDE_TEXTO),
        "Veterano":     (CF_SOL,   C_VERDE_TEXTO),
        "Experto":      (CF_BOSQUE, C_BLANCO),
    }
    bg, fg = colores.get(etapa, (CF_MENTA, C_VERDE_TEXTO))
    card = MDCard(
        orientation="vertical",
        md_bg_color=(*bg[:3], 1),
        elevation=0, shadow_softness=0,
        radius=[8, 8, 8, 8],
        size_hint=(None, None),
        size=(dp(110), dp(26)),
    )
    card.add_widget(MDLabel(
        text=etapa,
        theme_text_color="Custom",
        text_color=(*fg[:3], 1),
        halign="center",
        font_size=sp(11),
        bold=True,
        size_hint=(1, 1),
    ))
    return card

def _etapa_texto_global(nivel):
    if nivel <= 5:  return "Principiante"
    elif nivel <= 10: return "Veterano"
    else: return "Experto"

# ══════════════════════════════════════════════════════════════════════════════
#  GENERADORES DE PREGUNTAS
# ══════════════════════════════════════════════════════════════════════════════
def generar_preguntas_suma(nivel):
    preguntas = []
    for _ in range(10):
        if nivel <= 5:    n1 = rd.randint(1, 9+nivel);       n2 = rd.randint(0, 9+nivel)
        elif nivel <= 10: n1 = rd.randint(10, 25+nivel*2);   n2 = rd.randint(5, 20+nivel*2)
        else:             n1 = rd.randint(50, 100+nivel*5);  n2 = rd.randint(20, 80+nivel*5)
        resp = n1 + n2
        dist = _distractores(resp, 2, max(5, resp//5))
        preguntas.append((f"{n1} + {n2}", resp, _mezclar(resp, dist)))
    return preguntas

def generar_preguntas_resta(nivel):
    preguntas = []
    for _ in range(10):
        if nivel <= 5:    n1 = rd.randint(nivel, 10+nivel);       n2 = rd.randint(0, n1)
        elif nivel <= 10: n1 = rd.randint(20, 50+nivel*2);        n2 = rd.randint(5, n1)
        else:             n1 = rd.randint(100, 200+nivel*5);      n2 = rd.randint(10, n1)
        resp = n1 - n2
        dist = _distractores(resp, 2, max(5, resp//5+2))
        preguntas.append((f"{n1} - {n2}", resp, _mezclar(resp, dist)))
    return preguntas

def generar_preguntas_multiplicacion(nivel):
    preguntas = []
    for _ in range(10):
        if nivel <= 5:    n1 = rd.randint(1, 4+nivel);  n2 = rd.randint(1, 4+nivel)
        elif nivel <= 10: n1 = rd.randint(2, 10);       n2 = rd.randint(2, 10)
        else:             n1 = rd.randint(3, 15);       n2 = rd.randint(3, 15)
        resp = n1 * n2
        dist = _distractores(resp, 2, max(5, resp//4+2))
        preguntas.append((f"{n1} x {n2}", resp, _mezclar(resp, dist)))
    return preguntas

def generar_preguntas_division(nivel):
    preguntas = []
    for _ in range(10):
        if nivel <= 5:    div = rd.randint(1, 4+nivel);  coc = rd.randint(1, 5+nivel)
        elif nivel <= 10: div = rd.randint(2, 10);       coc = rd.randint(2, 12)
        else:             div = rd.randint(3, 15);       coc = rd.randint(3, 20)
        dvd = div * coc
        dist = _distractores(coc, 2, max(3, coc//2+2))
        preguntas.append((f"{dvd} / {div}", coc, _mezclar(coc, dist)))
    return preguntas

def _distractores(correcta, cantidad, rango=5):
    vistos = {correcta}
    res = []
    intentos = 0
    while len(res) < cantidad and intentos < 200:
        c = correcta + rd.randint(-rango, rango)
        if c not in vistos and c >= 0:
            vistos.add(c)
            res.append(c)
        intentos += 1
    extra = 1
    while len(res) < cantidad:
        c = correcta + extra
        if c not in vistos:
            res.append(c)
            vistos.add(c)
        extra += 1
    return res

def _mezclar(correcta, dist):
    ops = [correcta] + dist
    rd.shuffle(ops)
    return ops

GENERADORES = {
    "Suma":           generar_preguntas_suma,
    "Resta":          generar_preguntas_resta,
    "Multiplicacion": generar_preguntas_multiplicacion,
    "Division":       generar_preguntas_division,
}
CURSOS_LISTA = ["Suma", "Resta", "Multiplicacion", "Division"]

# ══════════════════════════════════════════════════════════════════════════════
#  INTRODUCCIONES
# ══════════════════════════════════════════════════════════════════════════════
INTRODUCCIONES = {
    "Suma": {
        1:  "La suma junta cantidades.\nEmpieza por la derecha.\nSi el resultado >= 10, llevas 1.\n\nEj: 27+15\n  7+5=12 -> escribe 2, lleva 1\n  2+1+1=4  ->  42",
        6:  "Suma veterano: numeros mas grandes.\n38+47\n  8+7=15 -> escribe 5, lleva 1\n  3+4+1=8  ->  85",
        11: "Suma experto: numeros sobre 100.\n156+278\n  6+8=14->4,lleva 1\n  5+7+1=13->3,lleva 1\n  1+2+1=4  ->  434",
    },
    "Resta": {
        1:  "La resta quita cantidades.\nSi el digito de arriba es menor, pide prestado.\n\nEj: 32-17\n  2<7, pides->12-7=5\n  3-1-1=1  ->  15",
        6:  "Resta veterano.\n73-46\n  3<6->13-6=7\n  7-1-4=2  ->  27",
        11: "Resta experto: multiples prestamos.\n504-267\n  14-7=7, 9-6=3, 4-2=2  ->  237",
    },
    "Multiplicacion": {
        1:  "3x4 = 3+3+3+3 = 12\nTablas del 1 al 5.",
        6:  "Multiplicacion veterano: tablas del 1 al 10.\n23x4 = 92",
        11: "Multiplicacion experto: tablas hasta 15.\n13x12 = 130+26 = 156",
    },
    "Division": {
        1:  "12/3=4  (12 en 3 grupos = 4 cada uno)\nDivisiones exactas. Niveles 1-5.",
        6:  "Division veterano: dividendos mas grandes.\n96/8=12",
        11: "Division experto: dividendos de 3 digitos.\n312/12=26",
    },
}

# ══════════════════════════════════════════════════════════════════════════════
#  SONIDOS PCM (sin archivos externos)
# ══════════════════════════════════════════════════════════════════════════════
NOTE = {
    'C4': 261.63, 'E4': 329.63, 'G4': 392.00,
    'A4': 440.00, 'B4': 493.88, 'C5': 523.25, 'F4': 349.23,
}

def _gen_pcm(freqs, dur=0.18, rate=22050, fade=0.03):
    n  = int(rate * dur)
    fn = int(rate * fade)
    buf = []
    for i in range(n):
        s = sum(a * math.sin(2 * math.pi * f * i / rate) for f, a in freqs)
        env = 1.0
        if i < fn:       env = i / fn
        elif i > n - fn: env = (n - i) / fn
        buf.append(struct.pack('<h', int(max(-32767, min(32767, s * 32767 * env)))))
    bio = io.BytesIO()
    with wave.open(bio, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(b''.join(buf))
    return bio.getvalue()

def _save_wav(data, name):
    p = os.path.join(tempfile.gettempdir(), name)
    with open(p, 'wb') as f:
        f.write(data)
    return p

def _make_sounds():
    s = {}
    s['correct'] = SoundLoader.load(_save_wav(
        _gen_pcm([(NOTE['C5'], 0.5), (NOTE['E4'], 0.35), (NOTE['G4'], 0.25)], 0.35),
        'mf_c.wav'))
    s['wrong'] = SoundLoader.load(_save_wav(
        _gen_pcm([(NOTE['A4'], 0.6), (NOTE['F4'], 0.4)], 0.28),
        'mf_w.wav'))
    seg = [_gen_pcm([(f, 0.7)], d) for f, d in [
        (NOTE['C4'], 0.1), (NOTE['E4'], 0.1), (NOTE['G4'], 0.1), (NOTE['C5'], 0.3)]]
    s['level'] = SoundLoader.load(_save_wav(b''.join(seg), 'mf_l.wav'))
    s['click'] = SoundLoader.load(_save_wav(
        _gen_pcm([(NOTE['G4'], 0.5), (NOTE['B4'], 0.3)], 0.15),
        'mf_k.wav'))
    return s

# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Fondo de Bosque Animado
# ══════════════════════════════════════════════════════════════════════════════
class BosqueWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._t = 0
        self.bind(size=self._draw, pos=self._draw)
        Clock.schedule_interval(self._tick, 1 / 30)

    def _tick(self, dt):
        self._t += dt
        self._draw()

    def _draw(self, *_):
        self.canvas.clear()
        w, h = self.size
        if w < 50 or h < 50:
            return
        x0, y0 = self.pos
        t = self._t
        max_th = min(h * 0.28, dp(160))

        with self.canvas:
            # Fondo bosque oscuro elegante
            Color(0.93, 0.96, 0.93, 1)
            Rectangle(pos=(x0, y0), size=(w, h))

            # ── Nubes oscilantes ─────────────────────────────────────────
            nr = min(w * 0.055, 34)
            Color(1, 1, 1, 0.88)
            for i, (cfx, cfy) in enumerate([(0.12, 0.88), (0.46, 0.92), (0.78, 0.87)]):
                cx = x0 + w * cfx + math.sin(t * 0.4 + i) * 5
                cy = y0 + h * cfy
                Ellipse(pos=(cx - nr, cy - nr * 0.6), size=(nr * 2, nr * 1.2))
                Ellipse(pos=(cx - nr * 1.3, cy - nr * 0.4), size=(nr * 1.8, nr * 0.9))
                Ellipse(pos=(cx + nr * 0.4, cy - nr * 0.45), size=(nr * 1.2, nr * 0.85))

            # ── Colinas traseras ─────────────────────────────────────────
            Color(0.55, 0.82, 0.55, 0.45)
            for i in range(14):
                fx1 = i / 14
                fx2 = (i + 1) / 14
                fy1 = 0.54 + 0.07 * math.sin(fx1 * math.pi * 3 + t * 0.25)
                fy2 = 0.54 + 0.07 * math.sin(fx2 * math.pi * 3 + t * 0.25)
                Triangle(points=[
                    x0 + w * fx1, y0 + h * fy1,
                    x0 + w * fx2, y0 + h * fy2,
                    x0 + w * fx1, y0 + h * 0.30,
                ])

            # ── Suelo ─────────────────────────────────────────────────────
            Color(*CF_BOSQUE[:3], 0.92)
            Rectangle(pos=(x0, y0), size=(w, h * 0.21))
            Color(*CF_MENTA[:3], 0.60)
            Rectangle(pos=(x0, y0 + h * 0.19), size=(w, h * 0.04))

            # ── Árboles ───────────────────────────────────────────────────
            tree_data = [
                (0.04, 0.88), (0.13, 1.0), (0.24, 0.82),
                (0.69, 0.93), (0.79, 1.0), (0.88, 0.86), (0.96, 0.91),
            ]
            for i, (fx, sf) in enumerate(tree_data):
                tx = x0 + w * fx
                ty = y0 + h * 0.18
                th = max_th * sf
                tw = th * 0.58
                sw = math.sin(t * 0.6 + i * 1.1) * 1.5

                # Tronco
                Color(*CF_TIERRA[:3], 1)
                tw_ = max(tw * 0.14, dp(5))
                Rectangle(pos=(tx - tw_ / 2 + sw, ty), size=(tw_, th * 0.24))

                # Copa (3 capas para profundidad)
                Color(0.14, 0.50, 0.16, 0.92)
                Triangle(points=[
                    tx + sw,        ty + th,
                    tx - tw/2 + sw, ty + th * 0.30,
                    tx + tw/2 + sw, ty + th * 0.30,
                ])
                Color(0.20, 0.64, 0.22, 0.85)
                Triangle(points=[
                    tx + sw,            ty + th * 0.86,
                    tx - tw * 0.40 + sw, ty + th * 0.44,
                    tx + tw * 0.40 + sw, ty + th * 0.44,
                ])
                Color(0.30, 0.74, 0.28, 0.78)
                Triangle(points=[
                    tx + sw,            ty + th * 0.70,
                    tx - tw * 0.32 + sw, ty + th * 0.54,
                    tx + tw * 0.32 + sw, ty + th * 0.54,
                ])

            # ── Flores ───────────────────────────────────────────────────
            for i, (fx, col) in enumerate([
                (0.09, CF_SOL), (0.35, CF_MENTA), (0.57, CF_SOL), (0.84, CF_LIMA),
            ]):
                bx = x0 + w * fx + math.sin(t * 0.8 + i) * 2
                Color(*col[:3], 0.95)
                Ellipse(pos=(bx - dp(5), y0 + h * 0.21 - dp(5)), size=(dp(10), dp(10)))

# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Buho animado (mascota)
# ══════════════════════════════════════════════════════════════════════════════
class BuhoWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._t     = 0
        self._blink = 0
        self.size_hint = (None, None)
        self.size      = (dp(90), dp(100))
        Clock.schedule_interval(self._tick, 1 / 30)

    def _tick(self, dt):
        self._t    += dt
        self._blink = max(0, self._blink - dt * 8)
        if random.random() < 0.008:
            self._blink = 1
        self._draw()

    def _draw(self):
        self.canvas.clear()
        cx  = self.x + self.width / 2
        cy  = self.y + self.height / 2
        r   = min(self.width, self.height) / 2.2
        bob = math.sin(self._t * 1.8) * 3

        with self.canvas:
            # Cuerpo
            Color(*CF_CAFE[:3], 1)
            Ellipse(pos=(cx - r, cy - r * 1.1 + bob), size=(r * 2, r * 2.1))
            # Pecho
            Color(0.95, 0.82, 0.55, 1)
            Ellipse(pos=(cx - r * 0.55, cy - r * 0.8 + bob), size=(r * 1.1, r * 1.2))
            # Alas
            Color(0.55, 0.27, 0.07, 1)
            Triangle(points=[
                cx - r,        cy + bob,
                cx - r * 1.6,  cy - r * 0.5 + bob,
                cx - r * 0.2,  cy - r * 0.5 + bob,
            ])
            Triangle(points=[
                cx + r,        cy + bob,
                cx + r * 1.6,  cy - r * 0.5 + bob,
                cx + r * 0.2,  cy - r * 0.5 + bob,
            ])
            # Ojos
            ey = cy + r * 0.35 + bob
            er = r * 0.28
            Color(1, 1, 1, 1)
            Ellipse(pos=(cx - r * 0.5 - er, ey - er), size=(er * 2, er * 2))
            Ellipse(pos=(cx + r * 0.5 - er, ey - er), size=(er * 2, er * 2))
            # Pupilas con parpadeo
            bh = max(0.05, 1 - self._blink)
            Color(0.1, 0.1, 0.1, 1)
            ph = er * 1.3 * bh
            Ellipse(pos=(cx - r * 0.5 - er * 0.55, ey - ph / 2), size=(er * 1.1, ph))
            Ellipse(pos=(cx + r * 0.5 - er * 0.55, ey - ph / 2), size=(er * 1.1, ph))
            # Pico
            Color(*CF_SOL[:3], 1)
            Triangle(points=[
                cx,             cy + bob,
                cx - r * 0.18,  cy + r * 0.1 + bob,
                cx + r * 0.18,  cy + r * 0.1 + bob,
            ])
            # Birrete
            Color(0.1, 0.1, 0.3, 1)
            Rectangle(pos=(cx - r * 0.85, cy + r * 0.75 + bob), size=(r * 1.7, r * 0.18))
            Rectangle(pos=(cx - r * 0.45, cy + r * 0.75 + bob), size=(r * 0.9, r * 0.55))
            # Borla
            Color(*CF_SOL[:3], 1)
            Ellipse(pos=(cx + r * 0.4, cy + r * 1.25 + bob), size=(r * 0.2, r * 0.2))

# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Particulas de hojas flotantes
# ══════════════════════════════════════════════════════════════════════════════
class _Hoja:
    def __init__(self, w, h):
        self.reset(w, h)

    def reset(self, w, h):
        self.x       = random.uniform(0, w)
        self.y       = random.uniform(h * 0.3, h)
        self.vx      = random.uniform(-18, 18)
        self.vy      = random.uniform(-30, -10)
        self.size    = random.uniform(6, 13)
        self.alpha   = random.uniform(0.4, 0.85)
        self.color   = random.choice([CF_MENTA, CF_LIMA, CF_SOL, CF_BOSQUE])
        self.life    = 0
        self.max_life = random.uniform(3, 7)

class HojasWidget(Widget):
    def __init__(self, n=18, **kw):
        super().__init__(**kw)
        self._hojas = []
        Clock.schedule_once(lambda dt: self._init(n), 0.5)
        Clock.schedule_interval(self._update, 1 / 30)

    def _init(self, n):
        w, h = self.size
        for _ in range(n):
            p = _Hoja(w, h)
            p.life = random.uniform(0, p.max_life)
            self._hojas.append(p)

    def _update(self, dt):
        if not self._hojas:
            return
        w, h = self.size
        x0, y0 = self.pos
        for p in self._hojas:
            p.life += dt
            if p.life > p.max_life:
                p.reset(w, h)
                continue
            p.x  += p.vx * dt
            p.y  += p.vy * dt
            p.vy += 15 * dt
            p.vx *= 0.995
        self.canvas.clear()
        with self.canvas:
            for p in self._hojas:
                r = p.size / 2
                Color(*p.color[:3], p.alpha * (1 - p.life / p.max_life))
                Ellipse(pos=(x0 + p.x - r, y0 + p.y - r), size=(p.size * 1.6, p.size))

# ══════════════════════════════════════════════════════════════════════════════
#  FEEDBACK FLOTANTE
# ══════════════════════════════════════════════════════════════════════════════
def mostrar_feedback(parent, correcto: bool):
    lbl = MDLabel(
        text="Correcto!" if correcto else "Intenta de nuevo",
        theme_text_color="Custom",
        text_color=CF_BOSQUE if correcto else CF_CAFE,
        bold=True,
        font_size=sp(20),
        halign="center",
        size_hint=(None, None),
        size=(Window.width * 0.8, dp(60)),
        pos=(Window.width * 0.1, Window.height * 0.6),
        opacity=0,
    )
    parent.add_widget(lbl)
    anim = (
        Animation(opacity=1, duration=0.18)
        + Animation(opacity=1, duration=0.70)
        + Animation(opacity=0, y=lbl.y + dp(60), duration=0.35)
    )
    anim.bind(on_complete=lambda *_: parent.remove_widget(lbl))
    anim.start(lbl)

# ══════════════════════════════════════════════════════════════════════════════
#  APP  MathForest
# ══════════════════════════════════════════════════════════════════════════════
class MathForestApp(MDApp):

    usuario_actual = ""
    curso_actual   = ""
    nivel_actual   = 1
    _preguntas     = []
    _indice        = 0
    _correctas     = 0
    _errores       = []

    # ── build ────────────────────────────────────────────────────────────────
    def build(self):
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue     = "800"
        self.theme_cls.accent_palette  = "Amber"
        self.theme_cls.theme_style     = "Light"

        self._sfx = _make_sounds()
        self.inicializar_db()

        self.sm = MDScreenManager()
        self._construir_login()
        self._construir_registro()
        self._construir_menu()
        self._construir_cursos()
        self._construir_mis_cursos()
        self._construir_pantalla_curso()

        # Overlay global para feedback flotante
        self._overlay = FloatLayout(size=Window.size)
        self._overlay.size_hint = (None, None)
        Window.bind(on_resize=self._on_resize)

        Clock.schedule_once(self._decorar_todas, 0.2)
        return self.sm

    def _on_resize(self, win, w, h):
        self._overlay.size = (w, h)

    # ── Fondos ───────────────────────────────────────────────────────────────
    def _decorar_todas(self, *_):
        for screen in self.sm.screens:
            self._agregar_bosque(screen, con_buho=(screen.name == "login"))

    def _agregar_bosque(self, screen, con_buho=False):
        w, h = Window.width, Window.height
        bosque = BosqueWidget(size=(w, h), pos=(0, 0))
        bosque.size_hint = (None, None)
        screen.bind(
            size=lambda s, v: (setattr(bosque, 'size', v), setattr(bosque, 'pos', s.pos)),
        )
        screen.add_widget(bosque, index=len(screen.children))

        hojas = HojasWidget(n=16, size=(w, h), pos=(0, 0))
        hojas.size_hint = (None, None)
        screen.add_widget(hojas, index=len(screen.children))

        if con_buho:
            buho = BuhoWidget()
            buho.pos = (w * 0.72, h * 0.78)
            screen.add_widget(buho)

    def _play(self, key):
        snd = self._sfx.get(key)
        if snd:
            snd.stop()
            snd.play()

    # ── Pantalla: Login ──────────────────────────────────────────────────────
    def _construir_login(self):
        screen = MDScreen(name="login")
        _, inner = pantalla_scroll(screen)
        inner.padding = [pad_h(), pad_v(), pad_h(), dp(24)]

        inner.add_widget(spacer(100))

        # Titulo
        t = titulo("MathForest")
        inner.add_widget(t)

        sub = MDLabel(
            text="Aprende matematicas en el bosque",
            halign="center",
            theme_text_color="Custom",
            text_color=(*CF_MENTA[:3], 1),
            font_size=sp(13),
            size_hint_y=None,
            height=dp(28),
        )
        inner.add_widget(sub)
        inner.add_widget(spacer(20))

        card = card_contenedor()
        self.login_user = campo("Usuario")
        self.login_pass = campo("Contrasena", password=True)
        card.add_widget(self.login_user)
        card.add_widget(spacer(4))
        card.add_widget(self.login_pass)
        card.add_widget(spacer(12))
        card.add_widget(forest_btn("Iniciar Sesion", CF_BOSQUE, C_BLANCO, self.login))
        card.add_widget(spacer(6))
        card.add_widget(forest_btn("Crear cuenta", CF_MENTA, C_VERDE_TEXTO,
                                   lambda x: self.cambiar("registro")))
        inner.add_widget(card)
        self.sm.add_widget(screen)

    # ── Pantalla: Registro ───────────────────────────────────────────────────
    def _construir_registro(self):
        screen = MDScreen(name="registro")
        _, inner = pantalla_scroll(screen)
        inner.padding = [pad_h(), pad_v(), pad_h(), dp(24)]

        inner.add_widget(titulo("Nueva Cuenta"))
        inner.add_widget(spacer(16))

        card = card_contenedor()
        self.reg_user = campo("Nuevo Usuario")
        self.reg_pass = campo("Nueva Contrasena", password=True)
        card.add_widget(self.reg_user)
        card.add_widget(spacer(4))
        card.add_widget(self.reg_pass)
        card.add_widget(spacer(12))
        card.add_widget(forest_btn("Registrarse", CF_BOSQUE, C_BLANCO, self.registrar))
        card.add_widget(spacer(6))
        card.add_widget(forest_btn("Volver", CF_TIERRA, C_BLANCO,
                                   lambda x: self.cambiar("login")))
        inner.add_widget(card)
        self.sm.add_widget(screen)

    # ── Pantalla: Menu ───────────────────────────────────────────────────────
    def _construir_menu(self):
        screen = MDScreen(name="menu")
        _, inner = pantalla_scroll(screen)
        inner.padding = [pad_h(), pad_v(), pad_h(), dp(24)]

        inner.add_widget(titulo("MathForest"))
        inner.add_widget(spacer(20))

        card = card_contenedor()
        card.add_widget(forest_btn("Cursos", CF_BOSQUE, C_BLANCO,
                                   lambda x: self.cambiar("cursos")))
        card.add_widget(spacer(8))
        card.add_widget(forest_btn("Mis Cursos", CF_SOL, C_VERDE_TEXTO,
                                   self.abrir_mis_cursos))
        card.add_widget(spacer(8))
        card.add_widget(forest_btn("Cerrar Sesion", CF_CAFE, C_BLANCO,
                                   lambda x: self.cambiar("login")))
        inner.add_widget(card)
        self.sm.add_widget(screen)

    # ── Pantalla: Cursos disponibles ─────────────────────────────────────────
    def _construir_cursos(self):
        screen = MDScreen(name="cursos")
        _, inner = pantalla_scroll(screen)
        inner.padding = [pad_h(), pad_v(), pad_h(), dp(24)]

        inner.add_widget(titulo("Elige tu Curso"))
        inner.add_widget(spacer(20))

        card = card_contenedor()
        datos = [
            ("Suma",           "Suma",           CF_BOSQUE, C_BLANCO),
            ("Resta",          "Resta",           CF_MENTA,  C_VERDE_TEXTO),
            ("Multiplicacion", "Multiplicacion", CF_SOL,    C_VERDE_TEXTO),
            ("Division",       "Division",        CF_CAFE,   C_BLANCO),
        ]
        for curso, label, bg, fg in datos:
            card.add_widget(forest_btn(label, bg, fg,
                                       lambda x, c=curso: self.inscribirse(c)))
            card.add_widget(spacer(8))
        card.add_widget(forest_btn("Volver", CF_TIERRA, C_BLANCO,
                                   lambda x: self.cambiar("menu")))
        inner.add_widget(card)
        self.sm.add_widget(screen)

    # ── Pantalla: Mis Cursos ─────────────────────────────────────────────────
    def _construir_mis_cursos(self):
        screen = MDScreen(name="mis_cursos")
        _, self._inner_mis = pantalla_scroll(screen)
        self._inner_mis.padding = [pad_h(), pad_v(), pad_h(), dp(24)]
        self._inner_mis.add_widget(titulo("Mis Cursos"))
        self._inner_mis.add_widget(spacer(20))
        self._layout_mis = MDBoxLayout(orientation="vertical",
                                       size_hint_y=None, spacing=dp(10))
        self._layout_mis.bind(minimum_height=self._layout_mis.setter("height"))
        self._inner_mis.add_widget(self._layout_mis)
        self.sm.add_widget(screen)

    # ── Pantalla: Pregunta / Resultado ───────────────────────────────────────
    def _construir_pantalla_curso(self):
        screen = MDScreen(name="pantalla_curso")
        _, self._inner_curso = pantalla_scroll(screen)
        self._inner_curso.padding = [pad_h(), dp(16), pad_h(), dp(24)]
        self._layout_curso = MDBoxLayout(orientation="vertical",
                                         size_hint_y=None, spacing=dp(10))
        self._layout_curso.bind(minimum_height=self._layout_curso.setter("height"))
        self._inner_curso.add_widget(self._layout_curso)
        self.sm.add_widget(screen)

    # ── DB ───────────────────────────────────────────────────────────────────
    def inicializar_db(self):
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS usuarios "
                    "(usuario_nombre TEXT PRIMARY KEY, usuario_contrasena TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS inscripciones "
                    "(id INTEGER PRIMARY KEY AUTOINCREMENT, usuario TEXT, curso TEXT, "
                    "UNIQUE(usuario,curso))")
        cur.execute("CREATE TABLE IF NOT EXISTS progreso "
                    "(id INTEGER PRIMARY KEY AUTOINCREMENT, usuario TEXT, curso TEXT, "
                    "nivel INTEGER, intento INTEGER, calificacion INTEGER, "
                    "estrellas INTEGER, aprobado INTEGER, fecha TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS nivel_actual "
                    "(usuario TEXT, curso TEXT, nivel INTEGER DEFAULT 1, "
                    "PRIMARY KEY(usuario,curso))")
        conn.commit()
        conn.close()

    def registrar(self, *a):
        user = self.reg_user.text.strip()
        pwd  = self.reg_pass.text.strip()
        if not user or not pwd:
            return
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        try:
            cur.execute("INSERT INTO usuarios VALUES (?,?)", (user, pwd))
            conn.commit()
            self.cambiar("login")
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()

    def login(self, *a):
        user = self.login_user.text.strip()
        pwd  = self.login_pass.text.strip()
        if not user or not pwd:
            return
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute("SELECT * FROM usuarios WHERE usuario_nombre=? AND usuario_contrasena=?",
                    (user, pwd))
        res = cur.fetchone()
        conn.close()
        if res:
            self.usuario_actual = user
            self.cambiar("menu")

    def inscribirse(self, curso):
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        try:
            cur.execute("INSERT INTO inscripciones (usuario,curso) VALUES (?,?)",
                        (self.usuario_actual, curso))
            cur.execute("INSERT OR IGNORE INTO nivel_actual (usuario,curso,nivel) VALUES (?,?,1)",
                        (self.usuario_actual, curso))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()

    def abrir_mis_cursos(self, *a):
        self._layout_mis.clear_widgets()
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute("SELECT curso FROM inscripciones WHERE usuario=?",
                    (self.usuario_actual,))
        cursos = cur.fetchall()
        conn.close()

        if not cursos:
            self._layout_mis.add_widget(
                label_texto("No estas inscrito en ningun curso aun.", 60))
        else:
            colores_c = [
                (CF_BOSQUE, C_BLANCO),
                (CF_MENTA,  C_VERDE_TEXTO),
                (CF_SOL,    C_VERDE_TEXTO),
                (CF_CAFE,   C_BLANCO),
            ]
            iconos = {"Suma": "Suma", "Resta": "Resta",
                      "Multiplicacion": "Multiplicacion", "Division": "Division"}
            for i, (nombre,) in enumerate(cursos):
                nivel = self._obtener_nivel(nombre)
                etapa = self._etapa_texto(nivel)
                bg, fg = colores_c[i % len(colores_c)]
                self._layout_mis.add_widget(forest_btn(
                    f"{nombre}  |  Nivel {nivel}/15  [{etapa}]",
                    bg, fg,
                    lambda x, c=nombre: self.entrar_curso(c)))
                self._layout_mis.add_widget(spacer(6))

        self._layout_mis.add_widget(spacer(10))
        self._layout_mis.add_widget(forest_btn(
            "Volver", CF_TIERRA, C_BLANCO, lambda x: self.cambiar("menu")))
        self.cambiar("mis_cursos")

    def _obtener_nivel(self, curso):
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute("SELECT nivel FROM nivel_actual WHERE usuario=? AND curso=?",
                    (self.usuario_actual, curso))
        row = cur.fetchone()
        conn.close()
        if row:
            return row[0]
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute("INSERT OR IGNORE INTO nivel_actual (usuario,curso,nivel) VALUES (?,?,1)",
                    (self.usuario_actual, curso))
        conn.commit()
        conn.close()
        return 1

    def _etapa_texto(self, nivel):
        if nivel <= 5:  return "Principiante"
        elif nivel <= 10: return "Veterano"
        else: return "Experto"

    def entrar_curso(self, curso):
        self.curso_actual  = curso
        self.nivel_actual  = self._obtener_nivel(curso)
        self._mostrar_intro_si_corresponde()

    def _mostrar_intro_si_corresponde(self):
        if self.nivel_actual in (1, 6, 11):
            self._mostrar_intro()
        else:
            self._iniciar_nivel()

    def _mostrar_intro(self):
        lc = self._layout_curso
        lc.clear_widgets()
        texto = INTRODUCCIONES.get(self.curso_actual, {}).get(self.nivel_actual, "")

        # Encabezado de curso
        lc.add_widget(forest_btn(
            f"Curso: {self.curso_actual}",
            CF_BOSQUE, C_BLANCO, lambda x: None, dp(44)))
        lc.add_widget(spacer(12))

        # Tarjeta de introduccion
        intro_card = MDCard(
            orientation="vertical",
            md_bg_color=(*CF_PALIDO[:3], 1),
            elevation=0,
            radius=[16, 16, 16, 16],
            padding=dp(16),
            size_hint=(1, None),
        )
        intro_card.bind(minimum_height=intro_card.setter("height"))
        intro_card.add_widget(label_texto(texto))
        lc.add_widget(intro_card)
        lc.add_widget(spacer(14))

        lc.add_widget(forest_btn(
            f"Comenzar Nivel {self.nivel_actual}",
            CF_SOL, C_VERDE_TEXTO,
            lambda x: self._iniciar_nivel()))
        lc.add_widget(spacer(6))
        lc.add_widget(forest_btn(
            "Volver", CF_TIERRA, C_BLANCO,
            lambda x: self.cambiar("mis_cursos")))
        self.cambiar("pantalla_curso")
        Clock.schedule_once(lambda dt: self._sonido_texto(), 0.1)

    def _iniciar_nivel(self):
        self._preguntas = GENERADORES[self.curso_actual](self.nivel_actual)
        self._indice    = 0
        self._correctas = 0
        self._errores   = []
        self._mostrar_pregunta()

    # ── Pregunta ─────────────────────────────────────────────────────────────
    def _mostrar_pregunta(self):
        lc = self._layout_curso
        lc.clear_widgets()
        texto, correcta, opciones = self._preguntas[self._indice]
        etapa = self._etapa_texto(self.nivel_actual)

        # ── Frame blanco principal (contiene todo el contenido) ────────────
        frame = MDCard(
            orientation="vertical",
            md_bg_color=(0.96, 0.99, 0.96, 1),
            elevation=2,
            shadow_softness=8,
            radius=[22, 22, 22, 22],
            padding=[dp(16), dp(16), dp(16), dp(16)],
            spacing=dp(10),
            size_hint=(1, None),
        )
        frame.bind(minimum_height=frame.setter("height"))

        # ── Encabezado curso/nivel ─────────────────────────────────────────
        enc = MDCard(
            orientation="vertical",
            md_bg_color=(*CF_BOSQUE[:3], 1),
            elevation=0,
            shadow_softness=0,
            radius=[10, 10, 10, 10],
            size_hint=(1, None),
            height=dp(42),
        )
        enc.add_widget(MDLabel(
            text=f"{self.curso_actual}  |  Nivel {self.nivel_actual}/15  [{etapa}]",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
            halign="center",
            bold=True,
            font_size=sp(13),
            size_hint=(1, 1),
        ))
        frame.add_widget(enc)

        # ── Barra de progreso con circulos canvas ──────────────────────────
        prog_row = MDBoxLayout(
            orientation="horizontal",
            size_hint=(1, None),
            height=dp(24),
            spacing=dp(4),
            padding=[dp(4), 0, dp(4), 0],
        )
        for i in range(10):
            dot = Widget(size_hint=(1, None), height=dp(24))
            if i < self._indice:
                color = CF_BOSQUE
            elif i == self._indice:
                color = CF_SOL
            else:
                color = (0.80, 0.80, 0.80, 1)
            r = color
            with dot.canvas:
                Color(*r[:3], 1)
                dot._circ = Ellipse(
                    pos=(0, dp(6)),
                    size=(dp(12), dp(12)),
                )
            def _upd(w, v, d=dot, c=r):
                d.canvas.clear()
                with d.canvas:
                    Color(*c[:3], 1)
                    Ellipse(pos=(v[0] + (v[2]-dp(12))/2, v[1] + dp(4)),
                            size=(dp(12), dp(12)))
            dot.bind(pos=_upd, size=_upd)
            prog_row.add_widget(dot)
        frame.add_widget(prog_row)

        # ── Tarjeta de pregunta ────────────────────────────────────────────
        qc = MDCard(
            orientation="vertical",
            md_bg_color=(0.88, 0.94, 0.88, 1),
            elevation=2,
            shadow_softness=6,
            radius=[16, 16, 16, 16],
            padding=[dp(16), dp(10), dp(16), dp(10)],
            size_hint=(1, None),
            height=dp(170),
        )
        
        qc.add_widget(MDLabel(
            text=f"Pregunta {self._indice + 1} de 10",
            theme_text_color="Custom",
            text_color=(0.25, 0.45, 0.25, 1),
            halign="center",
            bold=True,
            font_size=sp(14),
            size_hint=(1, None),
            height=dp(28),
        ))

        qc.add_widget(MDLabel(
            text=f"{texto} = ?",
            theme_text_color="Custom",
            text_color=(0.10, 0.35, 0.12, 1),
            halign="center",
            bold=True,
            font_size=sp(42),
            size_hint=(1, None),
            height=dp(90),
        ))

        qc.add_widget(MDLabel(
            text="Selecciona la respuesta correcta",
            theme_text_color="Custom",
            text_color=(0.35, 0.55, 0.35, 1),
            halign="center",
            font_size=sp(12),
            size_hint=(1, None),
            height=dp(20),
        ))
        frame.add_widget(qc)
        qc.opacity = 0
        Animation(opacity=1, duration=0.35).start(qc)

        # ── Botones de opciones (sin emojis, colores bosque) ───────────────
        estilos = [
            (CF_BOSQUE, C_BLANCO),
            (CF_SOL,    C_VERDE_TEXTO),
            (CF_CAFE,   C_BLANCO),
            (CF_MENTA,  C_VERDE_TEXTO),
        ]
        for idx_op, op in enumerate(opciones):
            bg, fg = estilos[idx_op % len(estilos)]
            btn = MDCard(
                orientation="vertical",
                md_bg_color=(*bg[:3], 1),
                elevation=0,
                shadow_softness=0,
                radius=[12, 12, 12, 12],
                size_hint=(1, None),
                height=dp(52),
                ripple_behavior=True,
            )
            btn.add_widget(MDLabel(
                text=str(op),
                theme_text_color="Custom",
                text_color=(*fg[:3], 1),
                halign="center",
                bold=True,
                font_size=sp(20),
                size_hint=(1, 1),
            ))
            btn.bind(on_release=lambda w, r=op: self._validar_respuesta(r))
            btn.scale = 1

            anim = Animation(size=(btn.width, dp(56)), duration=0.08) + \
                Animation(size=(btn.width, dp(52)), duration=0.08)

            btn.bind(on_press=lambda x, a=anim: a.start(btn))
            frame.add_widget(btn)

        lc.add_widget(frame)
        self.cambiar("pantalla_curso")

    def _validar_respuesta(self, respuesta):
        _, correcta, _ = self._preguntas[self._indice]
        if respuesta == correcta:
            self._correctas += 1
            self._play('correct')
        else:
            self._errores.append((
                self._preguntas[self._indice][0], respuesta, correcta))
            self._play('wrong')

        # Feedback flotante
        if self._overlay.parent is None:
            Window.add_widget(self._overlay)
        mostrar_feedback(self._overlay, respuesta == correcta)
        if respuesta == correcta:
            Window.clearcolor = (0.90, 1, 0.90, 1)
            Clock.schedule_once(
                lambda dt: setattr(Window, 'clearcolor', (1,1,1,1)),
                0.08
            )

        self._indice += 1
        if self._indice < 10:
            self._mostrar_pregunta()
        else:
            self._finalizar_nivel()

    # ── Resultado ────────────────────────────────────────────────────────────
    def _finalizar_nivel(self):
        self._play('level')
        nota      = self._correctas
        estrellas = 3 if nota == 10 else (2 if nota >= 8 else (1 if nota >= 6 else 0))
        aprobado  = nota >= 8
        self._guardar_progreso(nota, estrellas, aprobado)
        if aprobado and self.nivel_actual < 15:
            self._actualizar_nivel(self.nivel_actual + 1)

        lc = self._layout_curso
        lc.clear_widgets()
        etapa = self._etapa_texto(self.nivel_actual)
        stars = "★" * estrellas + "☆" * (3 - estrellas)
        col_r = CF_BOSQUE if aprobado else CF_CAFE

        # ── Frame blanco principal ────────────────────────────────────────
        frame = MDCard(
            orientation="vertical",
            md_bg_color=(0.96, 0.99, 0.96, 1),
            elevation=2,
            shadow_softness=8,
            radius=[22, 22, 22, 22],
            padding=[dp(16), dp(16), dp(16), dp(16)],
            spacing=dp(10),
            size_hint=(1, None),
        )
        frame.bind(minimum_height=frame.setter("height"))

        # Tarjeta resultado
        rc = MDCard(
            orientation="vertical",
            md_bg_color=(*col_r[:3], 1),
            elevation=0,
            shadow_softness=0,
            radius=[14, 14, 14, 14],
            padding=dp(12),
            size_hint=(1, None),
            height=dp(100),
        )
        rc.add_widget(MDLabel(
            text=f"{nota}/10   {stars}",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
            halign="center",
            bold=True,
            font_size=sp(24),
            size_hint=(1, None),
            height=dp(44),
        ))
        msg = f"Nivel {self.nivel_actual}/15 - {etapa}"
        if aprobado:
            msg += (f"  -> Nivel {self.nivel_actual + 1}!"
                    if self.nivel_actual < 15
                    else "  Completaste todo!")
        else:
            msg += "  Necesitas 8+ para avanzar"
        rc.add_widget(MDLabel(
            text=msg,
            theme_text_color="Custom",
            text_color=(1, 1, 1, 0.9),
            halign="center",
            font_size=sp(13),
            size_hint=(1, None),
            height=dp(30),
        ))
        frame.add_widget(rc)

        # Botones de accion
        frame.add_widget(forest_btn(
            "Reintentar nivel", CF_MENTA, C_VERDE_TEXTO,
            lambda x: self._iniciar_nivel()))

        if aprobado and self.nivel_actual < 15:
            sig = self.nivel_actual + 1
            frame.add_widget(forest_btn(
                f"Ir al Nivel {sig}", CF_SOL, C_VERDE_TEXTO,
                lambda x: self._ir_siguiente_nivel()))

        if aprobado and self.nivel_actual in (5, 10, 15):
            ce = {5: "Principiante", 10: "Veterano", 15: "Experto"}[self.nivel_actual]
            frame.add_widget(forest_btn(
                f"Certificado {ce}", CF_BOSQUE, C_BLANCO,
                lambda x, e=ce: self._generar_certificado(nota, e)))

        frame.add_widget(forest_btn(
            "Volver", CF_TIERRA, C_BLANCO,
            lambda x: self.cambiar("mis_cursos")))

        # Errores cometidos
        if self._errores:
            ec = MDCard(
                orientation="vertical",
                md_bg_color=(*CF_PALIDO[:3], 1),
                elevation=0,
                radius=[12, 12, 12, 12],
                padding=dp(10),
                size_hint=(1, None),
                height=dp(28 + len(self._errores) * 26),
            )
            for preg, tu, corr in self._errores:
                ec.add_widget(MDLabel(
                    text=f"  {preg}  |  tu: {tu}  correcto: {corr}",
                    theme_text_color="Custom",
                    text_color=(*CF_CAFE[:3], 1),
                    font_size=sp(12),
                    size_hint=(1, None),
                    height=dp(22),
                ))
            frame.add_widget(ec)

        lc.add_widget(frame)
        self.cambiar("pantalla_curso")

    def _ir_siguiente_nivel(self):
        self.nivel_actual = self._obtener_nivel(self.curso_actual)
        self._mostrar_intro_si_corresponde()

    def _guardar_progreso(self, nota, estrellas, aprobado):
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM progreso WHERE usuario=? AND curso=? AND nivel=?",
            (self.usuario_actual, self.curso_actual, self.nivel_actual))
        intento = cur.fetchone()[0] + 1
        cur.execute(
            "INSERT INTO progreso "
            "(usuario,curso,nivel,intento,calificacion,estrellas,aprobado,fecha) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (self.usuario_actual, self.curso_actual, self.nivel_actual,
             intento, nota, estrellas, 1 if aprobado else 0,
             datetime.now().strftime("%d/%m/%Y %H:%M")))
        conn.commit()
        conn.close()

    def _actualizar_nivel(self, nuevo):
        conn = sqlite3.connect("mathplay.db")
        cur  = conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO nivel_actual (usuario,curso,nivel) VALUES (?,?,?)",
            (self.usuario_actual, self.curso_actual, nuevo))
        conn.commit()
        conn.close()

    def _generar_certificado(self, nota, etapa):
        nombre = (
            f"cert_{self.usuario_actual}_{self.curso_actual}_{etapa}.pdf"
            .replace(" ", "_")
        )
        ancho, alto = letter
        c = rl_canvas.Canvas(nombre, pagesize=letter)
        # Marco
        c.setStrokeColorRGB(0.18, 0.49, 0.20)
        c.setLineWidth(4)
        c.rect(30, 30, ancho - 60, alto - 60)
        # Titulo
        c.setFont("Helvetica-Bold", 28)
        c.setFillColorRGB(0.08, 0.33, 0.17)
        c.drawCentredString(ancho / 2, alto - 110, "CERTIFICADO DE LOGRO")
        # Subtitulo
        c.setFont("Helvetica", 16)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        c.drawCentredString(ancho / 2, alto - 150, "MathForest Academy")
        # Nombre
        c.setFont("Helvetica-Bold", 22)
        c.setFillColorRGB(0.08, 0.33, 0.17)
        c.drawCentredString(ancho / 2, alto - 255, self.usuario_actual)
        # Descripcion
        c.setFont("Helvetica", 14)
        c.setFillColorRGB(0.2, 0.2, 0.2)
        c.drawCentredString(
            ancho / 2, alto - 300,
            f"ha completado el nivel {etapa.upper()} del curso de {self.curso_actual}")
        # Calificacion
        c.setFont("Helvetica-Bold", 18)
        c.setFillColorRGB(0.18, 0.49, 0.20)
        c.drawCentredString(ancho / 2, alto - 360, f"Calificacion: {nota}/10")
        # Fecha
        c.setFont("Helvetica", 13)
        c.setFillColorRGB(0.4, 0.4, 0.4)
        c.drawCentredString(
            ancho / 2, alto - 400,
            f"Fecha: {datetime.now().strftime('%d/%m/%Y')}")
        c.save()

        lc = self._layout_curso
        lc.clear_widgets()
        lc.add_widget(forest_btn(
            "Certificado generado!", CF_BOSQUE, C_BLANCO, lambda x: None, dp(44)))
        lc.add_widget(spacer(10))
        lc.add_widget(label_texto(
            f"Archivo: {nombre}\nCurso: {self.curso_actual}\nNivel: {etapa}", 90))
        lc.add_widget(forest_btn(
            "Volver", CF_TIERRA, C_BLANCO,
            lambda x: self.cambiar("mis_cursos")))

    # ── Cambiar pantalla con sonido ──────────────────────────────────────────
    def cambiar(self, pantalla):
        self._play('click')

        screen = self.sm.get_screen(pantalla)
        screen.opacity = 0

        self.sm.current = pantalla

        Animation(opacity=1, duration=0.25).start(screen)


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRADA
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    MathForestApp().run()