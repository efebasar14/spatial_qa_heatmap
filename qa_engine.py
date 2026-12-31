# -*- coding: utf-8 -*-
from qgis.PyQt.QtCore import QVariant
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    QgsFeature,
    QgsField,
    QgsHeatmapRenderer,
    QgsProject,
    QgsSingleSymbolRenderer,
    QgsStyle,
    QgsSymbol,
    QgsVectorLayer,
)
from .qa_core import classify_points


def _extract_xy(geom):
    if geom is None or geom.isEmpty() or not geom.isGeosValid():
        return None, None, False
    if geom.isMultipart():
        pts = geom.asMultiPoint()
        if not pts:
            return None, None, False
        return pts[0].x(), pts[0].y(), True
    pt = geom.asPoint()
    return pt.x(), pt.y(), True


def run_qa_and_heatmap(layer):
    crs_auth = layer.crs().authid()
    feats = list(layer.getFeatures())
    total = len(feats)
    if total == 0:
        return "Katmanda incelenecek nokta bulunamadı."

    records = []
    for idx, feat in enumerate(feats):
        x_val, y_val, is_valid = _extract_xy(feat.geometry())
        records.append((idx, x_val, y_val, is_valid))

    clean_indices, flagged_items = classify_points(records)
    clean_feats = [feats[i] for i in clean_indices]

    # 1. Clean points layer
    clean_layer = QgsVectorLayer(f"Point?crs={crs_auth}", f"{layer.name()}_clean", "memory")
    clean_dp = clean_layer.dataProvider()
    clean_dp.addAttributes(layer.fields())
    clean_layer.updateFields()
    clean_dp.addFeatures(clean_feats)
    clean_layer.updateExtents()

    # 2. Automatic Heatmap layer
    heat_layer = QgsVectorLayer(f"Point?crs={crs_auth}", f"{layer.name()}_heatmap", "memory")
    heat_dp = heat_layer.dataProvider()
    heat_dp.addAttributes(layer.fields())
    heat_layer.updateFields()
    heat_dp.addFeatures(clean_feats)
    heat_layer.updateExtents()

    heat_renderer = QgsHeatmapRenderer()
    style = QgsStyle.defaultStyle()
    for ramp_name in ("Inferno", "YlOrRd", "Reds"):
        ramp = style.colorRamp(ramp_name)
        if ramp is not None:
            heat_renderer.setColorRamp(ramp)
            break
    heat_renderer.setRadius(18)
    heat_layer.setRenderer(heat_renderer)
    heat_layer.setOpacity(0.65)

    # 3. Flagged records layer (red markers)
    flag_layer = None
    if flagged_items:
        flag_layer = QgsVectorLayer(f"Point?crs={crs_auth}", f"{layer.name()}_flagged", "memory")
        flag_dp = flag_layer.dataProvider()
        flag_fields = list(layer.fields()) + [QgsField("qa_issue", QVariant.String)]
        flag_dp.addAttributes(flag_fields)
        flag_layer.updateFields()

        new_feats = []
        for idx, reason in flagged_items:
            src_feat = feats[idx]
            new_feat = QgsFeature(flag_layer.fields())
            if src_feat.hasGeometry():
                new_feat.setGeometry(src_feat.geometry())
            new_feat.setAttributes(src_feat.attributes() + [reason])
            new_feats.append(new_feat)
        flag_dp.addFeatures(new_feats)
        flag_layer.updateExtents()

        sym = QgsSymbol.defaultSymbol(flag_layer.geometryType())
        if sym is not None:
            sym.setColor(QColor(220, 40, 40))
            sym.setSize(3.2)
            flag_layer.setRenderer(QgsSingleSymbolRenderer(sym))

    proj = QgsProject.instance()
    proj.addMapLayer(heat_layer)
    proj.addMapLayer(clean_layer)
    if flag_layer is not None:
        proj.addMapLayer(flag_layer)

    dup_count = sum(1 for _, r in flagged_items if r == "Duplicate")
    inv_count = sum(1 for _, r in flagged_items if r == "Invalid Geometry")
    out_count = sum(1 for _, r in flagged_items if r == "Spatial Outlier")

    return (
        f"Tarama tamamlandı ({total} kayıt)\n"
        f"• Temiz: {len(clean_feats)}\n"
        f"• Tekrar (Duplicate): {dup_count}\n"
        f"• Bozuk Geometri: {inv_count}\n"
        f"• Aykırı Nokta (Outlier): {out_count}"
    )
