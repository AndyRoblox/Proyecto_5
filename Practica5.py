from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDIconButton, MDRaisedButton
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.textfield import MDTextField
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager


class Pantalla1(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        caja = BoxLayout(orientation='vertical')

        # ---------- Barra superior ----------
        toolbar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=50,
            padding=10,
            spacing=10,
        )

        python_btn = MDIconButton(
            icon='language-python',
            on_release=lambda x: print("Python presionado")
        )

        title = MDLabel(
            text='Mi aplicación',
            halign='center',
        )

        settings_btn = MDIconButton(
            icon='cog',
            on_release=lambda x: print("Configuración presionada")
        )

        menu_btn = MDIconButton(icon='dots-vertical')

        # ---------- Menú ORIGINAL ----------
        menu = MDDropdownMenu(
            caller=menu_btn,
            items=[
                {"text": "Inicio", "on_release": lambda x="Inicio": self.accion_menu(x)},
                {"text": "Configuración", "on_release": lambda x="Configuración": self.accion_menu(x)},
                {"text": "Acerca de", "on_release": lambda x="Acerca de": self.accion_menu(x)},
            ],
            width_mult=3,
        )

        menu_btn.bind(on_release=lambda x: menu.open())

        toolbar.add_widget(python_btn)
        toolbar.add_widget(title)
        toolbar.add_widget(settings_btn)
        toolbar.add_widget(menu_btn)

        # ---------- Input ----------
        self.input_nombre = MDTextField(
            hint_text="Escribe tu nombre",
            pos_hint={"center_x": 0.5},
            size_hint_x=0.8
        )

        btn = MDRaisedButton(
            text="Enviar",
            pos_hint={"center_x": 0.5},
            on_release=self.enviar_nombre
        )

        self.aviso = MDLabel(
            text="",
            halign="center"
        )

        caja.add_widget(toolbar)
        caja.add_widget(self.input_nombre)
        caja.add_widget(btn)
        caja.add_widget(self.aviso)

        self.add_widget(caja)

    def enviar_nombre(self, instance):
        nombre = self.input_nombre.text.strip()

        if nombre == "":
            self.aviso.text = "Escribe un nombre"
            return

        self.manager.get_screen("pantalla2").mostrar_nombre(nombre)
        self.manager.current = "pantalla2"

    # ---------- Acción del menú (adaptada) ----------
    def accion_menu(self, opcion):
        print(f"Seleccionaste: {opcion}")

        if opcion == "Inicio":
            self.manager.current = "pantalla1"
        elif opcion == "Configuración":
            self.aviso.text = "Pantalla de configuración (simulada)"
        elif opcion == "Acerca de":
            self.aviso.text = "App hecha en KivyMD"


class Pantalla2(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        caja = BoxLayout(orientation='vertical')

        # ---------- Barra superior ----------
        toolbar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=50,
            padding=10,
            spacing=10,
        )

        title = MDLabel(
            text='Mensaje',
            halign='center'
        )

        menu_btn = MDIconButton(icon='dots-vertical')

        # ---------- MISMO menú ----------
        menu = MDDropdownMenu(
            caller=menu_btn,
            items=[
                {"text": "Inicio", "on_release": lambda x="Inicio": self.accion_menu(x)},
                {"text": "Configuración", "on_release": lambda x="Configuración": self.accion_menu(x)},
                {"text": "Acerca de", "on_release": lambda x="Acerca de": self.accion_menu(x)},
            ],
            width_mult=3,
        )

        menu_btn.bind(on_release=lambda x: menu.open())

        toolbar.add_widget(title)
        toolbar.add_widget(menu_btn)

        # ---------- Contenido ----------
        self.label = MDLabel(
            text="",
            halign="center"
        )

        btn = MDRaisedButton(
            text="Regresar",
            pos_hint={"center_x": 0.5},
            on_release=self.regresar
        )

        caja.add_widget(toolbar)
        caja.add_widget(self.label)
        caja.add_widget(btn)

        self.add_widget(caja)

    def mostrar_nombre(self, nombre):
        self.label.text = f"Hola {nombre}"

    def regresar(self, instance):
        self.manager.current = "pantalla1"

    def accion_menu(self, opcion):
        print(f"Seleccionaste: {opcion}")

        if opcion == "Inicio":
            self.manager.current = "pantalla1"
        elif opcion == "Configuración":
            self.label.text = "Configuración (simulada)"
        elif opcion == "Acerca de":
            self.label.text = "App hecha en KivyMD"


class MyApp(MDApp):
    def build(self):
        sm = ScreenManager()

        sm.add_widget(Pantalla1(name="pantalla1"))
        sm.add_widget(Pantalla2(name="pantalla2"))

        return sm


if __name__ == "__main__":
    MyApp().run()