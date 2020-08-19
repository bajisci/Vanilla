from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color
from kivy.storage.jsonstore import JsonStore
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.config import Config
from kivy.uix.popup import Popup
from kivy.properties import StringProperty
from kivy.utils import get_color_from_hex
import urllib.request
from functools import partial
import scrape_schema_recipe
from recipe_scrapers import scrape_me
import os.path

Config.set('input', 'mouse', 'mouse,multitouch_on_demand')
Config.set('graphics', 'height', '720')
Config.set('graphics', 'width', '1280')
Config.set('graphics', 'minimum_width', '1280')
Config.set('graphics', 'minimum_height', '720')
Config.write()

from kivy.core.window import Window
#Window.clearcolor = get_color_from_hex('FCFCFC')
#Window.bind(on_cursor_enter=lambda *__: Window.show())

class AddNewRecipe(Screen):
    
    def addRecipe(self, info):
        store = JsonStore('recipes.json')
        store.put(info['name'],
                  servings=info['servings'],
                  url=info['url'],
                  preptime=info['preptime'],
                  cooktime=info['cooktime'],
                  ingredients=info['ingredients'],
                  instructions=info['instructions'])

    def editRecipe(self, widg):
        self.ids.name.text = widg.ids.labelName.text
        self.ids.servings.text = widg.ids.labelServings.text
        self.ids.prep.text = widg.ids.labelPrep.text
        self.ids.cook.text = widg.ids.labelCook.text
        self.ids.ingred.text = widg.ids.labelIngred.text
        self.ids.instruc.text = widg.ids.labelInstruc.text


class recipeButton(Button):

    def __init__(self, info={}, **kwargs):
        super(recipeButton, self).__init__(**kwargs)
        self.details = dict(info)
        self.size_hint_y = None
        self.height = 100
        self.ids.buttonLabel.text = self.details['name']
        #self.text = info['name']
        imagePath = 'pictures/' + self.details['name'] + '.jpg'
        if os.path.exists(imagePath):
            self.ids.buttonImage.source = imagePath


class ViewRecipes(Screen):

    def generateWidgets(self):
        store = JsonStore('recipes.json')
        app = App.get_running_app()
        info = {}
        layout = ScrollGrid()
        main = ScrollMain()
        for r in store:
            info['name'] = r
            info['servings'] = store.get(r)['servings']
            info['url'] = store.get(r)['url']
            info['preptime'] = store.get(r)['preptime']
            info['cooktime'] = store.get(r)['cooktime']
            info['ingredients'] = store.get(r)['ingredients']
            info['instructions'] = store.get(r)['instructions']
            new = recipeButton(info)
            new.bind(on_press=app.root.ids.sm.get_screen('ViewSpec').receiveInfo)
            layout.add_widget(new)

        main.add_widget(layout)
        self.add_widget(main)
        main.height = main.parent.height



class ScrollMain(ScrollView):
    pass

class ScrollGrid(GridLayout):
    pass


class ViewSpecific(Screen):

    def receiveInfo(self, butt):
        app = App.get_running_app()
        self.ids.labelName.text = butt.details['name']
        self.ids.labelServings.text = butt.details['servings']
        self.ids.labelPrep.text = butt.details['preptime']
        self.ids.labelCook.text = butt.details['cooktime']
        self.ids.labelIngred.text = butt.details['ingredients']
        self.ids.labelInstruc.text = butt.details['instructions']
        imagePath = 'pictures/' + self.ids.labelName.text + '.jpg'
        if os.path.exists(imagePath):
            self.ids.recipeImage.source = imagePath
        else:
            self.ids.recipeImage.source = ''
        app.root.ids.sm.current = 'ViewSpec'

    def deleteRecipe(self, name):
        store = JsonStore('recipes.json')

        if store.exists(name):
            store.delete(name)

    def confirm(self):
        content = ConfirmPopup(text='Are you sure you want to delete this recipe?')
        popup = Popup(title='',
                      separator_height=0,
                      content=content,
                      size_hint=(None, None),
                      size=(400, 150),
                      auto_dismiss=False)
        content.ids.yes.bind(on_release=popup.dismiss)
        content.ids.no.bind(on_release=popup.dismiss)
        popup.bind(on_dismiss=partial(self.check, content))
        popup.open()

    def check(self, widg, *args):
        app = App.get_running_app()
        if widg.yes:
            self.deleteRecipe(self.ids.labelName.text)
            app.root.ids.sm.current = 'ViewRec'


class ConfirmPopup(GridLayout):
    text = StringProperty()
    yes = False


class RootWidget(BoxLayout):
    clickedButColor = (.3, 0, .8, 1)
    defaultButColor = (1, 1, 1, 1)
    info = {}

    def __init__(self, **kwargs):
        super(RootWidget, self).__init__(**kwargs)
        self.currentBut = self.ids.EnterNewBut


class importRecipe(Screen):
    def parse(self, url, *args):
        recipe = scrape_me(url)
        info = {}
        info['name'] = recipe.title()
        info['servings'] = recipe.yields()
        info['url'] = url
        info['preptime'] = '0'
        info['cooktime'] = str(recipe.total_time())
        info['ingredients'] = '\n'.join(recipe.ingredients())
        info['instructions'] = recipe.instructions()
        path = 'pictures/' + recipe.title() + '.jpg'
        opener = urllib.request.build_opener()
        opener.addheaders = [('User-agent', 'Mozilla/5.0')]
        urllib.request.install_opener(opener)
        urllib.request.urlretrieve(recipe.image(), path)
        app = App.get_running_app()
        app.root.ids.sm.get_screen('AddNew').addRecipe(info)
        app.root.ids.sm.current = 'ViewRec'
        # recipe_list = scrape_schema_recipe.scrape_url(url, python_objects=False)
        # if len(recipe_list):
        #     info = {}
        #     recipe = recipe_list[0]
        #     info['name'] = str(recipe['name'])
        #     info['servings'] = str(recipe['recipeYield'])
        #     info['url'] = url
        #     info['preptime'] = str(recipe['prepTime'])
        #     info['cooktime'] = str(recipe['totalTime'])
        #     info['ingredients'] = str(recipe['recipeIngredient'])
        #     info['instructions'] = str(recipe['recipeInstructions'])
            # app = App.get_running_app()
            # app.root.ids.sm.get_screen('AddNew').addRecipe(info)
            # app.root.ids.sm.current = 'ViewRec'
        # else:
        #     print('scrape failed')      


class VanillaApp(App):
    offwhite = get_color_from_hex('FCFCFC')
    black = get_color_from_hex('0A0A0A')
    def build(self):
        return RootWidget()


if __name__ == '__main__':
    VanillaApp().run()
