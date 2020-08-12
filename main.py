from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.label import Label
from kivy.graphics import Color
from kivy.storage.jsonstore import JsonStore
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.config import Config

# AddNew = 'AddNew'
# ViewRec = 'ViewRec'

Config.set('graphics', 'height', '720')
Config.set('graphics', 'width', '1280')
Config.set('graphics', 'minimum_width', '1280')
Config.set('graphics', 'minimum_height', '720')


class AddNewRecipe(Screen):
    store = JsonStore('recipes.json')

    def addRecipe(self, name, serving, site, prep, cook, ingred, instruc):
        self.store.put(name,
                       servings=serving,
                       url=site,
                       preptime=prep,
                       cooktime=cook,
                       ingredients=ingred,
                       instructions=instruc)


class ViewRecipes(Screen):
    pass



class RootWidget(BoxLayout):
    pass

    


class VanillaApp(App):
    def build(self):
        return RootWidget()


if __name__ == '__main__':
    VanillaApp().run()
