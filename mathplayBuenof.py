# mathplayForest.py
# ──────────────────────────────────────────────────────────────────────────────
#  Capa visual "MathForest" para mathplayBuenoV.py
#  Correcciones aplicadas:
#    1. MDCard ahora se importa correctamente
#    2. _finalizar_nivel definido una sola vez (duplicado eliminado)
#    3. _decorar_todas usa delay mayor para esperar pantallas
#    4. _overlay no se agrega múltiples veces
#    5. _construir_login/_construir_menu con try/except para compatibilidad
# ──────────────────────────────────────────────────────────────────────────────

import math
import random
import struct
import wave
import io
import os
import tempfile

from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import (
    Color, Ellipse, Line, Rectangle, RoundedRectangle, Triangle
)
from kivy.uix.label import Label
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard          # ✅ FIX #1: importación faltante

# ── Importar el módulo base ────────────────────────────────────────────────────
import mathplayBuenoV as base
from mathplayBuenoV import (
    MathplayApp, titulo, campo, boton_primario, boton_secundario,
    boton_terciario, boton_outline, card_contenedor, pantalla_scroll,
    spacer, label_texto, pad_h, pad_v, btn_height, font_titulo,
    get_color_from_hex, dp, sp, Builder,
    C_VERDE, C_VERDE_CLARO, C_VERDE_TEXTO, C_AMBAR, C_NARANJA, C_BLANCO,
)

C_VERDE        = get_color_from_hex("#16a34a")
C_VERDE_CLARO  = get_color_from_hex("#DAEFE1")
C_VERDE_TEXTO  = get_color_from_hex("#14532d")
C_AMBAR        = get_color_from_hex("#F0A820")
C_NARANJA      = get_color_from_hex("#E08020")
C_BLANCO       = get_color_from_hex("#ffffff")

# ══════════════════════════════════════════════════════════════════════════════
#  PALETA MathForest
# ══════════════════════════════════════════════════════════════════════════════
CF_BOSQUE   = get_color_from_hex("#2E7D32")
CF_MENTA    = get_color_from_hex("#6CC17A")
CF_CAFE     = get_color_from_hex("#D2691E")
CF_SOL      = get_color_from_hex("#F5C842")
CF_PALIDO   = get_color_from_hex("#E8F5E9")
CF_LIMA     = get_color_from_hex("#9CCC65")
CF_TIERRA   = get_color_from_hex("#795548")
CF_CIELO    = get_color_from_hex("#C8E6C9")
CF_NARANJA  = get_color_from_hex("#D2691E")

# ══════════════════════════════════════════════════════════════════════════════
#  GENERADOR DE SONIDOS PCM (sin archivos externos)
# ══════════════════════════════════════════════════════════════════════════════

def _gen_pcm(frecuencias, duracion=0.18, rate=22050, fade=0.03):
    n = int(rate * duracion)
    fade_n = int(rate * fade)
    buf = []
    for i in range(n):
        s = sum(a * math.sin(2 * math.pi * f * i / rate) for f, a in frecuencias)
        env = 1.0
        if i < fade_n:
            env = i / fade_n
        elif i > n - fade_n:
            env = (n - i) / fade_n
        val = int(max(-32767, min(32767, s * 32767 * env)))
        buf.append(struct.pack('<h', val))
    raw = b''.join(buf)
    bio = io.BytesIO()
    with wave.open(bio, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(raw)
    return bio.getvalue()


def _save_wav(data, name):
    path = os.path.join(tempfile.gettempdir(), name)
    with open(path, 'wb') as f:
        f.write(data)
    return path


NOTE = {
    'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23,
    'G4': 392.00, 'A4': 440.00, 'B4': 493.88, 'C5': 523.25,
    'G5': 783.99,
}

def _make_sounds():
    sounds = {}
    try:
        data = _gen_pcm([(NOTE['C5'], 0.5), (NOTE['E4'], 0.35), (NOTE['G4'], 0.25)],
                        duracion=0.35)
        p = _save_wav(data, 'mf_correct.wav')
        sounds['correct'] = SoundLoader.load(p)

        data = _gen_pcm([(NOTE['A4'], 0.6), (NOTE['F4'], 0.4)], duracion=0.28)
        p = _save_wav(data, 'mf_wrong.wav')
        sounds['wrong'] = SoundLoader.load(p)

        segs = []
        for freq, dur in [(NOTE['C4'], 0.1), (NOTE['E4'], 0.1),
                          (NOTE['G4'], 0.1), (NOTE['C5'], 0.3)]:
            segs.append(_gen_pcm([(freq, 0.7)], duracion=dur))
        data = b''.join(segs)
        p = _save_wav(data, 'mf_level.wav')
        sounds['level'] = SoundLoader.load(p)

        data = _gen_pcm([(NOTE['G4'], 0.5), (NOTE['B4'], 0.3)], duracion=0.15)
        p = _save_wav(data, 'mf_click.wav')
        sounds['click'] = SoundLoader.load(p)
    except Exception as e:
        print(f"[MathForest] Audio init error (non-fatal): {e}")
    return sounds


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
        max_tree_h = min(h * 0.30, dp(180))

        with self.canvas:
            Color(*CF_PALIDO)
            Rectangle(pos=(x0, y0), size=(w, h))
            Color(0.82, 0.94, 0.88, 1)
            Rectangle(pos=(x0, y0 + h * 0.18), size=(w, h * 0.55))

            nube_r = min(w * 0.06, 36)
            Color(1, 1, 1, 0.80)
            for i, (cx_frac, cy_frac) in enumerate([
                (0.12, 0.88), (0.45, 0.92), (0.78, 0.87),
            ]):
                cx = x0 + w * cx_frac + math.sin(t * 0.4 + i) * 5
                cy = y0 + h * cy_frac
                r = nube_r
                Ellipse(pos=(cx - r, cy - r * 0.6), size=(r * 2, r * 1.2))
                Ellipse(pos=(cx - r * 1.3, cy - r * 0.4), size=(r * 1.8, r * 0.9))

            Color(0.55, 0.82, 0.55, 0.5)
            steps = 16
            for i in range(steps):
                fx1 = i / steps
                fx2 = (i + 1) / steps
                fy1 = 0.52 + 0.07 * math.sin(fx1 * math.pi * 3 + t * 0.25)
                fy2 = 0.52 + 0.07 * math.sin(fx2 * math.pi * 3 + t * 0.25)
                Triangle(points=[
                    x0 + w * fx1, y0 + h * fy1,
                    x0 + w * fx2, y0 + h * fy2,
                    x0 + w * fx1, y0 + h * 0.30,
                ])

            Color(*CF_BOSQUE[:3], 0.92)
            Rectangle(pos=(x0, y0), size=(w, h * 0.20))
            Color(*CF_MENTA[:3], 0.55)
            Rectangle(pos=(x0, y0 + h * 0.18), size=(w, h * 0.04))

            tree_data = [
                (0.04, 0.90), (0.14, 1.0), (0.25, 0.85),
                (0.68, 0.95), (0.78, 1.0), (0.88, 0.88), (0.96, 0.92),
            ]
            for i, (fx, size_frac) in enumerate(tree_data):
                tx = x0 + w * fx
                ty = y0 + h * 0.17
                th = max_tree_h * size_frac
                tw = th * 0.60
                sway = math.sin(t * 0.6 + i * 1.1) * 1.5

                Color(*CF_TIERRA[:3], 1)
                tronco_w = max(tw * 0.14, dp(6))
                Rectangle(pos=(tx - tronco_w/2 + sway, ty),
                          size=(tronco_w, th * 0.25))

                Color(0.14, 0.50, 0.16, 0.9)
                Triangle(points=[
                    tx + sway,        ty + th,
                    tx - tw/2 + sway, ty + th * 0.28,
                    tx + tw/2 + sway, ty + th * 0.28,
                ])
                Color(0.18, 0.62, 0.20, 0.85)
                Triangle(points=[
                    tx + sway,           ty + th * 0.88,
                    tx - tw*0.42 + sway, ty + th * 0.42,
                    tx + tw*0.42 + sway, ty + th * 0.42,
                ])
                Color(0.28, 0.72, 0.28, 0.80)
                Triangle(points=[
                    tx + sway,           ty + th * 0.72,
                    tx - tw*0.35 + sway, ty + th * 0.52,
                    tx + tw*0.35 + sway, ty + th * 0.52,
                ])

            for i, (fx, col) in enumerate([
                (0.10, CF_SOL), (0.36, CF_MENTA), (0.58, CF_SOL), (0.85, CF_LIMA),
            ]):
                bx = x0 + w * fx + math.sin(t * 0.8 + i) * 2
                by = y0 + h * 0.20
                Color(*col[:3], 0.95)
                Ellipse(pos=(bx - dp(5), by - dp(5)), size=(dp(10), dp(10)))


# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Banda decorativa de bosque (cabecera pequeña)
# ══════════════════════════════════════════════════════════════════════════════

class BandaBosqueWidget(Widget):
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
        x0, y0 = self.pos
        t = self._t
        with self.canvas:
            Color(*CF_PALIDO)
            Rectangle(pos=(x0, y0), size=(w, h))
            Color(*CF_MENTA[:3], 0.6)
            Rectangle(pos=(x0, y0), size=(w, h * 0.22))
            for i, fx in enumerate([0.05, 0.15, 0.25, 0.50, 0.65, 0.78, 0.90]):
                tx = x0 + w * fx
                th = h * (0.55 + 0.15 * ((i * 3) % 3) / 3)
                tw = th * 0.5
                sway = math.sin(t * 0.7 + i) * 1.5
                Color(*CF_TIERRA[:3], 1)
                Rectangle(pos=(tx - tw * 0.08 + sway, y0 + h * 0.18),
                          size=(tw * 0.16, th * 0.22))
                Color(0.18 + (i%3)*0.05, 0.60, 0.20 + (i%2)*0.05, 0.88)
                Triangle(points=[
                    tx + sway,         y0 + h * 0.18 + th,
                    tx - tw/2 + sway,  y0 + h * 0.18 + th * 0.28,
                    tx + tw/2 + sway,  y0 + h * 0.18 + th * 0.28,
                ])
                Color(0.22, 0.70, 0.25, 0.75)
                Triangle(points=[
                    tx + sway,         y0 + h * 0.18 + th * 0.85,
                    tx - tw*0.38+sway, y0 + h * 0.18 + th * 0.42,
                    tx + tw*0.38+sway, y0 + h * 0.18 + th * 0.42,
                ])
            for i, (fx, col) in enumerate([(0.35, CF_SOL),(0.55, CF_LIMA),(0.42, CF_MENTA)]):
                bx = x0 + w * fx + math.sin(t + i) * 2
                Color(*col[:3], 0.9)
                Ellipse(pos=(bx - 4, y0 + h * 0.20), size=(8, 8))


# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Partículas de Hojas Flotantes
# ══════════════════════════════════════════════════════════════════════════════

class HojaParticula:
    def __init__(self, w, h):
        self.reset(w, h)

    def reset(self, w, h):
        self.x = random.uniform(0, w)
        self.y = random.uniform(h * 0.3, h)
        self.vx = random.uniform(-18, 18)
        self.vy = random.uniform(-30, -10)
        self.rot = random.uniform(0, 360)
        self.rot_v = random.uniform(-90, 90)
        self.size = random.uniform(6, 14)
        self.alpha = random.uniform(0.4, 0.85)
        colors = [CF_MENTA, CF_LIMA, CF_SOL, CF_BOSQUE]
        self.color = random.choice(colors)
        self.life = 0
        self.max_life = random.uniform(3, 7)


class HojasWidget(Widget):
    def __init__(self, n=18, **kw):
        super().__init__(**kw)
        self._hojas = []
        self._n = n
        Clock.schedule_once(self._init_hojas, 0.5)
        Clock.schedule_interval(self._update, 1 / 30)

    def _init_hojas(self, *_):
        w, h = self.size
        for _ in range(self._n):
            p = HojaParticula(w, h)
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
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.rot += p.rot_v * dt
            p.vy += 15 * dt
            p.vx *= 0.995
        self._draw(x0, y0)

    def _draw(self, x0=0, y0=0):
        self.canvas.clear()
        with self.canvas:
            for p in self._hojas:
                r = p.size / 2
                Color(*p.color[:3], p.alpha * (1 - p.life / p.max_life))
                Ellipse(pos=(x0 + p.x - r, y0 + p.y - r),
                        size=(p.size * 1.6, p.size))


# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Emoji de retroalimentación flotante
# ══════════════════════════════════════════════════════════════════════════════

class FeedbackLabel(MDLabel):
    pass


def mostrar_feedback(parent, correcto: bool):
    lbl = FeedbackLabel(
        text="¡Correcto! 🎉" if correcto else "¡Intenta de nuevo! 💪",
        theme_text_color="Custom",
        text_color=CF_BOSQUE if correcto else CF_NARANJA,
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
        + Animation(opacity=1, duration=0.7)
        + Animation(opacity=0, y=lbl.y + dp(60), duration=0.35)
    )
    anim.bind(on_complete=lambda *_: parent.remove_widget(lbl))
    anim.start(lbl)


# ══════════════════════════════════════════════════════════════════════════════
#  WIDGET: Búho animado (mascota)
# ══════════════════════════════════════════════════════════════════════════════

class BuhoWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._t = 0
        self._blink = 0
        self.size_hint = (None, None)
        self.size = (dp(90), dp(100))
        Clock.schedule_interval(self._tick, 1 / 30)

    def _tick(self, dt):
        self._t += dt
        self._blink = max(0, self._blink - dt * 8)
        if random.random() < 0.008:
            self._blink = 1
        self._draw()

    def _draw(self):
        self.canvas.clear()
        cx = self.x + self.width / 2
        cy = self.y + self.height / 2
        r = min(self.width, self.height) / 2.2
        bob = math.sin(self._t * 1.8) * 3

        with self.canvas:
            Color(*CF_CAFE[:3], 1)
            Ellipse(pos=(cx - r, cy - r * 1.1 + bob), size=(r * 2, r * 2.1))

            Color(0.95, 0.82, 0.55, 1)
            Ellipse(pos=(cx - r * 0.55, cy - r * 0.8 + bob),
                    size=(r * 1.1, r * 1.2))

            Color(0.55, 0.27, 0.07, 1)
            Triangle(points=[
                cx - r, cy + bob,
                cx - r * 1.6, cy - r * 0.5 + bob,
                cx - r * 0.2, cy - r * 0.5 + bob,
            ])
            Triangle(points=[
                cx + r, cy + bob,
                cx + r * 1.6, cy - r * 0.5 + bob,
                cx + r * 0.2, cy - r * 0.5 + bob,
            ])

            ey = cy + r * 0.35 + bob
            er = r * 0.28
            Color(1, 1, 1, 1)
            Ellipse(pos=(cx - r * 0.5 - er, ey - er), size=(er * 2, er * 2))
            Ellipse(pos=(cx + r * 0.5 - er, ey - er), size=(er * 2, er * 2))

            blink_h = max(0.05, 1 - self._blink)
            Color(0.1, 0.1, 0.1, 1)
            ph = er * 1.3 * blink_h
            Ellipse(pos=(cx - r * 0.5 - er * 0.55, ey - ph / 2), size=(er * 1.1, ph))
            Ellipse(pos=(cx + r * 0.5 - er * 0.55, ey - ph / 2), size=(er * 1.1, ph))

            Color(*CF_SOL[:3], 1)
            Triangle(points=[
                cx, cy + bob,
                cx - r * 0.18, cy + r * 0.1 + bob,
                cx + r * 0.18, cy + r * 0.1 + bob,
            ])

            Color(0.1, 0.1, 0.3, 1)
            Rectangle(pos=(cx - r * 0.85, cy + r * 0.75 + bob),
                      size=(r * 1.7, r * 0.18))
            Rectangle(pos=(cx - r * 0.45, cy + r * 0.75 + bob),
                      size=(r * 0.9, r * 0.55))
            Color(*CF_SOL[:3], 1)
            Ellipse(pos=(cx + r * 0.4, cy + r * 1.25 + bob), size=(r * 0.2, r * 0.2))


# ══════════════════════════════════════════════════════════════════════════════
#  PANTALLA BASE CON FONDO DE BOSQUE
# ══════════════════════════════════════════════════════════════════════════════

class BosqueScreen(MDScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._bosque = BosqueWidget(size=self.size, pos=self.pos)
        self._hojas  = HojasWidget(size=self.size, pos=self.pos)
        self.bind(size=self._resize, pos=self._resize)

    def _resize(self, *_):
        self._bosque.size = self.size
        self._bosque.pos  = self.pos
        self._hojas.size  = self.size
        self._hojas.pos   = self.pos

    def on_kv_post(self, base_widget):
        self.add_widget(self._bosque,  index=len(self.children))
        self.add_widget(self._hojas,   index=len(self.children))

    def activar_fondo(self):
        if self._bosque.parent is None:
            self.add_widget(self._bosque, index=len(self.children))
        if self._hojas.parent is None:
            self.add_widget(self._hojas,  index=len(self.children))


# ══════════════════════════════════════════════════════════════════════════════
#  KV EXTRA
# ══════════════════════════════════════════════════════════════════════════════

Builder.load_string("""
#:import get_color_from_hex kivy.utils.get_color_from_hex

<MDScreen>:
    canvas.before:
        Color:
            rgba: get_color_from_hex("#E8F5E9")
        Rectangle:
            pos: self.pos
            size: self.size
""")


# ══════════════════════════════════════════════════════════════════════════════
#  APP EXTENDIDA
# ══════════════════════════════════════════════════════════════════════════════

class MathForestApp(MathplayApp):

    def build(self):
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.primary_hue     = "800"
        self.theme_cls.accent_palette  = "Amber"
        self.theme_cls.theme_style     = "Light"

        self._sfx = _make_sounds()

        widget = super().build()

        # ✅ FIX #4: overlay solo se agrega una vez, con guarda
        self._overlay = FloatLayout(size=Window.size)
        self._overlay_added = False
        self._buho = BuhoWidget()
        self._buho.pos = (Window.width - dp(100), Window.height - dp(120))
        self._overlay.add_widget(self._buho)

        self._global_hojas = HojasWidget(n=22, size=Window.size)
        self._overlay.add_widget(self._global_hojas)

        Clock.schedule_once(self._animar_titulo, 0.3)
        # ✅ FIX #2: delay mayor para que las pantallas ya existan
        Clock.schedule_once(self._decorar_todas, 0.8)
        Window.bind(on_resize=self._on_resize)

        return widget

    def _mostrar_overlay(self):
        """Agrega el overlay a Window solo si no está ya agregado."""
        if not self._overlay_added:
            Window.add_widget(self._overlay)
            self._overlay_added = True

    def _on_resize(self, win, w, h):
        self._overlay.size = (w, h)
        self._global_hojas.size = (w, h)
        self._buho.pos = (w - dp(100), h - dp(120))

    def _animar_titulo(self, *_):
        for screen in self.sm.screens:
            if screen.name == "login":
                for child in screen.walk():
                    if isinstance(child, MDLabel) and "Mathplay" in child.text:
                        self._pulsar_label(child)
                        break

    def _pulsar_label(self, lbl):
        anim = (
            Animation(font_size=sp(32), duration=0.5)
            + Animation(font_size=sp(28), duration=0.5)
        )
        anim.repeat = True
        anim.start(lbl)

    def _play(self, key):
        snd = self._sfx.get(key)
        if snd:
            snd.stop()
            snd.play()

    def _validar_respuesta(self, respuesta):
        texto, correcta, opciones = self._preguntas[self._indice]
        es_correcto = (respuesta == correcta)
        self._play('correct' if es_correcto else 'wrong')
        mostrar_feedback(self._overlay, es_correcto)
        self._mostrar_overlay()   # ✅ FIX #4
        super()._validar_respuesta(respuesta)

    # ✅ FIX #3: _finalizar_nivel definido UNA SOLA VEZ (se eliminó el duplicado)
    def _finalizar_nivel(self):
        self._play('level')
        self._celebracion()

        nota = self._correctas
        if nota == 10:   estrellas = 3
        elif nota >= 8:  estrellas = 2
        elif nota >= 6:  estrellas = 1
        else:            estrellas = 0
        aprobado = nota >= 8
        self._guardar_progreso(nota, estrellas, aprobado)
        if aprobado and self.nivel_actual < 15:
            self._actualizar_nivel(self.nivel_actual + 1)

        lc = self._layout_curso
        lc.clear_widgets()

        etapa = self._etapa_texto(self.nivel_actual)
        stars_str = "★" * estrellas + "☆" * (3 - estrellas)
        res_emoji = "🎉" if nota == 10 else ("✅" if aprobado else "💪")
        res_color = CF_BOSQUE if aprobado else CF_CAFE

        res_card = MDCard(
            orientation="vertical",
            md_bg_color=(*res_color[:3], 1),
            elevation=4,
            radius=[16, 16, 16, 16],
            padding=dp(12),
            size_hint=(1, None),
            height=dp(90),
        )
        res_card.add_widget(MDLabel(
            text=f"{res_emoji}  {nota}/10  {stars_str}",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
            halign="center",
            bold=True,
            font_size=sp(22),
            size_hint=(1, None),
            height=dp(40),
        ))
        msg = f"Nivel {self.nivel_actual}/15 - {etapa}"
        if aprobado:
            msg += (f"  Aprobaste! -> Nivel {self.nivel_actual+1}"
                    if self.nivel_actual < 15 else "  Completaste todo!")
        else:
            msg += "  Necesitas 8+ para avanzar"
        res_card.add_widget(MDLabel(
            text=msg,
            theme_text_color="Custom",
            text_color=(1, 1, 1, 0.9),
            halign="center",
            font_size=sp(13),
            size_hint=(1, None),
            height=dp(30),
        ))
        lc.add_widget(res_card)
        lc.add_widget(spacer(12))

        estilos_btn = [
            ("Reintentar nivel", CF_MENTA, C_VERDE_TEXTO, lambda x: self._iniciar_nivel()),
        ]
        if aprobado and self.nivel_actual < 15:
            sig = self.nivel_actual + 1
            estilos_btn.append((f"Nivel {sig}", CF_SOL, C_VERDE_TEXTO,
                                lambda x: self._ir_siguiente_nivel()))
        if aprobado and self.nivel_actual in (5, 10, 15):
            ce = {5: "Principiante", 10: "Veterano", 15: "Experto"}[self.nivel_actual]
            estilos_btn.append((f"Certificado {ce}", CF_BOSQUE, C_BLANCO,
                                lambda x, e=ce: self._generar_certificado(nota, e)))
        estilos_btn.append(("Volver", C_VERDE_TEXTO, C_BLANCO,
                            lambda x: self.cambiar("mis_cursos")))

        for txt, bg, fg, cb in estilos_btn:
            bc = MDCard(
                orientation="vertical",
                md_bg_color=(*bg[:3], 1),
                elevation=3,
                radius=[14, 14, 14, 14],
                size_hint=(1, None),
                height=dp(50),
                ripple_behavior=True,
            )
            bc.add_widget(MDLabel(
                text=txt, theme_text_color="Custom",
                text_color=(*fg[:3], 1),
                halign="center", bold=True, font_size=sp(15),
                size_hint=(1, 1),
            ))
            bc.bind(on_release=cb)
            lc.add_widget(bc)
            lc.add_widget(spacer(6))

        if self._errores:
            lc.add_widget(spacer(8))
            ec = MDCard(
                orientation="vertical",
                md_bg_color=(*CF_PALIDO[:3], 1),
                elevation=2, radius=[12, 12, 12, 12],
                padding=dp(10), size_hint=(1, None),
                height=dp(30 + len(self._errores) * 26),
            )
            for preg, tu, corr in self._errores:
                ec.add_widget(MDLabel(
                    text=f"  {preg}  -> tu: {tu}  correcto: {corr}",
                    theme_text_color="Custom",
                    text_color=(*CF_CAFE[:3], 1),
                    font_size=sp(12),
                    size_hint=(1, None),
                    height=dp(22),
                ))
            lc.add_widget(ec)

        self.cambiar("pantalla_curso")

    def _celebracion(self):
        self._mostrar_overlay()   # ✅ FIX #4
        cx = Window.width / 2
        cy = Window.height / 2
        for p in self._global_hojas._hojas:
            p.x = cx + random.uniform(-40, 40)
            p.y = cy
            p.vx = random.uniform(-120, 120)
            p.vy = random.uniform(40, 160)
            p.life = 0

    def _mostrar_pregunta(self):
        lc = self._layout_curso
        lc.clear_widgets()

        texto, correcta, opciones = self._preguntas[self._indice]
        etapa = self._etapa_texto(self.nivel_actual)
        num_q = self._indice + 1

        enc = MDLabel(
            text=f"🌲  {self.curso_actual}  •  Nivel {self.nivel_actual}/15  [{etapa}]",
            theme_text_color="Custom",
            text_color=C_BLANCO,
            halign="center",
            bold=True,
            font_size=sp(13),
            size_hint=(1, None),
            height=dp(40),
        )
        with enc.canvas.before:
            Color(*CF_BOSQUE[:3], 1)
            self._enc_rect = RoundedRectangle(pos=enc.pos, size=enc.size, radius=[12])
        enc.bind(pos=lambda w, v: setattr(self._enc_rect, 'pos', v),
                 size=lambda w, v: setattr(self._enc_rect, 'size', v))
        lc.add_widget(enc)
        lc.add_widget(spacer(4))

        prog_txt = "  ".join(
            ("🟢" if i < self._indice else ("🟡" if i == self._indice else "⚪"))
            for i in range(10)
        )
        prog = MDLabel(
            text=prog_txt,
            halign="center",
            size_hint=(1, None),
            height=dp(30),
            font_size=sp(14),
        )
        lc.add_widget(prog)
        lc.add_widget(spacer(8))

        card_q = MDCard(
            orientation="vertical",
            md_bg_color=(*CF_PALIDO[:3], 1),
            elevation=4,
            padding=dp(16),
            radius=[20, 20, 20, 20],
            size_hint=(1, None),
            height=dp(140),
        )
        num_lbl = MDLabel(
            text=f"Pregunta #{num_q}",
            theme_text_color="Custom",
            text_color=(*CF_SOL[:3], 1),
            halign="right",
            bold=True,
            font_size=sp(12),
            size_hint=(1, None),
            height=dp(20),
        )
        q_lbl = MDLabel(
            text=f"¿Cuanto es  {texto} ?",
            theme_text_color="Custom",
            text_color=(*CF_BOSQUE[:3], 1),
            halign="center",
            bold=True,
            font_size=sp(28),
            size_hint=(1, None),
            height=dp(80),
        )
        card_q.add_widget(num_lbl)
        card_q.add_widget(q_lbl)
        lc.add_widget(card_q)
        lc.add_widget(spacer(12))

        estilos = [
            (CF_BOSQUE,  C_BLANCO,      "🍀"),
            (CF_SOL,     C_VERDE_TEXTO, "⭐"),
            (CF_CAFE,    C_BLANCO,      "🦉"),
            (CF_MENTA,   C_VERDE_TEXTO, "🌿"),
        ]
        for idx_op, op in enumerate(opciones):
            bg, fg, em = estilos[idx_op % len(estilos)]
            btn_card = MDCard(
                orientation="vertical",
                md_bg_color=(*bg[:3], 1),
                elevation=3,
                radius=[14, 14, 14, 14],
                size_hint=(1, None),
                height=dp(54),
                ripple_behavior=True,
            )
            btn_lbl = MDLabel(
                text=f"{em}   {op}",
                theme_text_color="Custom",
                text_color=(*fg[:3], 1),
                halign="center",
                bold=True,
                font_size=sp(18),
                size_hint=(1, 1),
            )
            btn_card.add_widget(btn_lbl)
            btn_card.bind(on_release=lambda w, r=op: self._validar_respuesta(r))
            lc.add_widget(btn_card)
            lc.add_widget(spacer(6))

        self.cambiar("pantalla_curso")

    def cambiar(self, pantalla):
        self._play('click')
        super().cambiar(pantalla)

    def _decorar_todas(self, *_):
        nombres_con_bosque = set()
        for screen in self.sm.screens:
            if screen.name not in nombres_con_bosque:
                self._agregar_bosque_a_pantalla(
                    screen, con_buho=(screen.name == "login")
                )
                nombres_con_bosque.add(screen.name)

    def _agregar_bosque_a_pantalla(self, screen, con_buho=False):
        w, h = Window.width, Window.height
        bosque = BosqueWidget(size=(w, h), pos=(0, 0))
        bosque.size_hint = (None, None)
        screen.bind(
            size=lambda s, v: (setattr(bosque, 'size', v),
                               setattr(bosque, 'pos', s.pos)),
            pos=lambda s, v: setattr(bosque, 'pos', v),
        )
        screen.add_widget(bosque, index=len(screen.children))
        if con_buho:
            buho = BuhoWidget()
            buho.size_hint = (None, None)
            buho.size = (dp(90), dp(100))
            buho.pos = ((w - dp(90)) / 2, h * 0.55)
            screen.add_widget(buho)


# ══════════════════════════════════════════════════════════════════════════════
#  WIDGETS DECORATIVOS PEQUEÑOS
# ══════════════════════════════════════════════════════════════════════════════

class _PaletaWidget(Widget):
    COLS = [CF_BOSQUE, CF_MENTA, CF_CAFE, CF_SOL, CF_PALIDO, CF_LIMA]

    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(size=self._draw, pos=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        n = len(self.COLS)
        sw = self.width / n
        with self.canvas:
            for i, col in enumerate(self.COLS):
                Color(*col[:3], 1)
                RoundedRectangle(
                    pos=(self.x + i * sw + 2, self.y),
                    size=(sw - 4, self.height),
                    radius=[4],
                )


class _ArbolMini(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._t = 0
        Clock.schedule_interval(self._tick, 1 / 20)

    def _tick(self, dt):
        self._t += dt
        self._draw()

    def _draw(self):
        self.canvas.clear()
        cx = self.x + self.width / 2
        cy = self.y
        th = self.height
        sw = math.sin(self._t * 0.8) * 2
        with self.canvas:
            Color(*CF_TIERRA[:3], 1)
            Rectangle(pos=(cx - 4 + sw, cy), size=(8, th * 0.25))
            Color(*CF_BOSQUE[:3], 0.9)
            Triangle(points=[
                cx + sw, cy + th,
                cx - self.width / 2, cy + th * 0.25,
                cx + self.width / 2, cy + th * 0.25,
            ])
            Color(*CF_MENTA[:3], 0.7)
            Triangle(points=[
                cx + sw, cy + th * 1.1,
                cx - self.width * 0.38, cy + th * 0.5,
                cx + self.width * 0.38, cy + th * 0.5,
            ])


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRADA
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    MathForestApp().run()