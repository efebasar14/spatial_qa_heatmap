# -*- coding: utf-8 -*-
def classFactory(iface):
    from .plugin import SpatialQaHeatmapPlugin
    return SpatialQaHeatmapPlugin(iface)
