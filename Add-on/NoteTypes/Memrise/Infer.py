# This script is part of the Lt-Cards Add-on for Anki.
# Source: github.com/Eltaurus-Lt/Anki-Card-Templates
# 
# Copyright © 2026 Eltaurus
# Contact: 
#     Email: Eltaurus@inbox.lt
#     GitHub: github.com/Eltaurus-Lt
#     Anki Forums: forums.ankiweb.net/u/Eltaurus
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

import json
from ...py.utils import files


_img_extentions = (".jpg", ".gif", ".png", ".jpeg", ".webp")
_audio_extentions = (".mp3", ".wav", ".m4a", ".ogg")
_languages = json.loads(files.contents(f"Languages/aliases.json"))
_charsets = json.loads(files.contents(f"Languages/charsets.json"))
_topics = {
    "music": {"compositor", "composition"},
    "art": {"painter", "painting"},
    "literature": {},

    "astronomy": {"stars"},
    "physics": {},
    "maths": {"mathematics"},
    "chemestry": {},
    "biology": {},

    "countries": {"flag", "capital"},
    "geography": {"map", "region"},
    "history": {},

    "birds": {},
    "fish": {},
    "animals": {},
    "trees": {},
    "plants": {},

    "number systems": {},
    "memory palaces": {"memory palace"},
    "memorization": {},
    "mnemonics": {}
}


def is_img(ref):
    return ref.lower().endswith(_img_extentions)
def is_audio(ref):
    return ref.lower().endswith(_audio_extentions)


def _dict_infer(source, dict):
    source = source.lower()
    for item, aliases in dict.items():
        if item in source:
            return item
        for alias in aliases:
            if alias in source:
                return item


def Language(name):
    return _dict_infer(name, _languages)

def CourseTopic(course_name):
    # lang = Language(course_name)
    # if lang:
    #     return f"Language::{lang}"
    return _dict_infer(course_name, _topics)

def NameNoteType(course_names):
    for course_name in course_names:
        if lang := Language(course_name):
            return lang.capitalize()
    for course_name in course_names:
        if topic := CourseTopic(course_name):
            return topic.capitalize()
    return " + ".join(course_names)

def CharSet(name):
    lang = Language(name)
    if not lang:
        return ""
    return _charsets.get(lang, "")


def ExtraField(fields, exclusions = []):
    for field in fields:
        if field in exclusions or field in ["Audio", "Image", "Learnable ID"]:
            continue
        return field
    return "ー"
