"""German, Spanish, French and Russian names of the Arizona lower-desert species.

The common names in ``plant_species.json`` are translatable keys (context
``GalleryData``, binding ``bundled_names``). ``DE``, ``ES`` and ``FR`` are merged by
``fill_translations.py``, ``fill_spanish_translations.py`` and ``fill_french_translations.py``; Russian has no fill
script, so ``python scripts/translations_species_az.py`` writes ``RU`` into the
Russian catalogue (run it after ``update_translations.py``).
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# source name: (German, Spanish, Russian)
_NAMES = {
    "Pomegranate": ("Granatapfel", "Granado", "Гранат"),
    "Date Palm": ("Dattelpalme", "Palmera datilera", "Финиковая пальма"),
    "Jujube": ("Jujube", "Azufaifo", "Зизифус (унаби)"),
    "Loquat": ("Wollmispel", "Níspero japonés", "Локва"),
    "Grapefruit Tree": ("Grapefruitbaum", "Toronjo", "Грейпфрутовое дерево"),
    "Lime Tree": ("Limettenbaum", "Limero", "Лаймовое дерево"),
    "Mandarin Tree": ("Mandarinenbaum", "Mandarino", "Мандариновое дерево"),
    "Apricot Tree": ("Aprikosenbaum", "Albaricoquero", "Абрикос"),
    "Grape Vine": ("Weinrebe", "Vid", "Виноградная лоза"),
    "Velvet Mesquite": ("Samt-Mesquite", "Mezquite aterciopelado", "Бархатный мескит"),
    "Prickly Pear": ("Feigenkaktus", "Chumbera", "Опунция"),
    "Saguaro": ("Saguaro", "Saguaro", "Сагуаро"),
    "Tipu Tree": ("Tipubaum", "Tipa", "Типуана"),
    "Orchid Tree": ("Orchideenbaum", "Árbol orquídea", "Орхидейное дерево"),
    "Neem": ("Niembaum", "Nim", "Ним"),
    "Oleander": ("Oleander", "Adelfa", "Олеандр"),
    "Blue Palo Verde": ("Blauer Palo Verde", "Palo verde azul", "Паловерде голубой"),
    "Desert Ironwood": ("Wüsten-Eisenholz", "Palo fierro", "Пустынное железное дерево"),
    "Sweet Acacia": ("Süße Akazie", "Acacia aromática", "Акация Фарнеза"),
    "Desert Willow": ("Wüstenweide", "Sauce del desierto", "Пустынная ива"),
    "Mexican Fan Palm": ("Mexikanische Fächerpalme", "Palmera mexicana de abanico", "Мексиканская веерная пальма"),
    "Texas Sage": ("Texas-Salbei", "Salvia de Texas", "Техасский лейкофиллум"),
    "Red Bird of Paradise": ("Roter Paradiesvogelstrauch", "Ave del paraíso roja", "Цезальпиния прекраснейшая"),
    "Yellow Bells": ("Gelbe Trompetenblume", "Tronadora", "Текома стойкая"),
    "Bougainvillea": ("Bougainvillea", "Bugambilia", "Бугенвиллея"),
    "Red Yucca": ("Rote Yucca", "Yuca roja", "Красная юкка"),
    "Century Plant": ("Amerikanische Agave", "Agave americana", "Агава американская"),
    "Parry Agave": ("Parrys Agave", "Agave de Parry", "Агава Парри"),
    "Aloe Vera": ("Echte Aloe", "Aloe vera", "Алоэ вера"),
    "Creosote Bush": ("Kreosotbusch", "Gobernadora", "Креозотовый куст"),
    "Jojoba": ("Jojoba", "Jojoba", "Жожоба"),
    "Brittlebush": ("Brittlebush", "Incienso", "Энцелия мучнистая"),
    "Golden Barrel Cactus": ("Goldkugelkaktus", "Cacto barril dorado", "Эхинокактус Грузона"),
    "Lantana": ("Wandelröschen", "Lantana", "Лантана"),
    "Moringa": ("Meerrettichbaum", "Moringa", "Моринга"),
    "Okra": ("Okra", "Okra", "Окра"),
    "Cowpea": ("Augenbohne", "Caupí", "Коровий горох"),
    "Tepary Bean": ("Tepary-Bohne", "Frijol tépari", "Фасоль тепари"),
    "Roselle": ("Roselle", "Flor de Jamaica", "Роселла"),
    "Jicama": ("Jicama", "Jícama", "Джикама"),
    "Mustard Greens": ("Blattsenf", "Hojas de mostaza", "Листовая горчица"),
    "Butternut Squash": ("Butternut-Kürbis", "Calabaza butternut", "Тыква баттернат"),
}

DE = {"GalleryData": {k: v[0] for k, v in _NAMES.items()}}
ES = {"GalleryData": {k: v[1] for k, v in _NAMES.items()}}
RU = {"GalleryData": {k: v[2] for k, v in _NAMES.items()}}

# French names, by source name (kept apart from ``_NAMES`` so the three older columns stay as shipped).
_FR_NAMES = {
    "Neem": "Margousier",
    "Pomegranate": "Grenadier",
    "Date Palm": "Palmier dattier",
    "Jujube": "Jujubier",
    "Loquat": "Néflier du Japon",
    "Grapefruit Tree": "Pamplemoussier",
    "Lime Tree": "Limettier",
    "Mandarin Tree": "Mandarinier",
    "Apricot Tree": "Abricotier",
    "Grape Vine": "Vigne",
    "Velvet Mesquite": "Mesquite velouté",
    "Prickly Pear": "Figuier de Barbarie",
    "Saguaro": "Saguaro",
    "Tipu Tree": "Tipuana",
    "Orchid Tree": "Arbre orchidée",
    "Oleander": "Laurier-rose",
    "Blue Palo Verde": "Palo verde bleu",
    "Desert Ironwood": "Bois de fer du désert",
    "Sweet Acacia": "Acacia de Farnèse",
    "Desert Willow": "Saule du désert",
    "Mexican Fan Palm": "Palmier éventail du Mexique",
    "Texas Sage": "Sauge du Texas",
    "Red Bird of Paradise": "Oiseau de paradis rouge",
    "Yellow Bells": "Clochettes jaunes",
    "Bougainvillea": "Bougainvillée",
    "Red Yucca": "Yucca rouge",
    "Century Plant": "Agave d’Amérique",
    "Parry Agave": "Agave de Parry",
    "Aloe Vera": "Aloe vera",
    "Creosote Bush": "Créosotier",
    "Jojoba": "Jojoba",
    "Brittlebush": "Encelia farineux",
    "Golden Barrel Cactus": "Coussin de belle-mère",
    "Lantana": "Lantanier",
    "Moringa": "Moringa",
    "Okra": "Gombo",
    "Cowpea": "Niébé",
    "Tepary Bean": "Haricot tépari",
    "Roselle": "Roselle",
    "Jicama": "Jicama",
    "Mustard Greens": "Moutarde en feuilles",
    "Butternut Squash": "Courge butternut",
}
FR = {"GalleryData": dict(_FR_NAMES)}

_RU_TS = (
    Path(__file__).resolve().parents[1]
    / "src/open_garden_planner/resources/translations/open_garden_planner_ru.ts"
)


def fill_russian(path: Path = _RU_TS) -> int:
    """Write ``RU`` into the Russian catalogue; return how many entries were set."""
    tree = ET.parse(path)
    filled = 0
    for context in tree.getroot().findall("context"):
        name = context.find("name")
        if name is None or name.text not in RU:
            continue
        table = RU[name.text]
        for message in context.findall("message"):
            source = message.find("source")
            translation = message.find("translation")
            if source is None or translation is None or source.text not in table:
                continue
            translation.text = table[source.text or ""]
            translation.attrib.pop("type", None)
            filled += 1
    ET.indent(tree, space="    ")
    path.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE TS>\n'
        + ET.tostring(tree.getroot(), encoding="unicode")
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return filled


if __name__ == "__main__":
    print(f"filled {fill_russian()} Russian entries")
    sys.exit(0)
