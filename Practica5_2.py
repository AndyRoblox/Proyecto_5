from kivymd.app import MDApp
from kivymd.uix.screen import Screen
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDIconButton
from kivymd.uix.menu import MDDropdownMenu
from kivy.uix.boxlayout import BoxLayout


class MyApp(MDApp):
    def build(self):
        screen = Screen()

        # ---------- Barra superior simulada ----------
        toolbar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=50,
            padding=10,
            spacing=10,
        )

        # Botón Python (izquierda)
        python_btn = MDIconButton(
            icon='language-python',
            on_release=lambda x: print("Python presionado")
        )

        # Título
        title = MDLabel(
            text='Mi aplicación',
            halign='center',
            valign='middle',
        )
        caja = BoxLayout (orientation='vertical')
        

        # Botón Configuración (derecha)
        settings_btn = MDIconButton(
            icon='cog',
            on_release=lambda x: print("Configuración presionada")
        )

        # Botón del menú (derecha)
        menu_btn = MDIconButton(icon='dots-vertical')

        # ---------- Menú desplegable ----------
        menu = MDDropdownMenu(
            caller=menu_btn,
            items=[
                {"text": "Inicio", "on_release": lambda x="Bienvenido a Inicio": self.incio(x)},
                {"text": "Configuración", "on_release": lambda x="Bienvenido a Configuración": self.incio(x)},
                {"text": "Acerca de", "on_release": lambda x="Bienvenido a Acerca de": self.incio(x)},
            ],
            width_mult=3,
        )

        menu_btn.bind(on_release=lambda x: menu.open())

        # ---------- Agregar botones a la barra ----------
        toolbar.add_widget(python_btn)
        toolbar.add_widget(title)
        toolbar.add_widget(settings_btn)
        toolbar.add_widget(menu_btn)

        # Label principal
        self.label = MDLabel(
            text="Bienvenido a mi aplicación",
            halign="center",
            pos_hint={"center_y": 0.5},
        )

        # Agregar al screen
        caja.add_widget(toolbar)
        caja.add_widget(self.label)

        screen.add_widget(caja)

        return screen

    def menu_callback(self, menu, text):
        print(f"Seleccionaste: {text}")
        menu.dismiss()

    def incio(self,x):
        self.label.text = x
        print(f"Acción registrada en terminal: {x}")
    
if __name__ == "__main__":
    MyApp().run()