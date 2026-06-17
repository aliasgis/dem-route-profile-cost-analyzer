# -*- coding: utf-8 -*-
"""
DEM Route Profile & Terrain Cost Analyzer v1.9.4
- Click points -> line
- 2D elevation profile
- 3D line profile
- Multi DEM comparison
- Elevation difference chart
- COST calculation
- CSV / GeoPackage / 3D LineStringZ export
- Developer info appears only in popup
"""

import os
import csv
import math
import traceback

from qgis.PyQt.QtCore import Qt, QVariant, QLocale
from qgis.PyQt.QtGui import QIcon, QColor
from qgis.PyQt.QtWidgets import (
    QAction, QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QMessageBox, QFileDialog, QDialog, QListWidget,
    QListWidgetItem, QDialogButtonBox, QFormLayout, QDoubleSpinBox,
    QSpinBox, QTextEdit
)
try:
    from qgis.PyQt import sip
except Exception:
    sip = None

from qgis.core import (
    Qgis, QgsProject, QgsMapLayerType, QgsVectorLayer, QgsFeature,
    QgsGeometry, QgsPointXY, QgsPoint, QgsField, QgsWkbTypes,
    QgsCoordinateTransform, QgsCoordinateReferenceSystem, QgsVectorFileWriter
)
from qgis.gui import QgsMapToolEmitPoint

try:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
except Exception:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib import font_manager, rcParams

try:
    from mpl_toolkits.mplot3d import Axes3D  # noqa
except Exception:
    pass

PLUGIN_NAME = "DEM Route Profile and Terrain Cost Analyzer"
DEV_COMPANY = "주식회사 카본에이스"
DEV_EMAIL = "aliasgis@gmail.com"


# -----------------------------------------------------------------------------
# Lightweight multilingual support
# - QGIS 3/4 compatible: uses Qt locale only, no compiled .qm file required.
# - Korean is kept as the source language; English is applied when the
#   user's system/QGIS locale starts with en. Korean is used as the default.
# -----------------------------------------------------------------------------
_TRANSLATIONS = {
    "en": {
        "복수 DEM 비교 선택": "Select multiple DEMs for comparison",
        "비교할 DEM 래스터를 2개 이상 선택하세요. 첫 번째 선택 항목이 기준 DEM입니다.": "Select two or more DEM rasters to compare. The first selected item is used as the reference DEM.",
        "COST 가중치 설정": "COST weight settings",
        "샘플 개수": "Sample count",
        "경사 패널티 기준(%)": "Slope penalty base (%)",
        "경사 패널티 나눗값": "Slope penalty divisor",
        "상승고도 가중치": "Ascent weight",
        "3D VIEWING - DEM 라인 단면": "3D VIEWING - DEM line profile",
        "3D VIEW 저장": "Save 3D view",
        "3D 표시 데이터 없음": "No 3D display data",
        "시작점": "Start point",
        "끝점": "End point",
        "3D 라인 단면": "3D line profile",
        "고도 Z": "Elevation Z",
        "저장 완료": "Saved",
        "DEM 고도 프로파일 / 3D / COST": "DEM Elevation Profile / 3D / COST",
        "DEM을 선택하고 지도에서 포인트를 2개 이상 클릭하세요.": "Select a DEM and click two or more points on the map.",
        "복수 DEM 비교": "Compare multiple DEMs",
        "프로젝트 좌표계": "Project CRS",
        "개발자 정보": "Developer info",
        "선택 DEM: 활성 DEM 1개": "Selected DEM: one active DEM",
        "COST 계산": "Calculate COST",
        "그래프 저장": "Save graph",
        "CSV 저장": "Save CSV",
        "샘플 GPKG 저장": "Save sample GPKG",
        "3D Line 저장": "Save 3D line",
        "포인트 초기화": "Clear points",
        "샘플 수: 0": "Samples: 0",
        "선택 DEM: 없음": "Selected DEM: none",
        "포인트를 2개 이상 클릭하면 프로파일이 표시됩니다.": "Click two or more points to display the profile.",
        "2D 고도 프로파일": "2D elevation profile",
        "거리 / 지도 단위": "Distance / map units",
        "고도 / DEM 단위": "Elevation / DEM units",
        "DEM 간 고도 차이 ΔZ": "Elevation difference between DEMs ΔZ",
        "클릭 라인 고도 프로파일 / 3D 단면": "Clicked-line elevation profile / 3D section",
        "DEM 필요": "DEM required",
        "QGIS에 DEM 래스터를 먼저 추가하거나 선택하세요.": "Add or select a DEM raster in QGIS first.",
        "지도에서 포인트를 클릭하세요. 우클릭하면 초기화됩니다.": "Click points on the map. Right-click to clear.",
        "프로파일 오류": "Profile error",
        "완만": "Gentle",
        "보통": "Moderate",
        "급경사": "Steep",
        "매우 급경사": "Very steep",
        "계산할 프로파일이 없습니다.": "No profile available to calculate.",
        "유효한 고도값이 부족합니다.": "Not enough valid elevation values.",
        "COST 계산 결과": "COST calculation result",
        "먼저 라인을 생성하세요.": "Create a line first.",
        "저장할 프로파일 데이터가 없습니다.": "No profile data to save.",
        "CSV 저장 완료": "CSV saved",
        "GPKG 저장": "Save GPKG",
        "저장할 데이터가 없습니다.": "No data to save.",
        "샘플 포인트 GPKG 저장": "Save sample point GPKG",
        "GPKG 저장 완료": "GPKG saved",
        "3D LineStringZ 저장": "Save 3D LineStringZ",
        "유효한 포인트가 부족합니다.": "Not enough valid points.",
        "3D Line 저장 완료": "3D line saved",
        "선택 DEM 없음": "No selected DEM",
        "프로젝트 좌표계 정보": "Project CRS information",
        "총 거리": "Total distance",
        "누적 상승고도": "Total ascent",
        "누적 하강고도": "Total descent",
        "평균 절대경사": "Average absolute slope",
        "최대 절대경사": "Maximum absolute slope",
        "10% 이상 급경사 거리": "Distance with slope >= 10%",
        "20% 이상 급경사 거리": "Distance with slope >= 20%",
        "경사 패널티": "Slope penalty",
        "상승 패널티": "Ascent penalty",
        "총 COST": "Total COST",
    },
    "ja": {
        "복수 DEM 비교 선택": "複数DEM比較の選択",
        "비교할 DEM 래스터를 2개 이상 선택하세요. 첫 번째 선택 항목이 기준 DEM입니다.": "比較するDEMラスターを2つ以上選択してください。最初の選択項目が基準DEMです。",
        "COST 가중치 설정": "COST重み設定",
        "샘플 개수": "サンプル数",
        "경사 패널티 기준(%)": "傾斜ペナルティ基準(%)",
        "경사 패널티 나눗값": "傾斜ペナルティ除数",
        "상승고도 가중치": "上昇高度の重み",
        "3D VIEWING - DEM 라인 단면": "3D VIEWING - DEMライン断面",
        "3D VIEW 저장": "3Dビュー保存",
        "3D 표시 데이터 없음": "3D表示データなし",
        "시작점": "開始点",
        "끝점": "終了点",
        "3D 라인 단면": "3Dライン断面",
        "고도 Z": "標高Z",
        "저장 완료": "保存完了",
        "DEM 고도 프로파일 / 3D / COST": "DEM標高プロファイル / 3D / COST",
        "DEM을 선택하고 지도에서 포인트를 2개 이상 클릭하세요.": "DEMを選択し、地図上で2点以上クリックしてください。",
        "복수 DEM 비교": "複数DEM比較",
        "프로젝트 좌표계": "プロジェクト座標系",
        "개발자 정보": "開発者情報",
        "선택 DEM: 활성 DEM 1개": "選択DEM: アクティブDEM 1件",
        "COST 계산": "COST計算",
        "그래프 저장": "グラフ保存",
        "CSV 저장": "CSV保存",
        "샘플 GPKG 저장": "サンプルGPKG保存",
        "3D Line 저장": "3D Line保存",
        "포인트 초기화": "ポイント初期化",
        "샘플 수: 0": "サンプル数: 0",
        "선택 DEM: 없음": "選択DEM: なし",
        "포인트를 2개 이상 클릭하면 프로파일이 표시됩니다.": "2点以上クリックするとプロファイルが表示されます。",
        "2D 고도 프로파일": "2D標高プロファイル",
        "거리 / 지도 단위": "距離 / 地図単位",
        "고도 / DEM 단위": "標高 / DEM単位",
        "DEM 간 고도 차이 ΔZ": "DEM間の標高差 ΔZ",
        "클릭 라인 고도 프로파일 / 3D 단면": "クリックライン標高プロファイル / 3D断面",
        "DEM 필요": "DEMが必要です",
        "QGIS에 DEM 래스터를 먼저 추가하거나 선택하세요.": "まずQGISにDEMラスターを追加または選択してください。",
        "지도에서 포인트를 클릭하세요. 우클릭하면 초기화됩니다.": "地図上でポイントをクリックしてください。右クリックで初期化します。",
        "프로파일 오류": "プロファイルエラー",
        "완만": "緩やか",
        "보통": "普通",
        "급경사": "急傾斜",
        "매우 급경사": "非常に急傾斜",
        "계산할 프로파일이 없습니다.": "計算するプロファイルがありません。",
        "유효한 고도값이 부족합니다.": "有効な標高値が不足しています。",
        "COST 계산 결과": "COST計算結果",
        "먼저 라인을 생성하세요.": "先にラインを作成してください。",
        "저장할 프로파일 데이터가 없습니다.": "保存するプロファイルデータがありません。",
        "CSV 저장 완료": "CSV保存完了",
        "GPKG 저장": "GPKG保存",
        "저장할 데이터가 없습니다.": "保存するデータがありません。",
        "샘플 포인트 GPKG 저장": "サンプルポイントGPKG保存",
        "GPKG 저장 완료": "GPKG保存完了",
        "3D LineStringZ 저장": "3D LineStringZ保存",
        "유효한 포인트가 부족합니다.": "有効なポイントが不足しています。",
        "3D Line 저장 완료": "3D Line保存完了",
        "선택 DEM 없음": "選択DEMなし",
        "프로젝트 좌표계 정보": "プロジェクト座標系情報",
        "총 거리": "総距離",
        "누적 상승고도": "累積上昇高度",
        "누적 하강고도": "累積下降高度",
        "평균 절대경사": "平均絶対傾斜",
        "최대 절대경사": "最大絶対傾斜",
        "10% 이상 급경사 거리": "10%以上急傾斜距離",
        "20% 이상 급경사 거리": "20%以上急傾斜距離",
        "경사 패널티": "傾斜ペナルティ",
        "상승 패널티": "上昇ペナルティ",
        "총 COST": "総COST",
    },
}


# Additional 6-language support set: ko(source), en, ja, es, id, it
_TRANSLATIONS["es"] = {
    "복수 DEM 비교 선택": "Seleccionar varios DEM para comparar",
    "비교할 DEM 래스터를 2개 이상 선택하세요. 첫 번째 선택 항목이 기준 DEM입니다.": "Seleccione dos o más rásteres DEM para comparar. El primer elemento seleccionado será el DEM de referencia.",
    "COST 가중치 설정": "Configuración de pesos COST",
    "샘플 개수": "Número de muestras",
    "경사 패널티 기준(%)": "Base de penalización de pendiente (%)",
    "경사 패널티 나눗값": "Divisor de penalización de pendiente",
    "상승고도 가중치": "Peso del ascenso",
    "3D VIEWING - DEM 라인 단면": "VISUALIZACIÓN 3D - perfil de línea DEM",
    "3D VIEW 저장": "Guardar vista 3D",
    "3D 표시 데이터 없음": "No hay datos 3D para mostrar",
    "시작점": "Punto inicial",
    "끝점": "Punto final",
    "3D 라인 단면": "Perfil de línea 3D",
    "고도 Z": "Elevación Z",
    "저장 완료": "Guardado",
    "DEM 고도 프로파일 / 3D / COST": "Perfil de elevación DEM / 3D / COST",
    "DEM을 선택하고 지도에서 포인트를 2개 이상 클릭하세요.": "Seleccione un DEM y haga clic en dos o más puntos del mapa.",
    "복수 DEM 비교": "Comparar varios DEM",
    "프로젝트 좌표계": "CRS del proyecto",
    "개발자 정보": "Información del desarrollador",
    "선택 DEM: 활성 DEM 1개": "DEM seleccionado: un DEM activo",
    "COST 계산": "Calcular COST",
    "그래프 저장": "Guardar gráfico",
    "CSV 저장": "Guardar CSV",
    "샘플 GPKG 저장": "Guardar GPKG de muestras",
    "3D Line 저장": "Guardar línea 3D",
    "포인트 초기화": "Borrar puntos",
    "샘플 수: 0": "Muestras: 0",
    "선택 DEM: 없음": "DEM seleccionado: ninguno",
    "포인트를 2개 이상 클릭하면 프로파일이 표시됩니다.": "Haga clic en dos o más puntos para mostrar el perfil.",
    "2D 고도 프로파일": "Perfil de elevación 2D",
    "거리 / 지도 단위": "Distancia / unidades del mapa",
    "고도 / DEM 단위": "Elevación / unidades DEM",
    "DEM 간 고도 차이 ΔZ": "Diferencia de elevación entre DEM ΔZ",
    "클릭 라인 고도 프로파일 / 3D 단면": "Perfil de elevación de línea clicada / sección 3D",
    "DEM 필요": "DEM requerido",
    "QGIS에 DEM 래스터를 먼저 추가하거나 선택하세요.": "Añada o seleccione primero un ráster DEM en QGIS.",
    "지도에서 포인트를 클릭하세요. 우클릭하면 초기화됩니다.": "Haga clic en puntos del mapa. Clic derecho para borrar.",
    "프로파일 오류": "Error de perfil",
    "완만": "Suave",
    "보통": "Moderado",
    "급경사": "Pronunciada",
    "매우 급경사": "Muy pronunciada",
    "계산할 프로파일이 없습니다.": "No hay perfil disponible para calcular.",
    "유효한 고도값이 부족합니다.": "No hay suficientes valores de elevación válidos.",
    "COST 계산 결과": "Resultado del cálculo COST",
    "먼저 라인을 생성하세요.": "Cree primero una línea.",
    "저장할 프로파일 데이터가 없습니다.": "No hay datos de perfil para guardar.",
    "CSV 저장 완료": "CSV guardado",
    "GPKG 저장": "Guardar GPKG",
    "저장할 데이터가 없습니다.": "No hay datos para guardar.",
    "샘플 포인트 GPKG 저장": "Guardar GPKG de puntos de muestra",
    "GPKG 저장 완료": "GPKG guardado",
    "3D LineStringZ 저장": "Guardar LineStringZ 3D",
    "유효한 포인트가 부족합니다.": "No hay suficientes puntos válidos.",
    "3D Line 저장 완료": "Línea 3D guardada",
    "선택 DEM 없음": "No hay DEM seleccionado",
    "프로젝트 좌표계 정보": "Información del CRS del proyecto",
    "총 거리": "Distancia total",
    "누적 상승고도": "Ascenso acumulado",
    "누적 하강고도": "Descenso acumulado",
    "평균 절대경사": "Pendiente absoluta media",
    "최대 절대경사": "Pendiente absoluta máxima",
    "10% 이상 급경사 거리": "Distancia con pendiente >= 10%",
    "20% 이상 급경사 거리": "Distancia con pendiente >= 20%",
    "경사 패널티": "Penalización de pendiente",
    "상승 패널티": "Penalización de ascenso",
    "총 COST": "COST total",
    "Selected DEM": "DEM seleccionado",
    "Points": "Puntos",
    "Line length": "Longitud de línea",
    "map units": "unidades del mapa",
    "Samples": "Muestras",
    "Min": "Mín",
    "Max": "Máx",
    "Mean": "Media",
    "Selected DEM count": "Número de DEM seleccionados"
}

_TRANSLATIONS["id"] = {
    "복수 DEM 비교 선택": "Pilih beberapa DEM untuk perbandingan",
    "비교할 DEM 래스터를 2개 이상 선택하세요. 첫 번째 선택 항목이 기준 DEM입니다.": "Pilih dua atau lebih raster DEM untuk dibandingkan. Item pertama yang dipilih digunakan sebagai DEM referensi.",
    "COST 가중치 설정": "Pengaturan bobot COST",
    "샘플 개수": "Jumlah sampel",
    "경사 패널티 기준(%)": "Dasar penalti kemiringan (%)",
    "경사 패널티 나눗값": "Pembagi penalti kemiringan",
    "상승고도 가중치": "Bobot kenaikan elevasi",
    "3D VIEWING - DEM 라인 단면": "TAMPILAN 3D - profil garis DEM",
    "3D VIEW 저장": "Simpan tampilan 3D",
    "3D 표시 데이터 없음": "Tidak ada data 3D untuk ditampilkan",
    "시작점": "Titik awal",
    "끝점": "Titik akhir",
    "3D 라인 단면": "Profil garis 3D",
    "고도 Z": "Elevasi Z",
    "저장 완료": "Tersimpan",
    "DEM 고도 프로파일 / 3D / COST": "Profil Elevasi DEM / 3D / COST",
    "DEM을 선택하고 지도에서 포인트를 2개 이상 클릭하세요.": "Pilih DEM dan klik dua titik atau lebih pada peta.",
    "복수 DEM 비교": "Bandingkan beberapa DEM",
    "프로젝트 좌표계": "CRS proyek",
    "개발자 정보": "Info pengembang",
    "선택 DEM: 활성 DEM 1개": "DEM terpilih: satu DEM aktif",
    "COST 계산": "Hitung COST",
    "그래프 저장": "Simpan grafik",
    "CSV 저장": "Simpan CSV",
    "샘플 GPKG 저장": "Simpan GPKG sampel",
    "3D Line 저장": "Simpan garis 3D",
    "포인트 초기화": "Hapus titik",
    "샘플 수: 0": "Sampel: 0",
    "선택 DEM: 없음": "DEM terpilih: tidak ada",
    "포인트를 2개 이상 클릭하면 프로파일이 표시됩니다.": "Klik dua titik atau lebih untuk menampilkan profil.",
    "2D 고도 프로파일": "Profil elevasi 2D",
    "거리 / 지도 단위": "Jarak / satuan peta",
    "고도 / DEM 단위": "Elevasi / satuan DEM",
    "DEM 간 고도 차이 ΔZ": "Perbedaan elevasi antar DEM ΔZ",
    "클릭 라인 고도 프로파일 / 3D 단면": "Profil elevasi garis klik / penampang 3D",
    "DEM 필요": "DEM diperlukan",
    "QGIS에 DEM 래스터를 먼저 추가하거나 선택하세요.": "Tambahkan atau pilih raster DEM di QGIS terlebih dahulu.",
    "지도에서 포인트를 클릭하세요. 우클릭하면 초기화됩니다.": "Klik titik pada peta. Klik kanan untuk menghapus.",
    "프로파일 오류": "Kesalahan profil",
    "완만": "Landai",
    "보통": "Sedang",
    "급경사": "Curam",
    "매우 급경사": "Sangat curam",
    "계산할 프로파일이 없습니다.": "Tidak ada profil untuk dihitung.",
    "유효한 고도값이 부족합니다.": "Nilai elevasi valid tidak cukup.",
    "COST 계산 결과": "Hasil perhitungan COST",
    "먼저 라인을 생성하세요.": "Buat garis terlebih dahulu.",
    "저장할 프로파일 데이터가 없습니다.": "Tidak ada data profil untuk disimpan.",
    "CSV 저장 완료": "CSV tersimpan",
    "GPKG 저장": "Simpan GPKG",
    "저장할 데이터가 없습니다.": "Tidak ada data untuk disimpan.",
    "샘플 포인트 GPKG 저장": "Simpan GPKG titik sampel",
    "GPKG 저장 완료": "GPKG tersimpan",
    "3D LineStringZ 저장": "Simpan LineStringZ 3D",
    "유효한 포인트가 부족합니다.": "Titik valid tidak cukup.",
    "3D Line 저장 완료": "Garis 3D tersimpan",
    "선택 DEM 없음": "Tidak ada DEM terpilih",
    "프로젝트 좌표계 정보": "Informasi CRS proyek",
    "총 거리": "Jarak total",
    "누적 상승고도": "Kenaikan elevasi total",
    "누적 하강고도": "Penurunan elevasi total",
    "평균 절대경사": "Kemiringan absolut rata-rata",
    "최대 절대경사": "Kemiringan absolut maksimum",
    "10% 이상 급경사 거리": "Jarak dengan kemiringan >= 10%",
    "20% 이상 급경사 거리": "Jarak dengan kemiringan >= 20%",
    "경사 패널티": "Penalti kemiringan",
    "상승 패널티": "Penalti kenaikan",
    "총 COST": "Total COST",
    "Selected DEM": "DEM terpilih",
    "Points": "Titik",
    "Line length": "Panjang garis",
    "map units": "satuan peta",
    "Samples": "Sampel",
    "Min": "Min",
    "Max": "Maks",
    "Mean": "Rata-rata",
    "Selected DEM count": "Jumlah DEM terpilih"
}

_TRANSLATIONS["it"] = {
    "복수 DEM 비교 선택": "Seleziona più DEM per il confronto",
    "비교할 DEM 래스터를 2개 이상 선택하세요. 첫 번째 선택 항목이 기준 DEM입니다.": "Seleziona due o più raster DEM da confrontare. Il primo elemento selezionato sarà il DEM di riferimento.",
    "COST 가중치 설정": "Impostazioni pesi COST",
    "샘플 개수": "Numero di campioni",
    "경사 패널티 기준(%)": "Base penalità pendenza (%)",
    "경사 패널티 나눗값": "Divisore penalità pendenza",
    "상승고도 가중치": "Peso della salita",
    "3D VIEWING - DEM 라인 단면": "VISUALIZZAZIONE 3D - profilo linea DEM",
    "3D VIEW 저장": "Salva vista 3D",
    "3D 표시 데이터 없음": "Nessun dato 3D da visualizzare",
    "시작점": "Punto iniziale",
    "끝점": "Punto finale",
    "3D 라인 단면": "Profilo linea 3D",
    "고도 Z": "Quota Z",
    "저장 완료": "Salvato",
    "DEM 고도 프로파일 / 3D / COST": "Profilo altimetrico DEM / 3D / COST",
    "DEM을 선택하고 지도에서 포인트를 2개 이상 클릭하세요.": "Seleziona un DEM e fai clic su due o più punti sulla mappa.",
    "복수 DEM 비교": "Confronta più DEM",
    "프로젝트 좌표계": "CRS del progetto",
    "개발자 정보": "Info sviluppatore",
    "선택 DEM: 활성 DEM 1개": "DEM selezionato: un DEM attivo",
    "COST 계산": "Calcola COST",
    "그래프 저장": "Salva grafico",
    "CSV 저장": "Salva CSV",
    "샘플 GPKG 저장": "Salva GPKG campioni",
    "3D Line 저장": "Salva linea 3D",
    "포인트 초기화": "Cancella punti",
    "샘플 수: 0": "Campioni: 0",
    "선택 DEM: 없음": "DEM selezionato: nessuno",
    "포인트를 2개 이상 클릭하면 프로파일이 표시됩니다.": "Fai clic su due o più punti per visualizzare il profilo.",
    "2D 고도 프로파일": "Profilo altimetrico 2D",
    "거리 / 지도 단위": "Distanza / unità mappa",
    "고도 / DEM 단위": "Quota / unità DEM",
    "DEM 간 고도 차이 ΔZ": "Differenza di quota tra DEM ΔZ",
    "클릭 라인 고도 프로파일 / 3D 단면": "Profilo altimetrico della linea cliccata / sezione 3D",
    "DEM 필요": "DEM richiesto",
    "QGIS에 DEM 래스터를 먼저 추가하거나 선택하세요.": "Aggiungi o seleziona prima un raster DEM in QGIS.",
    "지도에서 포인트를 클릭하세요. 우클릭하면 초기화됩니다.": "Fai clic sui punti nella mappa. Clic destro per cancellare.",
    "프로파일 오류": "Errore profilo",
    "완만": "Dolce",
    "보통": "Moderata",
    "급경사": "Ripida",
    "매우 급경사": "Molto ripida",
    "계산할 프로파일이 없습니다.": "Nessun profilo disponibile da calcolare.",
    "유효한 고도값이 부족합니다.": "Valori di quota validi insufficienti.",
    "COST 계산 결과": "Risultato calcolo COST",
    "먼저 라인을 생성하세요.": "Crea prima una linea.",
    "저장할 프로파일 데이터가 없습니다.": "Nessun dato profilo da salvare.",
    "CSV 저장 완료": "CSV salvato",
    "GPKG 저장": "Salva GPKG",
    "저장할 데이터가 없습니다.": "Nessun dato da salvare.",
    "샘플 포인트 GPKG 저장": "Salva GPKG punti campione",
    "GPKG 저장 완료": "GPKG salvato",
    "3D LineStringZ 저장": "Salva LineStringZ 3D",
    "유효한 포인트가 부족합니다.": "Punti validi insufficienti.",
    "3D Line 저장 완료": "Linea 3D salvata",
    "선택 DEM 없음": "Nessun DEM selezionato",
    "프로젝트 좌표계 정보": "Informazioni CRS del progetto",
    "총 거리": "Distanza totale",
    "누적 상승고도": "Dislivello positivo totale",
    "누적 하강고도": "Dislivello negativo totale",
    "평균 절대경사": "Pendenza assoluta media",
    "최대 절대경사": "Pendenza assoluta massima",
    "10% 이상 급경사 거리": "Distanza con pendenza >= 10%",
    "20% 이상 급경사 거리": "Distanza con pendenza >= 20%",
    "경사 패널티": "Penalità pendenza",
    "상승 패널티": "Penalità salita",
    "총 COST": "COST totale",
    "Selected DEM": "DEM selezionato",
    "Points": "Punti",
    "Line length": "Lunghezza linea",
    "map units": "unità mappa",
    "Samples": "Campioni",
    "Min": "Min",
    "Max": "Max",
    "Mean": "Media",
    "Selected DEM count": "Numero DEM selezionati"
}


_TRANSLATIONS["en"].update({
    "Selected DEM": "Selected DEM", "Points": "Points", "Line length": "Line length", "map units": "map units", "Samples": "Samples", "Min": "Min", "Max": "Max", "Mean": "Mean", "Selected DEM count": "Selected DEM count"
})
_TRANSLATIONS["ja"].update({
    "Selected DEM": "選択DEM", "Points": "ポイント", "Line length": "ライン長", "map units": "地図単位", "Samples": "サンプル数", "Min": "最小", "Max": "最大", "Mean": "平均", "Selected DEM count": "選択DEM数"
})

def _lang_code():
    try:
        name = QLocale.system().name().lower()
    except Exception:
        name = "ko"
    if name.startswith("en"):
        return "en"
    return "ko"


def _tr(text):
    lang = _lang_code()
    return _TRANSLATIONS.get(lang, {}).get(text, text)


def setup_korean_font():
    candidates = [
        "Malgun Gothic", "맑은 고딕", "NanumGothic", "Nanum Gothic",
        "Noto Sans CJK KR", "Noto Sans KR", "AppleGothic", "UnDotum"
    ]
    win_font_paths = [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\malgunbd.ttf"]
    for p in win_font_paths:
        try:
            if os.path.exists(p):
                font_manager.fontManager.addfont(p)
        except Exception:
            pass
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            rcParams["font.family"] = name
            rcParams["axes.unicode_minus"] = False
            return name
    rcParams["axes.unicode_minus"] = False
    return None


def is_alive(obj):
    if obj is None:
        return False
    try:
        if sip is not None and sip.isdeleted(obj):
            return False
    except Exception:
        pass
    return True


def layer_alive(layer):
    if not is_alive(layer):
        return False
    try:
        return layer.isValid()
    except RuntimeError:
        return False
    except Exception:
        return False



# QGIS 3(PyQt5) / QGIS 4(PyQt6) compatibility helpers
# PyQt5: qt_dock_area("BottomDockWidgetArea"), qt_check_state("Checked"), qt_item_data_role("UserRole"), qt_mouse_button("RightButton") ...
# PyQt6: Qt.DockWidgetArea.BottomDockWidgetArea, Qt.CheckState.Checked, ...
def qt_enum(group_name, value_name):
    group = getattr(Qt, group_name, None)
    if group is not None and hasattr(group, value_name):
        return getattr(group, value_name)
    if hasattr(Qt, value_name):
        return getattr(Qt, value_name)
    raise AttributeError(f"Qt enum not found: {group_name}.{value_name}")


def qt_item_flag(name):
    return qt_enum("ItemFlag", name)


def qt_item_data_role(name):
    return qt_enum("ItemDataRole", name)


def qt_check_state(name):
    return qt_enum("CheckState", name)


def qt_mouse_button(name):
    return qt_enum("MouseButton", name)


def qt_dock_area(name):
    return qt_enum("DockWidgetArea", name)


def dialog_button(name):
    std = getattr(QDialogButtonBox, "StandardButton", None)
    if std is not None and hasattr(std, name):
        return getattr(std, name)
    return getattr(QDialogButtonBox, name)


def dialog_accepted():
    code = getattr(QDialog, "DialogCode", None)
    if code is not None and hasattr(code, "Accepted"):
        return code.Accepted
    return QDialog.Accepted


def exec_dialog(dlg):
    if hasattr(dlg, "exec"):
        return dlg.exec()
    return dlg.exec_()

def safe_name(name):
    return "".join([c if c.isalnum() or c in "_-" else "_" for c in name])[:40]


class MultiDemDialog(QDialog):
    def __init__(self, parent, selected_ids=None):
        super().__init__(parent)
        self.setWindowTitle(_tr("복수 DEM 비교 선택"))
        self.resize(520, 420)
        self.selected_ids = set(selected_ids or [])
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(_tr("비교할 DEM 래스터를 2개 이상 선택하세요. 첫 번째 선택 항목이 기준 DEM입니다.")))
        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QListWidget.NoSelection)
        layout.addWidget(self.list_widget)

        self.layers = []
        for lyr in QgsProject.instance().mapLayers().values():
            if lyr.type() == QgsMapLayerType.RasterLayer and lyr.isValid():
                self.layers.append(lyr)
                item = QListWidgetItem(f"{lyr.name()}  [{lyr.crs().authid()}]")
                item.setFlags(item.flags() | qt_item_flag("ItemIsUserCheckable"))
                item.setData(qt_item_data_role("UserRole"), lyr.id())
                item.setCheckState(qt_check_state("Checked") if lyr.id() in self.selected_ids else qt_check_state("Unchecked"))
                self.list_widget.addItem(item)

        buttons = QDialogButtonBox(dialog_button("Ok") | dialog_button("Cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_selected_ids(self):
        ids = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.checkState() == qt_check_state("Checked"):
                ids.append(item.data(qt_item_data_role("UserRole")))
        return ids


class CostSettingsDialog(QDialog):
    def __init__(self, parent, plugin):
        super().__init__(parent)
        self.plugin = plugin
        self.setWindowTitle(_tr("COST 가중치 설정"))
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.sample_count = QSpinBox()
        self.sample_count.setRange(20, 5000)
        self.sample_count.setValue(plugin.sample_count)
        self.slope_base = QDoubleSpinBox()
        self.slope_base.setRange(0, 100)
        self.slope_base.setDecimals(2)
        self.slope_base.setValue(plugin.slope_penalty_base)
        self.slope_div = QDoubleSpinBox()
        self.slope_div.setRange(0.1, 100)
        self.slope_div.setDecimals(2)
        self.slope_div.setValue(plugin.slope_penalty_divisor)
        self.ascent_weight = QDoubleSpinBox()
        self.ascent_weight.setRange(0, 100)
        self.ascent_weight.setDecimals(2)
        self.ascent_weight.setValue(plugin.ascent_weight)
        form.addRow(_tr("샘플 개수"), self.sample_count)
        form.addRow(_tr("경사 패널티 기준(%)"), self.slope_base)
        form.addRow(_tr("경사 패널티 나눗값"), self.slope_div)
        form.addRow(_tr("상승고도 가중치"), self.ascent_weight)
        layout.addLayout(form)
        buttons = QDialogButtonBox(dialog_button("Ok") | dialog_button("Cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def accept(self):
        self.plugin.sample_count = self.sample_count.value()
        self.plugin.slope_penalty_base = self.slope_base.value()
        self.plugin.slope_penalty_divisor = self.slope_div.value()
        self.plugin.ascent_weight = self.ascent_weight.value()
        super().accept()
        self.plugin.recompute_and_update()


class ThreeDViewDialog(QDialog):
    def __init__(self, parent, plugin):
        super().__init__(parent)
        self.plugin = plugin
        self.setWindowTitle(_tr("3D VIEWING - DEM 라인 단면"))
        self.resize(980, 720)
        layout = QVBoxLayout(self)
        self.figure = Figure(figsize=(10, 7), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton(_tr("3D VIEW 저장"))
        self.save_btn.clicked.connect(self.save_view)
        btn_layout.addStretch(1)
        btn_layout.addWidget(self.save_btn)
        layout.addLayout(btn_layout)
        self.draw()

    def draw(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111, projection="3d")
        data = self.plugin.profile_data
        if not data or len(data.get("xs", [])) < 2:
            ax.text(0.5, 0.5, 0.5, _tr("3D 표시 데이터 없음"))
            self.canvas.draw()
            return
        xs = data["xs"]
        ys = data["ys"]
        zs = data["elevations"]
        ax.plot(xs, ys, zs, linewidth=0.6)
        ax.scatter(xs[0], ys[0], zs[0], s=40, label=_tr("시작점"))
        ax.scatter(xs[-1], ys[-1], zs[-1], s=40, label=_tr("끝점"))
        ax.set_title(_tr("3D 라인 단면"))
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel(_tr("고도 Z"))
        ax.legend(loc="best")
        try:
            ax.set_box_aspect((1.8, 1.0, 0.7))
        except Exception:
            pass
        self.figure.tight_layout()
        self.canvas.draw()

    def save_view(self):
        path, _ = QFileDialog.getSaveFileName(self, _tr("3D VIEW 저장"), "3d_profile.png", "Images (*.png *.jpg *.jpeg *.pdf *.svg)")
        if path:
            self.figure.savefig(path, dpi=300, bbox_inches="tight")
            QMessageBox.information(self, _tr("저장 완료"), path)


class ProfileDock(QDockWidget):
    def __init__(self, plugin, parent=None):
        super().__init__("DEM Route Profile & Terrain Cost Analyzer", parent)
        self.plugin = plugin
        self.setAllowedAreas(qt_dock_area("BottomDockWidgetArea") | qt_dock_area("TopDockWidgetArea"))
        widget = QWidget()
        self.setWidget(widget)
        layout = QVBoxLayout(widget)
        top = QHBoxLayout()
        self.info_label = QLabel(_tr("DEM을 선택하고 지도에서 포인트를 2개 이상 클릭하세요."))
        top.addWidget(self.info_label, 1)
        self.multi_dem_btn = QPushButton(_tr("복수 DEM 비교"))
        self.multi_dem_btn.clicked.connect(plugin.select_multi_dem)
        top.addWidget(self.multi_dem_btn)
        self.crs_btn = QPushButton(_tr("프로젝트 좌표계"))
        self.crs_btn.clicked.connect(plugin.show_crs_info)
        top.addWidget(self.crs_btn)
        self.dev_btn = QPushButton(_tr("개발자 정보"))
        self.dev_btn.clicked.connect(plugin.show_dev_info)
        top.addWidget(self.dev_btn)
        layout.addLayout(top)

        self.selected_dem_label = QLabel(_tr("선택 DEM: 활성 DEM 1개"))
        layout.addWidget(self.selected_dem_label)

        self.figure = Figure(figsize=(15, 5.6), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(430)
        layout.addWidget(self.canvas)

        btns = QHBoxLayout()
        for text, func in [
            (_tr("COST 계산"), plugin.show_cost),
            ("3D VIEWING", plugin.show_3d_view),
            (_tr("그래프 저장"), plugin.save_graph),
            (_tr("CSV 저장"), plugin.save_csv),
            (_tr("샘플 GPKG 저장"), plugin.save_sample_points_gpkg),
            (_tr("3D Line 저장"), plugin.save_3d_line_gpkg),
            (_tr("포인트 초기화"), plugin.clear_points),
        ]:
            b = QPushButton(text)
            b.clicked.connect(func)
            btns.addWidget(b)
        layout.addLayout(btns)

        self.status_label = QLabel(_tr("샘플 수: 0"))
        layout.addWidget(self.status_label)

    def update_labels(self):
        p = self.plugin
        dem_names = [lyr.name() for lyr in p.get_selected_dem_layers()]
        if not dem_names:
            self.selected_dem_label.setText(_tr("선택 DEM: 없음"))
        elif len(dem_names) == 1:
            self.selected_dem_label.setText(f"{_tr("Selected DEM")}: {dem_names[0]}")
        else:
            self.selected_dem_label.setText(f"{_tr("Selected DEM")}: " + " / ".join(dem_names))
        line_len = 0
        if p.line_geom and not p.line_geom.isEmpty():
            try:
                line_len = p.line_geom.length()
            except Exception:
                line_len = 0
        self.info_label.setText(f"{_tr("Points")}: {len(p.clicked_points)} | {_tr("Line length")}: {line_len:.3f} {_tr("map units")} | {_tr("Samples")}: {p.sample_count}")

    def draw_profile(self):
        self.update_labels()
        p = self.plugin
        data = p.profile_data
        self.figure.clear()

        if not data or len(data.get("distances", [])) < 2:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, _tr("포인트를 2개 이상 클릭하면 프로파일이 표시됩니다."), ha="center", va="center")
            ax.set_axis_off()
            self.canvas.draw()
            return

        distances = data["distances"]
        elev = data["elevations"]
        multi = data.get("multi", {})
        xs = data["xs"]
        ys = data["ys"]

        if len(multi) > 1:
            ax1 = self.figure.add_subplot(131)
            ax2 = self.figure.add_subplot(132)
            ax3 = self.figure.add_subplot(133, projection="3d")
        else:
            ax1 = self.figure.add_subplot(121)
            ax2 = None
            ax3 = self.figure.add_subplot(122, projection="3d")

        # 2D profile: if multi DEM, draw all selected DEM profiles.
        if len(multi) > 1:
            for name, vals in multi.items():
                ax1.plot(distances, vals, linewidth=0.6, label=name)
            ax1.legend(fontsize=8)
        else:
            ax1.plot(distances, elev, linewidth=0.6)
        ax1.set_title(_tr("2D 고도 프로파일"))
        ax1.set_xlabel(_tr("거리 / 지도 단위"))
        ax1.set_ylabel(_tr("고도 / DEM 단위"))
        ax1.grid(True, alpha=0.35)

        if ax2 is not None:
            names = list(multi.keys())
            base_name = names[0]
            base = multi[base_name]
            for name in names[1:]:
                diff = []
                vals = multi[name]
                for a, b in zip(vals, base):
                    diff.append(a - b if a is not None and b is not None else None)
                ax2.plot(distances, diff, linewidth=0.6, label=f"{name} - {base_name}")
            ax2.set_title(_tr("DEM 간 고도 차이 ΔZ"))
            ax2.set_xlabel(_tr("거리 / 지도 단위"))
            ax2.set_ylabel("ΔZ")
            ax2.grid(True, alpha=0.35)
            ax2.legend(fontsize=7)

        ax3.plot(xs, ys, elev, linewidth=0.6)
        ax3.scatter(xs[0], ys[0], elev[0], s=22, label=_tr("시작점"))
        ax3.scatter(xs[-1], ys[-1], elev[-1], s=22, label=_tr("끝점"))
        ax3.set_title(_tr("3D 라인 단면"))
        ax3.set_xlabel("X")
        ax3.set_ylabel("Y")
        ax3.set_zlabel(_tr("고도 Z"))
        ax3.legend(fontsize=7)
        try:
            ax3.set_box_aspect((1.8, 1.0, 0.7))
        except Exception:
            pass

        stats = p.calculate_cost(return_text=False)
        if stats:
            self.status_label.setText(
                f"{_tr("Samples")}: {len(elev)} | {_tr("Min")}: {stats['min_z']:.3f} | {_tr("Max")}: {stats['max_z']:.3f} | "
                f"{_tr("Mean")}: {stats['mean_z']:.3f} | COST: {stats['cost']:.3f} | INDEX: {stats['cost_index']:.3f}"
            )
        self.figure.suptitle("DEM Elevation Profile")
        # 개발자 정보는 여기에 절대 표시하지 않음.
        self.figure.tight_layout(rect=[0, 0, 1, 0.95])
        self.canvas.draw()


class ProfileClickTool(QgsMapToolEmitPoint):
    def __init__(self, canvas, plugin):
        super().__init__(canvas)
        self.plugin = plugin

    def canvasReleaseEvent(self, event):
        if event.button() == qt_mouse_button("RightButton"):
            self.plugin.clear_points()
            return
        pt = self.toMapCoordinates(event.pos())
        self.plugin.add_point(QgsPointXY(pt))


class DemProfilePlugin:
    def __init__(self, iface):
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.actions = []
        self.toolbar = None
        self.profile_dock = None
        self.map_tool = None
        self.clicked_points = []
        self.point_layer = None
        self.line_layer = None
        self.slope_layer = None
        self.line_geom = None
        self.profile_data = None
        self.selected_dem_ids = []
        self.sample_count = 300
        self.slope_penalty_base = 10.0
        self.slope_penalty_divisor = 10.0
        self.ascent_weight = 5.0
        setup_korean_font()

    def initGui(self):
        self.toolbar = self.iface.addToolBar("DEM Profile Click")
        self.toolbar.setObjectName("DEMProfileClick")
        self.add_action("DEM Profile Click", self.activate_tool)
        self.add_action("Clear DEM Profile Points", self.clear_points)
        self.add_action("Project CRS Info", self.show_crs_info, menu_only=True)
        self.add_action("Developer Info", self.show_dev_info, menu_only=True)

    def unload(self):
        for a in self.actions:
            self.iface.removePluginRasterMenu("DEM Click Profile", a)
            try:
                self.toolbar.removeAction(a)
            except Exception:
                pass
        if self.profile_dock:
            try:
                self.iface.removeDockWidget(self.profile_dock)
            except Exception:
                pass
        self.profile_dock = None
        self.actions = []

    def add_action(self, text, callback, menu_only=False):
        act = QAction(text, self.iface.mainWindow())
        act.triggered.connect(callback)
        self.iface.addPluginToRasterMenu("DEM Click Profile", act)
        if not menu_only and self.toolbar:
            self.toolbar.addAction(act)
        self.actions.append(act)
        return act

    def active_dem_layer(self):
        layer = self.iface.activeLayer()
        if layer and layer.type() == QgsMapLayerType.RasterLayer and layer.isValid():
            return layer
        for lyr in QgsProject.instance().mapLayers().values():
            if lyr.type() == QgsMapLayerType.RasterLayer and lyr.isValid():
                return lyr
        return None

    def get_selected_dem_layers(self):
        layers = []
        if self.selected_dem_ids:
            for lid in self.selected_dem_ids:
                lyr = QgsProject.instance().mapLayer(lid)
                if lyr and lyr.type() == QgsMapLayerType.RasterLayer and lyr.isValid():
                    layers.append(lyr)
        if not layers:
            active = self.active_dem_layer()
            if active:
                layers = [active]
        return layers

    def activate_tool(self):
        if self.active_dem_layer() is None:
            QMessageBox.warning(self.iface.mainWindow(), _tr("DEM 필요"), _tr("QGIS에 DEM 래스터를 먼저 추가하거나 선택하세요."))
            return
        if not self.selected_dem_ids:
            active = self.active_dem_layer()
            if active:
                self.selected_dem_ids = [active.id()]
        self.ensure_dock()
        self.ensure_memory_layers()
        self.map_tool = ProfileClickTool(self.canvas, self)
        self.canvas.setMapTool(self.map_tool)
        self.iface.messageBar().pushMessage("DEM Profile", _tr("지도에서 포인트를 클릭하세요. 우클릭하면 초기화됩니다."), level=Qgis.Info, duration=4)
        self.profile_dock.draw_profile()

    def ensure_dock(self):
        if not is_alive(self.profile_dock):
            self.profile_dock = ProfileDock(self, self.iface.mainWindow())
            self.iface.addDockWidget(qt_dock_area("BottomDockWidgetArea"), self.profile_dock)
        self.profile_dock.show()

    def apply_default_layer_styles(self):
        """Apply lightweight default styles for QGIS 3.x / 4.x."""
        try:
            if layer_alive(self.line_layer):
                sym = self.line_layer.renderer().symbol()
                sym.setColor(QColor("#ff9800"))
                sym.setWidth(0.6)
                self.line_layer.triggerRepaint()
        except Exception:
            pass
        try:
            if layer_alive(self.slope_layer):
                sym = self.slope_layer.renderer().symbol()
                sym.setColor(QColor("#f6c343"))
                sym.setWidth(0.6)
                self.slope_layer.triggerRepaint()
        except Exception:
            pass
        try:
            if layer_alive(self.point_layer):
                sym = self.point_layer.renderer().symbol()
                sym.setColor(QColor("#1f77b4"))
                sym.setSize(2.5)
                self.point_layer.triggerRepaint()
        except Exception:
            pass

    def ensure_memory_layers(self):
        crs_auth = QgsProject.instance().crs().authid() or "EPSG:4326"
        if not layer_alive(self.point_layer):
            self.point_layer = QgsVectorLayer(f"Point?crs={crs_auth}", "DEM_Profile_Click_Points", "memory")
            pr = self.point_layer.dataProvider()
            pr.addAttributes([QgsField("seq", QVariant.Int)])
            self.point_layer.updateFields()
            QgsProject.instance().addMapLayer(self.point_layer)
        if not layer_alive(self.line_layer):
            self.line_layer = QgsVectorLayer(f"LineString?crs={crs_auth}", "DEM_Profile_Click_Line", "memory")
            pr = self.line_layer.dataProvider()
            pr.addAttributes([QgsField("name", QVariant.String)])
            self.line_layer.updateFields()
            QgsProject.instance().addMapLayer(self.line_layer)
        if not layer_alive(self.slope_layer):
            self.slope_layer = QgsVectorLayer(f"LineString?crs={crs_auth}", "DEM_Profile_Slope_Colored_Segments", "memory")
            pr = self.slope_layer.dataProvider()
            pr.addAttributes([
                QgsField("seq", QVariant.Int),
                QgsField("slope_pct", QVariant.Double),
                QgsField("grade", QVariant.String),
                QgsField("z1", QVariant.Double),
                QgsField("z2", QVariant.Double),
            ])
            self.slope_layer.updateFields()
            QgsProject.instance().addMapLayer(self.slope_layer)

        self.apply_default_layer_styles()

    def add_point(self, pt):
        self.ensure_memory_layers()
        self.clicked_points.append(pt)
        feat = QgsFeature(self.point_layer.fields())
        feat.setGeometry(QgsGeometry.fromPointXY(pt))
        feat.setAttributes([len(self.clicked_points)])
        self.point_layer.dataProvider().addFeatures([feat])
        self.point_layer.updateExtents()
        self.update_line_layer()
        self.recompute_and_update()

    def update_line_layer(self):
        if not layer_alive(self.line_layer):
            self.ensure_memory_layers()
        self.line_layer.dataProvider().truncate()
        self.line_geom = None
        if len(self.clicked_points) >= 2:
            self.line_geom = QgsGeometry.fromPolylineXY(self.clicked_points)
            f = QgsFeature(self.line_layer.fields())
            f.setGeometry(self.line_geom)
            f.setAttributes(["clicked_line"])
            self.line_layer.dataProvider().addFeatures([f])
            self.line_layer.updateExtents()
        self.canvas.refresh()

    def clear_points(self):
        self.clicked_points = []
        self.line_geom = None
        self.profile_data = None
        self.ensure_memory_layers()
        for lyr in [self.point_layer, self.line_layer, self.slope_layer]:
            if layer_alive(lyr):
                try:
                    lyr.dataProvider().truncate()
                    lyr.updateExtents()
                except Exception:
                    pass
        if self.profile_dock:
            self.profile_dock.draw_profile()
        self.canvas.refresh()

    def select_multi_dem(self):
        dlg = MultiDemDialog(self.iface.mainWindow(), self.selected_dem_ids)
        if exec_dialog(dlg) == dialog_accepted():
            ids = dlg.get_selected_ids()
            if not ids:
                active = self.active_dem_layer()
                ids = [active.id()] if active else []
            self.selected_dem_ids = ids
            if self.profile_dock:
                self.profile_dock.update_labels()
            self.recompute_and_update()
            QMessageBox.information(self.iface.mainWindow(), _tr("복수 DEM 비교"), f"{_tr("Selected DEM count")}: {len(self.selected_dem_ids)}")

    def sample_layer_at_project_point(self, layer, pt_project):
        try:
            project_crs = QgsProject.instance().crs()
            layer_crs = layer.crs()
            pt = QgsPointXY(pt_project)
            if project_crs != layer_crs:
                tr = QgsCoordinateTransform(project_crs, layer_crs, QgsProject.instance())
                pt = tr.transform(pt)
            val, ok = layer.dataProvider().sample(pt, 1)
            if ok and val is not None and not math.isnan(float(val)):
                return float(val)
        except Exception:
            return None
        return None

    def recompute_and_update(self):
        try:
            self.compute_profile()
            self.update_slope_segments()
            if self.profile_dock:
                self.profile_dock.draw_profile()
            self.canvas.refresh()
        except Exception as e:
            QMessageBox.critical(self.iface.mainWindow(), _tr("프로파일 오류"), str(e) + "\n\n" + traceback.format_exc())

    def compute_profile(self):
        if not self.line_geom or self.line_geom.isEmpty() or len(self.clicked_points) < 2:
            self.profile_data = None
            return
        dem_layers = self.get_selected_dem_layers()
        if not dem_layers:
            self.profile_data = None
            return
        length = self.line_geom.length()
        if length <= 0:
            self.profile_data = None
            return
        n = max(2, int(self.sample_count))
        distances, xs, ys = [], [], []
        multi = {lyr.name(): [] for lyr in dem_layers}
        for i in range(n):
            d = length * i / (n - 1)
            g = self.line_geom.interpolate(d)
            pt = g.asPoint()
            distances.append(d)
            xs.append(pt.x())
            ys.append(pt.y())
            for lyr in dem_layers:
                z = self.sample_layer_at_project_point(lyr, QgsPointXY(pt))
                multi[lyr.name()].append(z)
        # primary elevation: first DEM, with None replaced by nan for plotting/3D safety
        first_name = list(multi.keys())[0]
        elev = []
        for z in multi[first_name]:
            elev.append(float('nan') if z is None else z)
        self.profile_data = {
            "distances": distances,
            "xs": xs,
            "ys": ys,
            "elevations": elev,
            "multi": multi,
            "dem_names": list(multi.keys()),
            "crs": QgsProject.instance().crs().authid(),
        }

    def slope_grade(self, slope):
        s = abs(slope)
        if s < 5:
            return _tr("완만")
        if s < 10:
            return _tr("보통")
        if s < 20:
            return _tr("급경사")
        return _tr("매우 급경사")

    def update_slope_segments(self):
        if not layer_alive(self.slope_layer):
            self.ensure_memory_layers()
        self.slope_layer.dataProvider().truncate()
        data = self.profile_data
        if not data or len(data["distances"]) < 2:
            return
        feats = []
        xs, ys, zs, ds = data["xs"], data["ys"], data["elevations"], data["distances"]
        fields = self.slope_layer.fields()
        for i in range(len(ds) - 1):
            horiz = ds[i + 1] - ds[i]
            if horiz <= 0 or math.isnan(zs[i]) or math.isnan(zs[i + 1]):
                continue
            slope = ((zs[i + 1] - zs[i]) / horiz) * 100.0
            f = QgsFeature(fields)
            f.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(xs[i], ys[i]), QgsPointXY(xs[i+1], ys[i+1])]))
            f.setAttributes([i + 1, slope, self.slope_grade(slope), zs[i], zs[i+1]])
            feats.append(f)
        if feats:
            self.slope_layer.dataProvider().addFeatures(feats)
            self.slope_layer.updateExtents()

    def calculate_cost(self, return_text=True):
        data = self.profile_data
        if not data or len(data.get("distances", [])) < 2:
            return _tr("계산할 프로파일이 없습니다.") if return_text else None
        ds, zs = data["distances"], data["elevations"]
        valid_z = [z for z in zs if z is not None and not math.isnan(z)]
        if len(valid_z) < 2:
            return _tr("유효한 고도값이 부족합니다.") if return_text else None
        total_dist = ds[-1] - ds[0]
        ascent = 0.0
        descent = 0.0
        slopes = []
        steep10 = 0.0
        steep20 = 0.0
        slope_penalty = 0.0
        for i in range(len(ds) - 1):
            if math.isnan(zs[i]) or math.isnan(zs[i+1]):
                continue
            horiz = ds[i+1] - ds[i]
            if horiz <= 0:
                continue
            dz = zs[i+1] - zs[i]
            if dz > 0:
                ascent += dz
            else:
                descent += abs(dz)
            sp = abs(dz / horiz * 100.0)
            slopes.append(sp)
            if sp >= 10:
                steep10 += horiz
            if sp >= 20:
                steep20 += horiz
            slope_penalty += horiz * max(0.0, sp - self.slope_penalty_base) / self.slope_penalty_divisor
        ascent_penalty = ascent * self.ascent_weight
        cost = total_dist + slope_penalty + ascent_penalty
        cost_index = cost / total_dist if total_dist > 0 else 0
        stats = {
            "total_dist": total_dist,
            "ascent": ascent,
            "descent": descent,
            "avg_slope": sum(slopes)/len(slopes) if slopes else 0,
            "max_slope": max(slopes) if slopes else 0,
            "steep10": steep10,
            "steep20": steep20,
            "slope_penalty": slope_penalty,
            "ascent_penalty": ascent_penalty,
            "cost": cost,
            "cost_index": cost_index,
            "min_z": min(valid_z),
            "max_z": max(valid_z),
            "mean_z": sum(valid_z)/len(valid_z),
        }
        if return_text:
            return (
                f"{_tr("총 거리")}: {total_dist:.3f}\n"
                f"{_tr("누적 상승고도")}: {ascent:.3f}\n{_tr("누적 하강고도")}: {descent:.3f}\n"
                f"{_tr("평균 절대경사")}: {stats['avg_slope']:.3f}%\n{_tr("최대 절대경사")}: {stats['max_slope']:.3f}%\n"
                f"{_tr("10% 이상 급경사 거리")}: {steep10:.3f}\n{_tr("20% 이상 급경사 거리")}: {steep20:.3f}\n"
                f"{_tr("경사 패널티")}: {slope_penalty:.3f}\n{_tr("상승 패널티")}: {ascent_penalty:.3f}\n"
                f"{_tr("총 COST")}: {cost:.3f}\nCOST INDEX: {cost_index:.3f}"
            )
        return stats

    def show_cost(self):
        QMessageBox.information(self.iface.mainWindow(), _tr("COST 계산 결과"), self.calculate_cost(return_text=True))

    def show_3d_view(self):
        if not self.profile_data:
            QMessageBox.warning(self.iface.mainWindow(), "3D VIEWING", _tr("먼저 라인을 생성하세요."))
            return
        dlg = ThreeDViewDialog(self.iface.mainWindow(), self)
        exec_dialog(dlg)

    def save_graph(self):
        if not self.profile_dock:
            return
        path, _ = QFileDialog.getSaveFileName(self.iface.mainWindow(), _tr("그래프 저장"), "dem_profile.png", "Images (*.png *.jpg *.jpeg *.pdf *.svg)")
        if path:
            # 개발자 정보 워터마크 없음.
            self.profile_dock.figure.savefig(path, dpi=300, bbox_inches="tight")
            QMessageBox.information(self.iface.mainWindow(), _tr("저장 완료"), path)

    def save_csv(self):
        data = self.profile_data
        if not data:
            QMessageBox.warning(self.iface.mainWindow(), _tr("CSV 저장"), _tr("저장할 프로파일 데이터가 없습니다."))
            return
        path, _ = QFileDialog.getSaveFileName(self.iface.mainWindow(), _tr("CSV 저장"), "dem_profile_multi.csv", "CSV (*.csv)")
        if not path:
            return
        names = data["dem_names"]
        base = names[0]
        headers = ["seq", "distance", "canvas_x", "canvas_y"]
        headers += ["elev_" + safe_name(n) for n in names]
        headers += ["diff_" + safe_name(n) + "_minus_" + safe_name(base) for n in names[1:]]
        headers += ["project_crs"]
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(headers)
            for i, d in enumerate(data["distances"]):
                row = [i+1, d, data["xs"][i], data["ys"][i]]
                vals = []
                for n in names:
                    vals.append(data["multi"][n][i])
                row += vals
                b = data["multi"][base][i]
                for n in names[1:]:
                    v = data["multi"][n][i]
                    row.append(v - b if v is not None and b is not None else None)
                row.append(data["crs"])
                w.writerow(row)
        QMessageBox.information(self.iface.mainWindow(), _tr("CSV 저장 완료"), path)

    def save_sample_points_gpkg(self):
        data = self.profile_data
        if not data:
            QMessageBox.warning(self.iface.mainWindow(), _tr("GPKG 저장"), _tr("저장할 데이터가 없습니다."))
            return
        path, _ = QFileDialog.getSaveFileName(self.iface.mainWindow(), _tr("샘플 포인트 GPKG 저장"), "dem_profile_samples.gpkg", "GeoPackage (*.gpkg)")
        if not path:
            return
        crs = QgsProject.instance().crs().authid() or "EPSG:4326"
        vl = QgsVectorLayer(f"PointZ?crs={crs}", "dem_profile_sample_points", "memory")
        pr = vl.dataProvider()
        pr.addAttributes([QgsField("seq", QVariant.Int), QgsField("dist", QVariant.Double), QgsField("z", QVariant.Double), QgsField("crs", QVariant.String)])
        vl.updateFields()
        feats = []
        for i, d in enumerate(data["distances"]):
            z = data["elevations"][i]
            if math.isnan(z):
                continue
            f = QgsFeature(vl.fields())
            f.setGeometry(QgsGeometry(QgsPoint(data["xs"][i], data["ys"][i], z)))
            f.setAttributes([i+1, d, z, crs])
            feats.append(f)
        pr.addFeatures(feats)
        vl.updateExtents()
        opts = QgsVectorFileWriter.SaveVectorOptions()
        opts.driverName = "GPKG"
        opts.layerName = "dem_profile_sample_points"
        QgsVectorFileWriter.writeAsVectorFormatV3(vl, path, QgsProject.instance().transformContext(), opts)
        QMessageBox.information(self.iface.mainWindow(), _tr("GPKG 저장 완료"), path)

    def save_3d_line_gpkg(self):
        data = self.profile_data
        if not data:
            QMessageBox.warning(self.iface.mainWindow(), _tr("3D Line 저장"), _tr("저장할 데이터가 없습니다."))
            return
        path, _ = QFileDialog.getSaveFileName(self.iface.mainWindow(), _tr("3D LineStringZ 저장"), "dem_profile_3d_line.gpkg", "GeoPackage (*.gpkg)")
        if not path:
            return
        crs = QgsProject.instance().crs().authid() or "EPSG:4326"
        vl = QgsVectorLayer(f"LineStringZ?crs={crs}", "dem_profile_3d_line", "memory")
        pr = vl.dataProvider()
        pr.addAttributes([
            QgsField("cost", QVariant.Double), QgsField("cost_idx", QVariant.Double),
            QgsField("min_z", QVariant.Double), QgsField("max_z", QVariant.Double), QgsField("mean_z", QVariant.Double)
        ])
        vl.updateFields()
        pts = []
        for x, y, z in zip(data["xs"], data["ys"], data["elevations"]):
            if not math.isnan(z):
                pts.append(QgsPoint(x, y, z))
        if len(pts) < 2:
            QMessageBox.warning(self.iface.mainWindow(), _tr("3D Line 저장"), _tr("유효한 포인트가 부족합니다."))
            return
        stats = self.calculate_cost(return_text=False)
        f = QgsFeature(vl.fields())
        f.setGeometry(QgsGeometry.fromPolyline(pts))
        f.setAttributes([stats["cost"], stats["cost_index"], stats["min_z"], stats["max_z"], stats["mean_z"]])
        pr.addFeatures([f])
        vl.updateExtents()
        opts = QgsVectorFileWriter.SaveVectorOptions()
        opts.driverName = "GPKG"
        opts.layerName = "dem_profile_3d_line"
        QgsVectorFileWriter.writeAsVectorFormatV3(vl, path, QgsProject.instance().transformContext(), opts)
        QMessageBox.information(self.iface.mainWindow(), _tr("3D Line 저장 완료"), path)

    def show_crs_info(self):
        pcrs = QgsProject.instance().crs()
        active = self.active_dem_layer()
        dem_crs = active.crs().authid() + " / " + active.crs().description() if active else _tr("선택 DEM 없음")
        text = f"""
현재 QGIS 프로젝트 좌표계
- {pcrs.authid()} / {pcrs.description()}

현재 활성 DEM 좌표계
- {dem_crs}

주요 좌표계
- EPSG:4326 / WGS84: 위경도 좌표계, 단위 degree. 위치 표시에는 좋지만 거리·경사·COST 계산에는 부적합합니다.
- EPSG:3857 / Web Mercator: 웹지도 표시용. 정밀 거리·면적 분석에는 주의가 필요합니다.
- EPSG:5179 / Korea 2000 Unified CS: 대한민국 전국 단위 미터 좌표 분석에 권장합니다.
- EPSG:5186 / Korea 2000 Central Belt 2010: 서울·경기·중부권 분석에 적합합니다.
- EPSG:5185 / Korea 2000 West Belt 2010: 서부권 분석에 적합합니다.
- EPSG:5187 / Korea 2000 East Belt 2010: 동부권 분석에 적합합니다.
- EPSG:32652 / WGS84 UTM Zone 52N: 한반도 대부분 지역에서 미터 단위 분석에 사용 가능합니다.

DEM 프로파일, 경사, COST 계산은 가능하면 프로젝트 좌표계를 미터 단위 좌표계로 설정한 뒤 사용하는 것을 권장합니다.
"""
        QMessageBox.information(self.iface.mainWindow(), _tr("프로젝트 좌표계 정보"), text)

    def show_dev_info(self):
        text = f"""
DEM Route Profile & Terrain Cost Analyzer

개발/공급: {DEV_COMPANY}
연락처: {DEV_EMAIL}

기능:
- DEM 클릭 라인 고도 프로파일
- 복수 DEM 비교
- 3D VIEWING
- COST 계산
- CSV / GeoPackage / 3D LineStringZ 저장
"""
        QMessageBox.information(self.iface.mainWindow(), _tr("개발자 정보"), text)
