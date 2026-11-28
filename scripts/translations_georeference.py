"""German, Spanish, French and Russian targets for the plan georeference strings (#1041).

Russian has no fill script: its targets are entered in the ``.ts`` file when the
catalogs are updated. They are kept here so the four languages stay together.
"""

_COMMANDS = "Set plan georeference"
_REPLACE = ("This plan already has a georeference. Replace it with the location of the "
            "imported satellite picture?")
_UNDO = "Undo reverts only the georeference, not the picture or canvas size."
_UPDATE = "Update georeference?"


def _table(commands: str, replace: str, undo: str, update: str) -> dict[str, dict[str, str]]:
    return {
        "Commands": {_COMMANDS: commands},
        "GardenPlannerApp": {_REPLACE: replace, _UNDO: undo, _UPDATE: update},
    }


DE = _table(
    "Georeferenz des Plans festlegen",
    "Dieser Plan hat bereits eine Georeferenz. Soll sie durch den Standort des importierten "
    "Satellitenbilds ersetzt werden?",
    "Rückgängig macht nur die Georeferenz rückgängig, nicht das Bild oder die Leinwandgröße.",
    "Georeferenz aktualisieren?",
)
ES = _table(
    "Establecer la georreferencia del plano",
    "Este plano ya tiene una georreferencia. ¿Reemplazarla por la ubicación de la imagen de "
    "satélite importada?",
    "Deshacer solo revierte la georreferencia, no la imagen ni el tamaño del lienzo.",
    "¿Actualizar la georreferencia?",
)
FR = _table(
    "Définir la géoréférence du plan",
    "Ce plan a déjà une géoréférence. La remplacer par l’emplacement de l’image satellite "
    "importée ?",
    "Annuler ne rétablit que la géoréférence, pas l’image ni la taille du canevas.",
    "Mettre à jour la géoréférence ?",
)
RU = _table(
    "Задать геопривязку плана",
    "У этого плана уже есть геопривязка. Заменить её местоположением импортированного "
    "спутникового изображения?",
    "Отмена возвращает только геопривязку, а не изображение и не размер холста.",
    "Обновить геопривязку?",
)
