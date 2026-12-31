# -*- coding: utf-8 -*-
import os
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (
    QAction,
    QComboBox,
    QDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)
from qgis.core import QgsProject, QgsVectorLayer, QgsWkbTypes
from .qa_engine import run_qa_and_heatmap


class QaDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Spatial QA & Heatmap Auditor")
        self.setMinimumWidth(340)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Denetlenecek Nokta Katmanını Seçin:"))

        self.combo = QComboBox(self)
        point_layers = [
            lyr
            for lyr in QgsProject.instance().mapLayers().values()
            if isinstance(lyr, QgsVectorLayer)
            and lyr.geometryType() == QgsWkbTypes.PointGeometry
        ]
        for lyr in point_layers:
            self.combo.addItem(lyr.name(), lyr)
        layout.addWidget(self.combo)

        self.run_btn = QPushButton("Analiz Et ve Isı Haritası Oluştur", self)
        self.run_btn.clicked.connect(self._on_run)
        layout.addWidget(self.run_btn)

    def _on_run(self):
        idx = self.combo.currentIndex()
        if idx < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen QGIS'e önce bir nokta katmanı ekleyin.")
            return
        layer = self.combo.itemData(idx)
        summary = run_qa_and_heatmap(layer)
        QMessageBox.information(self, "QA & Heatmap Özeti", summary)
        self.accept()


class SpatialQaHeatmapPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        icon_path = os.path.join(os.path.dirname(__file__), "icon.png")
        icon = QIcon(icon_path) if os.path.isfile(icon_path) else QIcon()
        self.action = QAction(icon, "QA & Heatmap", self.iface.mainWindow())
        self.action.setToolTip("Tek tıkla nokta veri kalitesi denetimi ve ısı haritası")
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Spatial QA & Heatmap", self.action)

    def unload(self):
        if self.action is not None:
            self.iface.removeToolBarIcon(self.action)
            self.iface.removePluginMenu("&Spatial QA & Heatmap", self.action)

    def run(self):
        dlg = QaDialog(self.iface.mainWindow())
        dlg.exec_()
