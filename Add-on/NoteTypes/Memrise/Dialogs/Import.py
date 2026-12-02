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

import webbrowser

from aqt.qt import *
from PyQt6 import QtCore, QtWidgets, QtGui
from ....py.Dialogs import *

from .. import utils
from ....py.utils import files

# from aqt.utils import tooltip
# from ....py.utils import console

class MemriseImportSettings(QDialog):
    def toggleCellCheckbox(self, cellWidget):
        if cellWidget:
            checkbox = cellWidget.findChild(QCheckBox)
            if checkbox:
                checkbox.setChecked(not checkbox.isChecked())

    def setHeadersWithTooltips(self, table, headersWithTooltips):
        for i, (header, tooltip) in enumerate(headersWithTooltips):
            header_widget = QTableWidgetItem(header)
            if tooltip is not None:
                header_widget.setToolTip(tooltip)
            table.setHorizontalHeaderItem(i, header_widget)


    def courseWidget(self, row):
        return self.coursesTable.cellWidget(row, 0)

    def noteTypeWidget(self, row):
        return self.coursesTable.cellWidget(row, 1)

    def NTisNew(self, row):
        return self.coursesTable.cellWidget(row, 1).currentIndex() < len(self.courseTabs)

    def themeWidget(self, row):
        return self.coursesTable.cellWidget(row, 2)

    def toggleWidget(self, row):
        return self.coursesTable.cellWidget(row, 3).findChild(QCheckBox)


    def switch_NT(self):
        # determine row
        for r in range(len(self.courseTabs)):
            if self.noteTypeWidget(r) == self.sender():
                break

        # disable theme selection for preexisting NTs
        if not self.NTisNew(r):
            self.noteTypeWidget(r).setEditable(False)
            self.themeWidget(r).setEnabled(False)
            return
        self.noteTypeWidget(r).setEditable(True)
        self.noteTypeWidget(r).lineEdit().textEdited.connect(self.rename_NT)
        self.themeWidget(r).setEnabled(True)
        
        # find same NT
        rC = 0
        while rC < len(self.courseTabs):
            if self.noteTypeWidget(r).currentText() == self.noteTypeWidget(rC).currentText() and rC != r:
                break
            rC += 1

        if rC == len(self.courseTabs):
            return
        # sync theme setting
        self.themeWidget(r).setCurrentIndex(self.themeWidget(rC).currentIndex())

    def rename_NT(self):
        # determine row
        for r in range(len(self.courseTabs)):
            if self.noteTypeWidget(r).lineEdit() == self.sender():
                break

        index = self.noteTypeWidget(r).currentIndex()
        for rC in range(len(self.courseTabs)):
            self.noteTypeWidget(rC).setItemText(index, self.noteTypeWidget(r).currentText())

    def switch_theme(self):
        # determine row
        for r in range(len(self.courseTabs)):
            if self.themeWidget(r) == self.sender():
                break

        for rC in range(len(self.courseTabs)):
            if (
                not self.themeWidget(rC) == self.sender()
                and self.noteTypeWidget(rC).currentIndex() == self.noteTypeWidget(r).currentIndex()
            ):
                self.themeWidget(rC).setCurrentIndex(self.themeWidget(r).currentIndex())

    def course_toggle(self, state):
        # determine row
        for r in range(len(self.courseTabs)):
            if self.toggleWidget(r) == self.sender():
                break

        if state:
            self.courseWidget(r).setEnabled(True)
            self.noteTypeWidget(r).setEnabled(True)
            if self.NTisNew(r):
                self.themeWidget(r).setEnabled(True)
        else:
            self.courseWidget(r).setEnabled(False)
            self.noteTypeWidget(r).setEnabled(False)
            self.themeWidget(r).setEnabled(False)




    def add_courseRow(self, path):
        row = self.coursesTable.rowCount()
        self.coursesTable.setRowCount(row + 1)

        course = QLabel(path)
        self.coursesTable.setCellWidget(row, 0, course)

        noteType_drop = NoScrollComboBox()
        noteType_drop.addItems([f"(auto {n+1})" for n in range(len(self.courseTabs))])
        noteType_drop.insertSeparator(noteType_drop.count())
        noteType_drop.addItems([m["name"] for m in self.models])
        noteType_drop.setCurrentIndex(row)
        self.coursesTable.setCellWidget(row, 1, noteType_drop)

        noteType_drop.setEditable(True)
        noteType_drop.view().setMinimumWidth(
            noteType_drop.view().sizeHintForColumn(0) # full-width dropdown
        )
        noteType_drop.lineEdit().textEdited.connect(self.rename_NT)
        noteType_drop.currentIndexChanged.connect(self.switch_NT)

        theme_drop = NoScrollComboBox()
        theme_drop.addItems(self.themes)
        theme_drop.setCurrentIndex(utils.default_theme(self.themes))
        self.coursesTable.setCellWidget(row, 2, theme_drop)

        theme_drop.currentIndexChanged.connect(self.switch_theme)

        import_checkbox = QCheckBox()
        import_checkbox.setChecked(True)
        checkbox_cell = QWidget()
        checkbox_layout = QHBoxLayout()
        checkbox_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        checkbox_layout.setContentsMargins(0, 0, 0, 0)
        checkbox_cell.setLayout(checkbox_layout)
        checkbox_layout.addWidget(import_checkbox)
        self.coursesTable.setCellWidget(row, 3, checkbox_cell)

        import_checkbox.stateChanged.connect(self.course_toggle)


    def __init__(self, courses):
        super().__init__()

        self.setStyleSheet("""
            QHeaderView::section:horizontal { padding: 0; }
            QHeaderView::section:vertical { padding: 7px; }
            QTableCornerButton::section { background: #febd11; }
            QTableWidget::item {  }
            QCheckBox { padding-left: 7px; }
            QToolTip {  }
            QHeaderView::section { 
                color: #29374a; 
                background: #febd11; 
                font-weight: bold; 
                font-size: 15px; 
            }
        """)

        self.tableButtonStyleSheet = """
            QPushButton {
                padding-left: 0px;
                padding-right: 0px;
            }
        """

        self.models = [m for m in mw.col.models.all() if m["type"] == 0] # non cloze or image-occlusion note types
        self.themes = utils.list_themes()

        ## Widgets

        self.setWindowTitle("Memrise Course Import")
        self.setWindowIcon(QtGui.QIcon(files.icon("mem-import.ico")))
        coursesLable = QLabel("Courses")
        font_metrics = QFontMetrics(coursesLable.font())
        lh = font_metrics.lineSpacing()
        self.setMinimumWidth(35 * lh)
        self.resize(42 * lh, self.height())

        # Main table
        self.coursesTable = QTableWidget(0, 4)
        self.setHeadersWithTooltips(self.coursesTable, [
            ("Course", None),
            ("Note Type", None),
            ("Theme", None),
            ("Import", None)
            ])
        self.coursesTable.horizontalHeader().setMinimumSectionSize(2 * lh)
        self.coursesTable.setSelectionMode(QtWidgets.QTableWidget.SelectionMode.NoSelection)
        self.coursesTable.cellClicked.connect(lambda r, c: self.toggleCellCheckbox(self.coursesTable.cellWidget(r, c)))
        self.coursesTable.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        self.coursesTable.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.coursesTable.setHorizontalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)


        headerMaster = self.coursesTable.horizontalHeader()
        self.coursesTable.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        headerMaster.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.coursesTable.setColumnWidth(1, int(8 * lh))
        self.coursesTable.setColumnWidth(2, int(5.5 * lh))
        self.coursesTable.setColumnWidth(3, int(3.5 * lh))
        headerMaster.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Interactive)
        headerMaster.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeMode.Fixed)
        headerMaster.setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeMode.Fixed)
        headerMaster.setMinimumSectionSize(3 * lh)
        headerMaster.setMaximumSectionSize(15 * lh)

        # tests group
        self.audioTests_checkbox = QCheckBox()
        self.audioTests_checkbox.setChecked(True)
        self.typingTests_checkbox = QCheckBox()
        self.typingTests_checkbox.setChecked(True)
        self.multichoiceTests_checkbox = QCheckBox()
        self.multichoiceTests_checkbox.setChecked(True)
        self.tappingTests_checkbox = QCheckBox()
        self.tappingTests_checkbox.setChecked(False)

        self.scheduling_checkbox = QCheckBox()
        self.scheduling_checkbox.setChecked(True)
        self.media_checkbox = QCheckBox()
        self.media_checkbox.setChecked(True)
        self.meta_checkbox = QCheckBox()
        self.meta_checkbox.setChecked(True)

        # multiple choice filling
        self.choices_drop = QComboBox()
        self.choices_drop.addItems(["Leave empty", "Import", "Fill", "Import + Fill", "Import + Fill empty"])
        self.choices_drop.setCurrentIndex(4)

        # reverse tests
        self.reverse_drop = QComboBox()
        self.reverse_drop.addItems(["Auto flagged", "All", "Flag-enabled", "Flag-disabled", "Suspend"])
        self.reverse_drop.setCurrentIndex(0)

        # decks group
        self.subdecks_checkbox = QCheckBox()
        self.subdecks_checkbox.setChecked(True)
        self.levels_drop = QComboBox()
        self.levels_drop.addItems(["ー", "Subdecks", "Tags", "Subdecks + Tags"])
        self.levels_drop.setCurrentIndex(2)

        # languages group
        self.keyboard_drop = QComboBox()
        self.keyboard_drop.addItems(["Leave empty", "Autofill"])
        self.keyboard_drop.setCurrentIndex(1)


        ## Layout

        layout = QVBoxLayout()
        self.setLayout(layout)

        # layout.addWidget(coursesLable)
        layout.addWidget(self.coursesTable)

        importOptions_group = QGroupBox("Import:")
        importOptions_layout = QVBoxLayout()
        importOptions_group.setLayout(importOptions_layout)
        layout.addWidget(importOptions_group)

        data_row = QHBoxLayout()
        data_row.addWidget(QLabel("Learning progress")) 
        data_row.addWidget(self.scheduling_checkbox)
        data_row.addSpacing(1 * lh)
        data_row.addWidget(QLabel("Media"))
        data_row.addWidget(self.media_checkbox)
        data_row.addSpacing(1 * lh)
        data_row.addWidget(QLabel("Metadata")) # description, thumbnails
        data_row.addWidget(self.meta_checkbox)
        data_row.addStretch()
        importOptions_layout.addLayout(data_row)


        tests_group = QGroupBox("Tests")
        # todo tooltip : at least 1 typing-tapping should be enabled, applicable to newly created note types only
        tests_layout = QVBoxLayout()
        tests_group.setLayout(tests_layout)
        layout.addWidget(tests_group)

        tests_row = QHBoxLayout()
        tests_row.addWidget(QLabel("Typing"))
        tests_row.addWidget(self.typingTests_checkbox)
        tests_row.addSpacing(1 * lh)
        tests_row.addWidget(QLabel("Multiple Choice"))
        tests_row.addWidget(self.multichoiceTests_checkbox)
        tests_row.addSpacing(1 * lh)
        tests_row.addWidget(QLabel("Tapping"))
        tests_row.addWidget(self.tappingTests_checkbox)
        tests_row.addSpacing(1 * lh)
        div = QFrame()
        div.setFrameShape(QFrame.Shape.VLine)
        div.setFrameShadow(QFrame.Shadow.Sunken)
        tests_row.addWidget(div)
        tests_row.addSpacing(1 * lh)
        tests_row.addWidget(QLabel("Audio Questions"))
        tests_row.addWidget(self.audioTests_checkbox)
        tests_row.addStretch()
        tests_layout.addLayout(tests_row)

        # ▼ Advanced
        adv_toggle = QToolButton(text="  ▸ Advanced", checkable=True, autoRaise=True)
        adv_padding = 8
        BASE_STYLE = "QToolButton { border: none; background: transparent; font-weight: bold;"
        adv_toggle.setStyleSheet(f"{BASE_STYLE} padding-bottom: {adv_padding}px; }}")
        layout.addWidget(adv_toggle)

        adv_box = QWidget(visible=False)
        adv_layout = QVBoxLayout(adv_box)
        layout.addWidget(adv_box)

        def _toggle_adv(on: bool):
            delta = adv_layout.totalSizeHint().height() + layout.spacing() - adv_padding
            target_h = self.height() + (delta if on else -delta)
            self.setUpdatesEnabled(False)
            adv_box.setVisible(on)
            adv_toggle.setText("  ▾ Advanced" if on else "  ▸ Advanced")
            adv_toggle.setStyleSheet(f"{BASE_STYLE} padding-bottom: {0 if on else adv_padding}px; }}")
            QTimer.singleShot(0, lambda: (self.resize(self.width(), target_h), self.setUpdatesEnabled(True)))

        adv_toggle.toggled.connect(_toggle_adv)


        choices_row = QHBoxLayout()
        choices_row.addSpacing(int(.5 * lh))
        choices_row.addWidget(QLabel("Multiple Choices: "))
        choices_row.addWidget(self.choices_drop)
        # choices_row.addStretch()
        choices_row.addSpacing(1 * lh)
        # adv_layout.addLayout(choices_row)

        div = QFrame()
        div.setFrameShape(QFrame.Shape.VLine)
        div.setFrameShadow(QFrame.Shadow.Sunken)
        choices_row.addWidget(div)

        # reverse_row = QHBoxLayout()
        choices_row.addSpacing(1 * lh)
        choices_row.addWidget(QLabel("Reverse Cards: "))
        choices_row.addWidget(self.reverse_drop)
        choices_row.addStretch()
        adv_layout.addLayout(choices_row)


        subdecks_group = QGroupBox("Subdecks")
        subdecks_layout = QVBoxLayout()
        subdecks_group.setLayout(subdecks_layout)
        adv_layout.addWidget(subdecks_group)

        subdeck_row = QHBoxLayout()
        subdeck_row.addWidget(QLabel("Replicate folders"))
        subdeck_row.addWidget(self.subdecks_checkbox)
        # subdeck_row.addStretch()
        # subdecks_layout.addLayout(subdeck_row)
        subdeck_row.addSpacing(1 * lh)

        # levels_row = QHBoxLayout()
        subdeck_row.addWidget(QLabel("Import levels as: "))
        subdeck_row.addWidget(self.levels_drop)
        subdeck_row.addStretch()
        subdecks_layout.addLayout(subdeck_row)


        languages_group = QGroupBox("Languages")
        languages_layout = QVBoxLayout()
        languages_group.setLayout(languages_layout)
        adv_layout.addWidget(languages_group)

        languages_row = QHBoxLayout()
        languages_row.addWidget(QLabel("Keyboards"))
        languages_row.addWidget(self.keyboard_drop)
        languages_row.addStretch()
        languages_layout.addLayout(languages_row)


        # Ok/Cancel + Help
        button_help = QPushButton("Help")
        button_help.clicked.connect(lambda: webbrowser.open("https://forums.ankiweb.net/t/memrise-card-template-support-thread"))
        button_ok = QPushButton("Import")
        button_ok.clicked.connect(self.accept)
        button_cancel = QPushButton("Cancel")
        button_cancel.clicked.connect(self.reject)
        button_layout = QHBoxLayout()
        button_layout.addWidget(button_help)
        button_layout.addStretch()
        button_layout.addWidget(button_ok)
        button_layout.addWidget(button_cancel)

        layout.addLayout(button_layout)


        # populate courses table
        self.courseTabs = courses
        for course in self.courseTabs:
            self.add_courseRow(f"{"::".join([*course["deck_tree"], course["name"]])} [{course["id"]}]")


    def course_options(self):
        importTabs = []
        for row in range(len(self.courseTabs)):
            if self.toggleWidget(row).isChecked():
                importTabs.append(self.courseTabs[row])
                importTabs[-1]["Note Type"] = self.noteTypeWidget(row).currentText()
                importTabs[-1]["NT_isNew"] = self.NTisNew(row)
                importTabs[-1]["Theme"] = self.themeWidget(row).currentText()

        return importTabs

    def import_options(self):
        return {
                "import::meta": self.meta_checkbox.isChecked(),
                "import::media": self.media_checkbox.isChecked(),
                "import::revlog": self.scheduling_checkbox.isChecked(),
                "tests::audio": self.audioTests_checkbox.isChecked(), 
                "tests::typing": self.typingTests_checkbox.isChecked(),
                "tests::multichoice": self.multichoiceTests_checkbox.isChecked(),
                "tests::tapping": self.tappingTests_checkbox.isChecked(),
                "advanced::choices": self.choices_drop.currentText(),
                "advanced::reversed": self.reverse_drop.currentText(),
                "advanced::subtree": self.subdecks_checkbox.isChecked(),
                "advanced::levels": self.levels_drop.currentText(),
                "advanced::keyboards": self.keyboard_drop.currentText()
            }