from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.dropdown import DropDown
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.graphics import Color
from kivy.storage.jsonstore import JsonStore
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.config import Config
from kivy.uix.popup import Popup
from kivy.properties import StringProperty
from kivy.properties import ObjectProperty
from kivy.properties import ListProperty
from kivy.properties import DictProperty
from kivy.utils import get_color_from_hex
import urllib.request
from urllib.parse import urlparse
import datetime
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
#Window.bind(on_cursor_enter=lambda *__: Window.show())


class AddNewRecipe(Screen):
    details = DictProperty()

    def addRecipe(self, info):
        store = JsonStore('recipes.json')
        store.put(info['name'],
                  servings=info['servings'],
                  url=info['url'],
                  preptime=info['preptime'],
                  cooktime=info['cooktime'],
                  ingredients=info['ingredients'],
                  instructions=info['instructions'],
                  date=info['date'])
        app = App.get_running_app()
        new = recipeButton(info)
        app.root.ids.sm.get_screen('ViewRec').layout.add_widget(new)

    def editRecipe(self, info):
        self.ids.name.text = info['name']
        self.ids.servings.text = info['servings']
        self.ids.prep.text = info['preptime']
        self.ids.cook.text = info['cooktime']
        self.ids.ingred.text = info['ingredients']
        self.ids.instruc.text = info['instructions']
        self.ids.url.text = info['url']


class recipeButton(Button):

    def __init__(self, info={}, **kwargs):
        super(recipeButton, self).__init__(**kwargs)
        app = App.get_running_app()
        self.details = dict(info)
        self.size_hint_y = None
        self.height = 100
        self.background_color = app.offwhite
        self.background_normal = ''
        self.background_down = ''
        self.ids.buttonLabel.text = self.details['name']
        self.bind(on_press=app.root.ids.sm.get_screen('ViewSpec').receiveInfo)

        imagePath = 'pictures/' + self.details['name'] + '.jpg'

        if os.path.exists(imagePath):
            self.ids.buttonImage.source = imagePath
        else:
            self.ids.buttonImage.source = app.noImage


class SpinnerOptions(SpinnerOption):
    def __init__(self, **kwargs):
        super(SpinnerOptions, self).__init__(**kwargs)
        app = App.get_running_app()
        self.background_normal = ''
        self.background_color = app.buttYellow
        self.color = app.black


class sortSpinner(Spinner):
    def __init__(self, **kwargs):
        super(sortSpinner, self).__init__(**kwargs)
        self.option_cls = SpinnerOptions


class ViewRecipes(Screen):
    notShownButtons = ListProperty()

    def __init__(self, info={}, **kwargs):
        super(ViewRecipes, self).__init__(**kwargs)
        self.layout = ScrollGrid()
        self.main = ScrollMain()

    def generateButtons(self):
        store = JsonStore('recipes.json')
        info = {}
        for r in store:
            if r:
                info['name'] = r
                info['servings'] = store.get(r)['servings']
                info['url'] = store.get(r)['url']
                info['preptime'] = store.get(r)['preptime']
                info['cooktime'] = store.get(r)['cooktime']
                info['ingredients'] = store.get(r)['ingredients']
                info['instructions'] = store.get(r)['instructions']
                info['date'] = store.get(r)['date']
                new = recipeButton(info)
                self.layout.add_widget(new)

        self.main.add_widget(self.layout)
        self.ids.mainGrid.add_widget(self.main)
        self.main.height = self.main.parent.height

    def deleteRecipe(self, butt):
        store = JsonStore('recipes.json')
        if store.exists(butt.details['name']):
            store.delete(butt.details['name'])

        self.layout.remove_widget(butt)

    def sortButtons(self, value):

        key = ''
        way = False
        if value == 'Name':
            key = 'name'
        elif value == 'Newest':
            key = 'date'
            way = True
        elif value == 'Oldest':
            key = 'date'
        elif value == 'URL Name':
            key = 'url'
            way = True

        if key:
            buttons = self.layout.children[:]
            self.layout.clear_widgets()
            buttons.sort(key=lambda x: x.details[key].lower(), reverse=way)
            for button in buttons:
                self.layout.add_widget(button)

    def search(self, text):
        buttons = list(self.layout.children)
        if self.notShownButtons:
            buttons += self.notShownButtons
            self.notShownButtons.clear()
        self.layout.clear_widgets()
        words = text.lower().split()

        for button in buttons:
            for word in words:
                allWordsFound = True
                if button.details['name'].lower().find(word) == -1 and \
                   button.details['ingredients'].lower().find(word) == -1:
                    allWordsFound = False
                    break
            if allWordsFound:
                self.layout.add_widget(button)
            else:
                self.notShownButtons.append(button)

    def restoreButtons(self):
        if self.notShownButtons:
            for button in self.notShownButtons:
                self.layout.add_widget(button)
            self.sortButtons(self.ids.sortSpin.text)
            self.notShownButtons.clear()

    

class ScrollMain(ScrollView):
    pass


class ScrollGrid(GridLayout):
    pass


class ViewSpecific(Screen):
    details = DictProperty()
    theButton = ObjectProperty()

    def receiveInfo(self, butt):
        app = App.get_running_app()
        info = butt.details
        self.details = dict(info)
        self.theButton = butt
        
        name = ''
        if app.url_validator(info['url']):
            name = '[u][ref=' + info['name'] + ']' + info['name'] + '[/ref][/u]'
        else:
            name = info['name']

        self.ids.labelName.text = name
        self.ids.labelServings.text = info['servings']
        self.ids.labelPrep.text = info['preptime']
        self.ids.labelCook.text = info['cooktime']
        self.ids.labelIngred.text = info['ingredients']
        self.ids.labelInstruc.text = info['instructions']

        imagePath = 'pictures/' + info['name'] + '.jpg'
        if os.path.exists(imagePath):
            self.ids.recipeImage.source = imagePath
        else:
            self.ids.recipeImage.source = app.noImage
        app.root.ids.sm.current = 'ViewSpec'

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
            app.root.ids.sm.get_screen('ViewRec').deleteRecipe(self.theButton)
            app.root.ids.sm.current = 'ViewRec'


class ConfirmPopup(GridLayout):
    text = StringProperty()
    yes = False


class RootWidget(BoxLayout):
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

        cooktime = ''
        cookminutes = recipe.total_time()
        if cookminutes > 0:
            hours = cookminutes // 60
            if hours:
                if hours > 1:
                    cooktime += str(hours) + ' hours '
                else:
                    cooktime += str(hours) + ' hour '
            remainMin = cookminutes % 60
            if remainMin:
                if remainMin > 1:
                    cooktime += str(remainMin) + ' minutes'
                else:
                    cooktime += str(remainMin) + ' minute'

        info['cooktime'] = cooktime
        info['ingredients'] = '\n'.join(recipe.ingredients())
        info['instructions'] = '\n\n'.join(recipe.instructions().split('\n'))
        path = 'pictures/' + recipe.title() + '.jpg'
        opener = urllib.request.build_opener()
        opener.addheaders = [('User-agent', 'Mozilla/5.0')]
        urllib.request.install_opener(opener)
        urllib.request.urlretrieve(recipe.image(), path)
        app = App.get_running_app()
        app.root.ids.sm.get_screen('AddNew').editRecipe(info)
        app.root.ids.sm.current = 'AddNew'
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
    blue = get_color_from_hex('718A9C')
    buttYellow = get_color_from_hex('FFF7D4')
    noImage = 'graphics/no_image.png'

    def build(self):
        self.icon = 'graphics/vanilla_B4.png'

        return RootWidget()

    def on_start(self):
        self.root.ids.sm.get_screen('ViewRec').generateButtons()

    def url_validator(self, url):
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc, result.path])
        except:
            return False

    def restoreFocus(self, widg, *ignore):
        widg.focus = True

if __name__ == '__main__':
    VanillaApp().run()
