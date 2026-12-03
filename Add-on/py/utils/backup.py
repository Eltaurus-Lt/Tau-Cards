# This script is part of the Tau Cards Add-on for Anki.
# Source: github.com/Eltaurus-Lt/Tau-Cards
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

import os
from aqt import mw

from . import files

def _backup_dir():
    return mw.pm.backupFolder()

_prefix = "backup-"

def create(name = ""):
    if not mw.col or not (backup_dir := _backup_dir()):
        return None

    prior_backups = files.file_list(".colpkg", backup_dir)

    try:
        if not mw.col.create_backup(
            backup_folder=backup_dir,
            force=True,
            wait_for_completion=True,
        ):
            return True # no new backup created - there are no differences since the last one
    except:
        return False # backup creation failure

    post_backups = files.file_list(".colpkg", backup_dir)
    if not (new_backups := [f for f in (post_backups - prior_backups) if f.startswith(_prefix)]):
        return True

    before_rename = f"{new_backups[0]}.colpkg"
    if not name:
        return before_rename
    after_rename = before_rename[:len(_prefix)] + name + ".colpkg" #  + "-" + before_rename[len(_prefix):]

    before_path = os.path.join( backup_dir, before_rename )
    after_path = os.path.join( backup_dir, after_rename )
    os.replace(before_path, after_path)  # overwrites on collision

    return after_rename


# do not use (corrupts collection on the second callback)
# def collection(name, with_media = False):
#     if not mw.col or not (backup_dir := _backup_dir()):
#         return None

#     file_name = f"{_prefix}{name}.colpkg"
#     path =  os.path.join(backup_dir, file_name )
#     if os.path.exists(path):
#         os.remove(path)  # export_collection_package requires no protection from collisions

#     mw.col.export_collection_package(
#         out_path=path,
#         include_media=with_media,
#         legacy=False,
#     )
#     return file_name