from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout


class HelloRTKApp(App):
    def build(self):
        layout = BoxLayout(orientation="vertical", padding=30)
        layout.add_widget(
            Label(
                text="[b]Hello RTK![/b]\nPython Android APK Builder",
                markup=True,
                font_size="24sp",
                halign="center",
            )
        )
        return layout


if __name__ == "__main__":
    HelloRTKApp().run()
