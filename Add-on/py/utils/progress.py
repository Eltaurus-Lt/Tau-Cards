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

from aqt import mw
import time

_prev_time = 0.0
_label_global = ""
_count_global = 0
_max_global = 1
_label = ""
_count = 0
_max = 1


def _check_time(force = False):
    global _prev_time
    min_dt = .1
    
    _time = time.monotonic()
    if _time - _prev_time > min_dt or force:
        _prev_time = _time
        return True
    return False

def start(label = None, title = "Progress..."):
    _check_time(True)

    mw.progress.start(
        max=10000,
        label=label,
        title=title,
        immediate=True,
    )
    mw.app.processEvents()


def update(value, label = None, force = False):
    if not _check_time(): return

    mw.progress.update(
            label=label,
            value=int(value*10000),
            max=10000,
        )
    mw.app.processEvents()
    # if mw.progress.want_cancel():
    #     break

def count(label = "", inc = 1, to = None):
    global _label, _count, _max
    if label:
        _label = label
    if force := to is not None:
        _max = to
        _count = 0
    else:
        _count += inc
    if _max > 0:
        update(label = f"{_label}: {_count}/{_max}", value = _count / _max, force = force)


def update_title(title):
    # if not _check_time(): return

    mw.progress.set_title(title)
    mw.app.processEvents()

def countGlobal(label = "", inc = 1, to = None):
    global _label_global, _count_global, _max_global
    if label:
        _label_global = label
    if to is not None:
        _max_global = to
        _count_global = 0
    else:
        _count_global += inc
    if _max_global > 0:
        update_title(f"{_label_global}: {_count_global}/{_max_global}")
    # mw.app.processEvents()

def stage(label):
    # todo
    ...
        
def stop():
    mw.progress.finish()
    