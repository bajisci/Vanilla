class Schema():
    servings = "recipeYield"
    name = "name"
    prep = "prepTime"
    cook = "cookTime"
    total = "totalTime"
    ingred = "recipeIngredient"
    instruct = "recipeInstructions"
    image = "image"
    url = "url"
    date = "date"

class HexColor():
    blue = "718A9C"
    grey = "707070"
    yellow = "FFF7D4"
    black = "0A0A0A"
    offwhite = "FCFCFC"

class Screens():
    ViewRecipes = "ViewRec"
    ViewSpecific = "ViewSpec"
    Import = "import"
    AddNew = "AddNew"


class MeasSys():
    US = "US"
    metric = "Metric"
    default = "Default"


class Convert():
    # Volume to metric
    toMetric = {}
    toImperial = {}
    toMetric["teaspoon"] = (4.92892159, "ml")
    toMetric["tablespoon"] = (14.7867648, "ml")
    toMetric["tbsp"] = (14.7867648, "ml")
    toMetric["fluid ounce"] = (29.5735, "ml")
    toMetric["cup"] = (236.588, "ml")
    toMetric["pint"] = (473.176, "ml")
    toMetric["quart"] = (0.946353, "l")
    toMetric["qt"] = (0.946353, "l")
    toMetric["gallon"] = (3.78541, "l")

    # weight to metric
    toMetric["ounce"] = (28.34952, "g")
    toMetric["oz"] = (28.34952, "g")
    toMetric["pound-mass"] = (0.453592, "kg")
    toMetric["lb"] = (0.453592, "kg")

    # volume to US imperial
    toImperial["milliliter"] = (0.067628, "tbsp")
    toImperial["ml"] = (0.067628, "tbsp")
    toImperial["liter"] = (1.05669, "qt")
    toImperial["litre"] = (1.05669, "qt")
    toImperial["l"] = (1.05669, "qt")

    # weight to US imperial
    toImperial["gram"] = (0.03527396195, "oz")
    toImperial["g"] = (0.03527396195, "oz")
    toImperial["kilogram"] = (2.20462262185, "lb")
    toImperial["kg"] = (2.20462262185, "lb")
