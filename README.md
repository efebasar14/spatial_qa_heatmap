# Spatial QA & Heatmap Auditor

[English](#english) | [Türkçe](#türkçe)

---

## English

**Spatial QA & Heatmap Auditor** is a one-click, zero-configuration QGIS toolbar plugin for point vector layers.

### What It Does
1. Detects **Invalid Geometries**, **Duplicate Coordinates**, and **Spatial Outliers** (median-distance IQR filter).
2. Creates a cleaned point layer (`<layer>_clean`).
3. Highlights flagged records in red with a `qa_issue` attribute (`<layer>_flagged`).
4. Automatically styles a semi-transparent **Heatmap** layer (`<layer>_heatmap`) from the cleaned points.

### Installation
1. In QGIS (`3.22` - `3.99`), go to **Plugins -> Manage and Install Plugins -> Install from ZIP**.
2. Select `spatial_qa_heatmap_v1.0.0.zip` and click **Install Plugin**.
3. Click the **QA & Heatmap** icon on the QGIS toolbar, pick your point layer, and run.

---

## Türkçe

**Spatial QA & Heatmap Auditor**, nokta katmanları için tek tıkla çalışan, karmaşık ayar gerektirmeyen bir QGIS araç çubuğu eklentisidir.

### Ne Yapar?
1. **Bozuk geometrileri**, **tekrar eden (duplicate) koordinatları** ve **mekânsal aykırı değerleri (outlier)** otomatik tespit eder.
2. Temizlenen veriyi ayrı bir katman olarak ekler (`<katman>_clean`).
3. Hatalı kayıtları `qa_issue` sütunuyla birlikte kırmızı renkle işaretler (`<katman>_flagged`).
4. Temiz verinin yoğunluk kümelerini gösteren yarı saydam **Isı Haritasını** (`<katman>_heatmap`) otomatik oluşturur.

### Kurulum
1. QGIS (`3.22` - `3.99`) içinde **Eklentiler -> Eklentileri Yönet ve Yükle -> ZIP'ten Yükle** menüsünü açın.
2. `spatial_qa_heatmap_v1.0.0.zip` dosyasını seçip **Eklentiyi Yükle** butonuna tıklayın.
3. Üst araç çubuğundaki **QA & Heatmap** ikonuna tıklayıp nokta katmanınızı seçin.
