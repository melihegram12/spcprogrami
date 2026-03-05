"""
SPC Pro v7.0 — Kablo Kalite İzleme Sistemi
==========================================
v4 → v7 İyileştirmeleri:
  • Grafikler: range slider, sigma bölge etiketleri, daha büyük font, daha okunaklar anotasyon
  • Nelson kuralları (8 kural) + Western Electric birlikte
  • ANOVA ile makine karşılaştırması
  • Cpk güven aralığı
  • Filtre temizleme butonu + aktif filtre özeti
  • SPC Sağlık Skoru dashboard widget
  • "Tüm Parametreler" kontrol tablosu genişletildi
  • Makine bazlı SPC özet tablosu
  • OCAP formu genişletildi (daha fazla aksiyon maddesi)
  • Run chart ve trend çizgisi eklendi
  • Histogram: KDE düzeltmesi, PPM bölgeleri
  • Phase I→II: detaylı kayma analizi, istatistiksel test
  • Tolerans tablosu: inline düzenleme + CSV import
  • Rapor: Cp/Pp/Ppk, Nelson ihlalleri eklendi
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy import stats
from io import BytesIO
import warnings, datetime
warnings.filterwarnings("ignore")

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  SAYFA AYARLARI
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
st.set_page_config(
    page_title="SPC Pro v7 | Kablo Kalite",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded",
)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  RENKLER
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
C = dict(
    blue="#1d4ed8", green="#15803d", amber="#b45309",
    red="#b91c1c",  purple="#6d28d9", teal="#0d9488",
    gray="#475569", navy="#1e3a5f",
    lgreen="#dcfce7", lyellow="#fef9c3",
    lred="#fee2e2",   lblue="#dbeafe",
    orange="#c2410c",
)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  CSS
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*, html, body, [class*="css"] { font-family:'Inter',sans-serif; }

.pg-title {
  font-size:1.85rem; font-weight:800; color:#0f172a;
  border-bottom:3px solid #1d4ed8; padding-bottom:.4rem; margin-bottom:1.2rem;
}
.sec {
  font-size:1.0rem; font-weight:700; color:#1e3a5f;
  border-left:4px solid #1d4ed8; padding-left:.75rem;
  margin:1.4rem 0 .7rem 0;
}
.kpi {
  background:#fff; border-radius:10px; padding:.85rem 1rem;
  box-shadow:0 1px 5px rgba(0,0,0,.08); text-align:center;
  border-top:4px solid #1d4ed8; margin:.2rem 0;
}
.kpi.ok   { border-top-color:#15803d; background:#f0fdf4; }
.kpi.warn { border-top-color:#b45309; background:#fffbeb; }
.kpi.bad  { border-top-color:#b91c1c; background:#fef2f2; }
.kpi.gray { border-top-color:#94a3b8; background:#f8fafc; }
.kpi-lbl  { font-size:.70rem; color:#64748b; font-weight:600;
             text-transform:uppercase; letter-spacing:.04em; margin-bottom:.2rem; }
.kpi-val  { font-size:1.45rem; font-weight:800; color:#0f172a; line-height:1.15; }
.kpi-sub  { font-size:.68rem; color:#94a3b8; margin-top:.12rem; }
.tl-ok    { background:#f0fdf4; border:1px solid #86efac;
             border-radius:7px; padding:.45rem .75rem; margin:.2rem 0; font-size:.83rem; }
.tl-warn  { background:#fffbeb; border:1px solid #fcd34d;
             border-radius:7px; padding:.45rem .75rem; margin:.2rem 0; font-size:.83rem; }
.tl-bad   { background:#fef2f2; border:1px solid #fca5a5;
             border-radius:7px; padding:.45rem .75rem; margin:.2rem 0; font-size:.83rem; }
.box-info { background:#eff6ff; border-left:4px solid #3b82f6;
             padding:.65rem 1rem; border-radius:8px; font-size:.83rem; margin:.4rem 0; }
.box-warn { background:#fffbeb; border-left:4px solid #f59e0b;
             padding:.65rem 1rem; border-radius:8px; font-size:.83rem; margin:.4rem 0; }
.box-bad  { background:#fef2f2; border-left:4px solid #ef4444;
             padding:.65rem 1rem; border-radius:8px; font-size:.83rem; margin:.4rem 0; }
.box-ok   { background:#f0fdf4; border-left:4px solid #22c55e;
             padding:.65rem 1rem; border-radius:8px; font-size:.83rem; margin:.4rem 0; }
.rule-bad { background:#fef2f2; border:1px solid #fca5a5; border-radius:6px;
             padding:.38rem .7rem; margin:.2rem 0; font-size:.81rem; color:#991b1b; }
.rule-ok  { background:#f0fdf4; border:1px solid #86efac; border-radius:6px;
             padding:.38rem .7rem; margin:.2rem 0; font-size:.81rem; color:#166534; }
.ph1 { background:#dbeafe; color:#1e40af; padding:.12rem .45rem;
        border-radius:4px; font-size:.73rem; font-weight:700; }
.ph2 { background:#fef3c7; color:#92400e; padding:.12rem .45rem;
        border-radius:4px; font-size:.73rem; font-weight:700; }
.red-badge { background:#fee2e2; color:#991b1b; padding:.2rem .55rem;
              border-radius:10px; font-size:.75rem; font-weight:700; }
.filter-badge { background:#dbeafe; color:#1e40af; padding:.15rem .5rem;
                border-radius:8px; font-size:.72rem; font-weight:700; }
.health-score { font-size:2.5rem; font-weight:900; line-height:1; }
section[data-testid="stSidebar"] { background:#f1f5f9; }

/* Tablo stilini iyileştir */
.dataframe { font-size:0.82rem !important; }
/* v7: KPI title tooltip */
.kpi[title]:hover::after {
    content: attr(title);
    position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%);
    background: #1e3a5f; color: white; padding: .3rem .6rem;
    border-radius: 6px; font-size: .72rem; white-space: nowrap;
    z-index: 1000; pointer-events: none;
}
.kpi { position: relative; }
/* v6: yoğun veri badge */
.density-ok { color: #166534; }
.density-warn { color: #854d0e; }
.density-bad { color: #9a3412; }
</style>
""", unsafe_allow_html=True)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  PARAMETRE TANIMI
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
PARAMS = {
    "Ort. İzolasyon"  : {"col":"Ort. İzolasyon",  "unit":"mm",    "icon":"🔵"},
    "Min. İzolasyon"  : {"col":"Min. İzolasyon",  "unit":"mm",    "icon":"🔹"},
    "Kopma"           : {"col":"Kopma",            "unit":"N/mm²", "icon":"💪"},
    "Uzama"           : {"col":"Uzama",            "unit":"%",     "icon":"📏"},
    "İç Çap"          : {"col":"İç Çap",           "unit":"mm",    "icon":"⭕"},
    "Dış Çap"         : {"col":"Dış Çap",          "unit":"mm",    "icon":"🔴"},
    "Direnç"          : {"col":"Direnç",           "unit":"Ω/km",  "icon":"⚡"},
    "Tel Çapı"        : {"col":"Tel Çapı",         "unit":"mm",    "icon":"🔗"},
    "Sıyırma"         : {"col":"Sıyırma",          "unit":"N",     "icon":"✂️"},
    "Ort. Soğuk Çap"  : {"col":"Ort. Soğuk Çap",  "unit":"mm",    "icon":"❄️"},
    "Ort. Sıcak Çap"  : {"col":"Ort. Sıcak Çap",  "unit":"mm",    "icon":"🌡️"},
    "Ort. Ovallik"    : {"col":"Ort. Ovallik",     "unit":"mm",    "icon":"🔷"},
}

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  NELSON & OCAP
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
NELSON_RULES = {
    1: {"title":"3σ Dışında Nokta",           "sev":"high",
        "desc":"1 nokta ±3σ dışında",
        "cause":"Ani malzeme/makine değişimi veya ölçüm hatası"},
    2: {"title":"9 Ardışık Aynı Tarafta",     "sev":"medium",
        "desc":"9 ardışık nokta ortalamadan aynı tarafta",
        "cause":"Proses ortalaması kaymış"},
    3: {"title":"6 Ardışık Monoton Trend",    "sev":"medium",
        "desc":"6 ardışık sürekli artış veya azalış",
        "cause":"Takım aşınması, termal sürüklenme veya malzeme lot değişimi"},
    4: {"title":"14 Ardışık Dönüşümlü",       "sev":"low",
        "desc":"14 ardışık nokta sürekli yukarı-aşağı dönüşümlü",
        "cause":"İki değişen kaynak (vardiya/lot/malzeme) arası karışım"},
    5: {"title":"3'ten 2'si 2σ Dışında",      "sev":"medium",
        "desc":"3 ardışık noktadan 2'si aynı tarafta 2σ dışında",
        "cause":"Proses kayması başlıyor"},
    6: {"title":"5'ten 4'ü 1σ Dışında",       "sev":"medium",
        "desc":"5 ardışık noktadan 4'ü aynı tarafta 1σ dışında",
        "cause":"Proses merkezden uzaklaşıyor"},
    7: {"title":"15 Ardışık 1σ İçinde",       "sev":"low",
        "desc":"15 ardışık nokta ±1σ içinde (aşırı kontrol)",
        "cause":"Proses kontrolü çok sıkı veya veri tabakalanmış"},
    8: {"title":"8 Ardışık 1σ Dışında",       "sev":"medium",
        "desc":"8 ardışık nokta ±1σ dışında (her iki taraf)",
        "cause":"İki farklı proses karışımı (bimodal dağılım)"},
}

OCAP = {
    1: {"actions":["Ölçüm cihazı kalibrasyonunu kontrol et",
                   "Hammadde sertifikasını ve lot numarasını incele",
                   "Makine parametrelerini (sıcaklık/hız/basınç) gözden geçir",
                   "Aksiyon formunu doldur, kalite müdürünü bilgilendir",
                   "Şüpheli bobini karantinaya al ve yeniden ölç"]},
    2: {"actions":["Son 10 üretimi gözden geçir",
                   "Vardiya/setup değişimi oldu mu kontrol et",
                   "Hammadde lot değişikliği zamanlamasına bak",
                   "Ortalama kaymasını raporla ve makine yeniden ayarlamayı değerlendir"]},
    3: {"actions":["Kesici/form takımı aşınmasını kontrol et",
                   "Ekstrüder sıcaklık profilini izle",
                   "Malzeme silo seviyesini ve nem içeriğini kontrol et",
                   "Servis ve bakım departmanını bilgilendir"]},
    4: {"actions":["İki farklı hammadde kaynağı olup olmadığını araştır",
                   "Vardiya değişimi saatlerini veri ile karşılaştır",
                   "Dönüşüm noktalarını kayıt defteri ile doğrula"]},
    5: {"actions":["Proses kayması başlıyor — Son 10 üretimi izle",
                   "Makine sıcaklık profilini kayıt et",
                   "Otomatik alarm sistemini devreye al"]},
    6: {"actions":["Ekstrüder hat aşınma/sürtünme kontrolü yap",
                   "Haç kafa ve kalıp temizliğini kontrol et",
                   "Sarım gerilimi ve bobin ağırlığını doğrula"]},
    7: {"actions":["Aşırı kontrol mi var? Gereksiz ayar yapılıyor olabilir",
                   "Veri toplanma yöntemini gözden geçir (tabakalanma şüphesi)",
                   "Kontrol limitleri geniş mi? Yeniden hesapla"]},
    8: {"actions":["İki farklı proses karışımı şüphesi",
                   "Malzeme/makine kaynaklarını ayrı analiz et",
                   "Veri toplama yöntemini ve örnekleme planını gözden geçir"]},
}

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  TOLERANS TABLOSU
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
TOL_COLS = ["Prefix",
            "İzo_USL","İzo_LSL","Minİzo_USL","Minİzo_LSL",
            "Kopma_LSL","Uzama_LSL",
            "Direnç_USL",
            "DışÇap_USL","DışÇap_LSL",
            "TelÇapı_USL","TelÇapı_LSL",
            "SoğukÇap_USL","SoğukÇap_LSL",
            "SıcakÇap_USL","SıcakÇap_LSL",
            "Ovallik_USL","Ovallik_LSL",
            "Sıyırma_USL","Sıyırma_LSL"]

DEFAULT_TOL = [
    ["MK-00.22", 0.35, 0.23, 0.32, 0.21, 10.0, 125, 84.0, 1.40, 1.10, 0.165, 0.135, None, None, None, None, None, None, None, None],
    ["MK-00.30", 0.38, 0.26, 0.35, 0.24, 10.0, 125, 62.0, 1.65, 1.35, 0.185, 0.155, None, None, None, None, None, None, None, None],
    ["MK-00.35", 0.39, 0.27, 0.36, 0.25, 10.0, 125, 52.0, 1.70, 1.40, 0.195, 0.165, None, None, None, None, None, None, None, None],
    ["MK-00.50", 0.40, 0.28, 0.38, 0.26, 10.0, 125, 38.0, 1.75, 1.38, 0.205, 0.168, None, None, None, None, None, None, None, None],
    ["EB-00.50", 0.40, 0.28, 0.38, 0.26, 10.0, 125, 38.0, 1.75, 1.38, 0.205, 0.168, None, None, None, None, None, None, None, None],
    ["RW-00.50", 0.40, 0.28, 0.38, 0.26, 10.0, 125, 38.0, 1.75, 1.38, 0.205, 0.168, None, None, None, None, None, None, None, None],
    ["SC-00.50", 0.40, 0.28, 0.38, 0.26, 10.0, 125, 38.0, 1.75, 1.38, 0.205, 0.168, None, None, None, None, None, None, None, None],
    ["MK-00.75", 0.44, 0.30, 0.41, 0.28, 10.0, 125, 26.0, 2.10, 1.70, 0.215, 0.178, None, None, None, None, None, None, None, None],
    ["RW-00.75", 0.44, 0.30, 0.41, 0.28, 10.0, 125, 26.0, 2.10, 1.70, 0.215, 0.178, None, None, None, None, None, None, None, None],
    ["MK-01.00", 0.46, 0.32, 0.43, 0.30, 10.0, 125, 19.5, 2.35, 1.90, 0.225, 0.188, None, None, None, None, None, None, None, None],
    ["RW-01.00", 0.46, 0.32, 0.43, 0.30, 10.0, 125, 19.5, 2.35, 1.90, 0.225, 0.188, None, None, None, None, None, None, None, None],
    ["MK-01.25", 0.50, 0.35, 0.46, 0.32, 10.0, 125, 15.5, 2.65, 2.15, 0.265, 0.220, None, None, None, None, None, None, None, None],
    ["MK-01.50", 0.54, 0.38, 0.49, 0.35, 10.0, 125, 13.3, 2.85, 2.35, 0.265, 0.220, None, None, None, None, None, None, None, None],
    ["MK-02.50", 0.58, 0.40, 0.54, 0.37, 10.0, 125,  7.98,3.90, 3.20, 0.315, 0.258, None, None, None, None, None, None, None, None],
    ["MK-03.00", 0.62, 0.44, 0.57, 0.41, 10.0, 125,  6.64,4.30, 3.55, 0.315, 0.258, None, None, None, None, None, None, None, None],
    ["MK-04.00", 0.68, 0.48, 0.62, 0.44, 10.0, 125,  4.95,5.00, 4.10, 0.315, 0.258, None, None, None, None, None, None, None, None],
    ["MK-06.00", 0.72, 0.52, 0.67, 0.48, 10.0, 125,  3.30,5.60, 4.75, 0.315, 0.258, None, None, None, None, None, None, None, None],
]

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  YARDIMCI FONKSİYONLAR
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
def f(v, d=4):
    if not has_value(v):
        return "—"
    return f"{v:,.{d}f}"

def cpk_level(cpk):
    if not has_value(cpk): return ("—","Limit Yok","gray", C["gray"])
    cpk = float(cpk)
    if cpk >= 1.67: return ("🌟","Mükemmel","ok",   C["green"])
    if cpk >= 1.33: return ("✅","İyi",      "ok",   C["green"])
    if cpk >= 1.00: return ("⚠️","Kabul",    "warn", C["amber"])
    return              ("❌","Yetersiz",   "bad",  C["red"])

def has_value(v) -> bool:
    if v is None: return False
    try:
        if pd.isna(v):
            return False
    except Exception:
        pass
    if isinstance(v, (float, np.floating)) and not np.isfinite(v):
        return False
    return True

def health_score(metrics_list):
    """0-100 arasında SPC sağlık skoru."""
    if not metrics_list: return 0, "gray"
    scores = []
    for m in metrics_list:
        if m is None: continue
        oc_pct = m["out_ctrl"] / m["n"] * 100 if m["n"] > 0 else 0
        cpk = m.get("cpk")
        s = 100
        s -= min(oc_pct * 10, 50)
        if has_value(cpk):
            if cpk < 1.0:  s -= 30
            elif cpk < 1.33: s -= 15
            elif cpk < 1.67: s -= 5
        scores.append(max(0, s))
    if not scores: return 0, "gray"
    avg = sum(scores) / len(scores)
    color = "#15803d" if avg >= 80 else ("#b45309" if avg >= 60 else "#b91c1c")
    return round(avg), color


# 
#  YOö VERI ADAPTASYON YARDIMCISI (v6 yeni)
# 
def density_style(n: int) -> dict:
    """Veri yoğunluğuna göre grafik stili döndürür.
    
    n < 200   → büyük nokta + çizgi (standart)
    200-500   → orta nokta + ince çizgi
    500-1000  → küçük nokta, çizgi yok
    > 1000    → mini nokta, çizgi yok (örnekleme önerilir)
    """
    if n < 200:
        return {"mode": "lines+markers", "marker_size": 7, "line_width": 1.8, "opacity": 0.85, "use_gl": False}
    elif n < 500:
        return {"mode": "lines+markers", "marker_size": 4, "line_width": 1.2, "opacity": 0.75, "use_gl": False}
    elif n < 1000:
        return {"mode": "markers", "marker_size": 3, "line_width": 1.0, "opacity": 0.65, "use_gl": False}
    else:
        return {"mode": "markers", "marker_size": 2, "line_width": 0.8, "opacity": 0.55, "use_gl": False}

def smart_sample(data: pd.Series, x_ax, max_pts: int, method: str = "Düzenli",
                 violation_mask=None) -> tuple:
    """Yüksek veri yoğunluğunda akıllı örnekleme yapar.
    
    İhlal noktaları ve sınır noktaları daima dahil edilir.
    Geriye kalan noktalar eşit aralıklı veya rastgele seçilir.
    """
    n = len(data)
    if n <= max_pts:
        return data, x_ax, None, list(range(n))  # Örnekleme gerekmez
    
    # İhlal ve sınır noktalarını koru
    must_keep = set()
    if violation_mask is not None:
        must_keep.update(np.where(violation_mask)[0].tolist())
    
    # Kalan slotları doldur
    remaining_slots = max_pts - len(must_keep)
    all_indices = list(range(n))
    optional = [i for i in all_indices if i not in must_keep]
    
    if remaining_slots <= 0:
        chosen = sorted(must_keep)
    else:
        if method == "Rastgele":
            import random
            sampled = random.sample(optional, min(remaining_slots, len(optional)))
        else:  # Düzenli
            step = max(1, len(optional) // remaining_slots)
            sampled = optional[::step][:remaining_slots]
        chosen = sorted(must_keep | set(sampled))
    
    sampled_idx = pd.Index(chosen)
    d_out = data.iloc[sampled_idx].reset_index(drop=True)
    x_out = x_ax.iloc[sampled_idx].reset_index(drop=True) if hasattr(x_ax, "iloc") else [x_ax[i] for i in chosen]
    
    note = f"⚡ {n:,} ölçüm → {len(chosen):,} gösteriliyor (örnekleme aktif)"
    return d_out, x_out, note, chosen

def density_badge(n: int, n_shown: int = None) -> str:
    """Veri yoğunluğu için HTML rozeti."""
    display_n = n_shown if n_shown else n
    if n < 200:
        return f'<span style="background:#f0fdf4;border:1px solid #86efac;border-radius:6px;padding:.15rem .5rem;font-size:.75rem;color:#166534;">📊 {display_n} ölçüm</span>'
    elif n < 500:
        return f'<span style="background:#fefce8;border:1px solid #fde047;border-radius:6px;padding:.15rem .5rem;font-size:.75rem;color:#854d0e;">📊 {display_n} ölçüm — yoğun veri</span>'
    elif n < 1000:
        return f'<span style="background:#fff7ed;border:1px solid #fb923c;border-radius:6px;padding:.15rem .5rem;font-size:.75rem;color:#9a3412;">📊 {display_n}/{n} ölçüm — optimize görünüm</span>'
    else:
        return f'<span style="background:#fef2f2;border:1px solid #fca5a5;border-radius:6px;padding:.15rem .5rem;font-size:.75rem;color:#991b1b;">📊 {display_n}/{n} ölçüm — örnekleme aktif</span>'

def auto_chart_interpretation(m: dict, param_name: str, unit: str, viols: list) -> str:
    """Grafik istatistiklerinden otomatik yorum metni üretir."""
    lines = []
    oc_pct = m["out_ctrl"] / m["n"] * 100 if m["n"] > 0 else 0
    
    # Kontrol durumu
    if oc_pct == 0:
        lines.append(" Tüm ölçümler kontrol limitleri içinde — proses istatistiksel olarak kontrol altında.")
    elif oc_pct <= 5:
        lines.append(f" {m['out_ctrl']} nokta ({oc_pct:.1f}%) kontrol dışı — hafif kararsızlık, kök neden araştırılmalı.")
    else:
        lines.append(f"🔴 {m['out_ctrl']} nokta ({oc_pct:.1f}%) kontrol dışı — proses KONTROL DIŞI, acil müdahale gerekli.")

    # Cpk yorumu
    cpk = m.get("cpk")
    if has_value(cpk):
        if cpk >= 1.67:
            lines.append(f"🌟 Cpk = {cpk:.3f}  Proses mükemmel yeterli (hedef  1.67).")
        elif cpk >= 1.33:
            lines.append(f" Cpk = {cpk:.3f}  Proses yeterli (hedef  1.33).")
        elif cpk >= 1.00:
            lines.append(f" Cpk = {cpk:.3f}  Sınırda kabul — iyileştirme planı yapın.")
        else:
            lines.append(f" Cpk = {cpk:.3f}  Proses YETERSİZ — ıskarta/yeniden işleme riski yüksek.")

    # Spesifikasyon dööö
    if m.get("out_spec", 0) > 0:
        lines.append(f"🚨 {m['out_spec']} ölçüm spesifikasyon dışı (müşteri toleransı aşıldı).")

    # Normallik
    norm_p = m.get("norm_p")
    if has_value(norm_p) and norm_p < 0.05:
        lines.append(f"📐 Shapiro-Wilk p={norm_p:.4f} < 0.05  Normal dağılım reddedildi; Cpk yorumlarında dikkatli olun.")

    # Nelson ihlalleri özet
    if viols:
        high_sev = [v for v in viols if v.get("sev") == "high"]
        if high_sev:
            lines.append(f"🔴 {len(high_sev)} yüksek öncelikli Nelson kuralı ihlali - hemen müdahale gerekiyor.")

    return " &nbsp;|&nbsp; ".join(lines) if lines else " Yorum için yeterli veri yok."


# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  GRAFİK STİL AYARLARI (geliştirilmiş)
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
def apply_range_selector(fig, row=None, col=None):
    """Zaman grafiklere range selector ekler."""
    kwargs = dict(
        rangeselector=dict(
            buttons=[
                dict(count=7,  label="7G", step="day",  stepmode="backward"),
                dict(count=14, label="14G",step="day",  stepmode="backward"),
                dict(step="all", label="Tümü"),
            ],
            bgcolor="#f1f5f9", activecolor="#1d4ed8",
            font=dict(size=11), x=0, y=1.08,
        ),
        rangeslider=dict(visible=True, thickness=0.05, bgcolor="#f8fafc"),
    )
    if row is not None:
        fig.update_xaxes(**kwargs, row=row, col=col)
    else:
        fig.update_xaxes(**kwargs)
    return fig

def style_time_chart(fig, y_title="", x_title="Üretim Zamanı",
                     height=480, margin_r=150, margin_t=55,
                     add_range_selector=True):
    fig.update_layout(
        height=height,
        template="plotly_white",
        margin=dict(l=65, r=margin_r, t=margin_t, b=55),
        legend=dict(orientation="h", y=1.10, x=0, xanchor="left",
                    font=dict(size=12)),
        hovermode="x unified",
        font=dict(size=12),
    )
    xaxis_kwargs = dict(
        title=dict(text=x_title, font=dict(size=13)),
        showgrid=True,
        gridcolor="rgba(148,163,184,0.2)",
        showline=True,
        linecolor="#cbd5e1",
        linewidth=1,
        zeroline=False,
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="dot",
        spikethickness=1,
        tickfont=dict(size=11),
    )
    if add_range_selector:
        xaxis_kwargs["rangeselector"] = dict(
            buttons=[
                dict(count=7,  label="7G",  step="day",  stepmode="backward"),
                dict(count=14, label="14G", step="day",  stepmode="backward"),
                dict(step="all", label="Tümü"),
            ],
            bgcolor="#f1f5f9", activecolor="#1d4ed8",
            font=dict(size=11), x=0, y=1.08,
        )
        xaxis_kwargs["rangeslider"] = dict(visible=True, thickness=0.04, bgcolor="#f8fafc")
        fig.update_layout(height=height + 30)  # range slider için ekstra yükseklik
    fig.update_xaxes(**xaxis_kwargs)
    fig.update_yaxes(
        title=dict(text=y_title, font=dict(size=13)),
        showgrid=True,
        gridcolor="rgba(148,163,184,0.2)",
        showline=True,
        linecolor="#cbd5e1",
        linewidth=1,
        zeroline=False,
        tickfont=dict(size=11),
    )
    return fig

def style_dist_chart(fig, x_title="", y_title="", height=380):
    fig.update_layout(
        height=height,
        template="plotly_white",
        margin=dict(l=65, r=40, t=50, b=55),
        legend=dict(orientation="h", y=1.10, x=0, xanchor="left", font=dict(size=12)),
        hovermode="closest",
        font=dict(size=12),
    )
    for ax_kw in [dict(title=dict(text=x_title, font=dict(size=13)), showgrid=True,
                       gridcolor="rgba(148,163,184,0.2)", showline=True,
                       linecolor="#cbd5e1", zeroline=False, tickfont=dict(size=11))]:
        fig.update_xaxes(**ax_kw)
    fig.update_yaxes(
        title=dict(text=y_title, font=dict(size=13)),
        showgrid=True, gridcolor="rgba(148,163,184,0.2)",
        showline=True, linecolor="#cbd5e1", zeroline=False, tickfont=dict(size=11),
    )
    return fig

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  VERİ YÜKLEME
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# 
#  SAYFA REHBERİ ö Açıklayıcı metodoloji kutularırö (v6 yeni)
# 
def page_guide(title: str, summary: str, methodology: str = "", tips: str = ""):
    """Her sayfa için genişletilebilir metodoloji/rehber kutusu gösterir."""
    # Kısa özet her zaman görünür
    st.markdown(
        f'''<div class="box-info">
        <b>{title}</b><br><span style="font-size:.86rem">{summary}</span>
        </div>''', unsafe_allow_html=True
    )
    if methodology or tips:
        with st.expander("📖 Metodoloji & Kullanım Rehberi", expanded=False):
            if methodology:
                st.markdown(f"**📐 Yöntem:**\n{methodology}")
            if tips:
                st.markdown(f"**💡 Pratik İpuçları:**\n{tips}")

def _short_selected(values, all_label="Tümü", max_items=3):
    vals = [str(v).strip() for v in (values or []) if str(v).strip()]
    if not vals:
        return all_label
    if len(vals) <= max_items:
        return ", ".join(vals)
    return ", ".join(vals[:max_items]) + f" (+{len(vals)-max_items})"

def rewinder_col(df: pd.DataFrame) -> str | None:
    if "_Rewinder" in df.columns:
        return "_Rewinder"
    if "Rewinder" in df.columns:
        return "Rewinder"
    return None

def scope_label(sel_mak_list, sel_rew, sel_pfx="Tümü"):
    m_cnt = len(sel_mak_list) if sel_mak_list else 0
    rew_selected = bool(sel_rew and sel_rew != "Tümü")
    pfx_selected = bool(sel_pfx and sel_pfx != "Tümü")
    parts = []
    if m_cnt == 1:       parts.append(f"Makine: {sel_mak_list[0]}")
    elif m_cnt > 1:      parts.append(f"{m_cnt} makine")
    if rew_selected:     parts.append(f"Rewinder: {sel_rew}")
    if pfx_selected:     parts.append(f"Prefix: {sel_pfx}")
    return " | ".join(parts) if parts else "Genel kapsam (filtrelenmiş tüm kayıtlar)"

def build_scope_summary(
    df_filtered: pd.DataFrame,
    df_total: pd.DataFrame,
    sel_mak_list,
    sel_rew,
    sel_dur_list,
    sel_kod_tipi,
    sel_kesit,
    sel_yapi,
    sel_renk,
    sel_pfx,
    sel_urun,
    sel_hafta,
    sel_ay,
):
    total_n = len(df_total)
    filt_n = len(df_filtered)
    kept_pct = (filt_n / total_n * 100) if total_n > 0 else 0.0

    rcol = rewinder_col(df_filtered)
    mak_n = int(df_filtered["Makine"].nunique()) if "Makine" in df_filtered.columns else 0
    rew_n = 0
    if rcol:
        rew_n = int(
            df_filtered[rcol]
            .astype(str)
            .replace({"": "(Boş)", "nan": "(Boş)"})
            .nunique()
        )

    lines = [
        f"Kayıt: <b>{filt_n:,}</b> / {total_n:,} (%{kept_pct:.1f})",
        f"Makine filtresi: <b>{_short_selected(sel_mak_list, 'Tümü')}</b>",
        f"Rewinder filtresi: <b>{sel_rew if sel_rew else 'Tümü'}</b>",
    ]
    if sel_dur_list:
        lines.append(f"Durum filtresi: <b>{_short_selected(sel_dur_list, 'Tümü')}</b>")
    if sel_kod_tipi != "Tümü":
        lines.append(f"Kod tipi: <b>{sel_kod_tipi}</b>")
    if sel_kesit != "Tümü":
        lines.append(f"Kesit: <b>{sel_kesit}</b>")
    if sel_yapi != "Tümü":
        lines.append(f"Yapı: <b>{sel_yapi}</b>")
    if sel_renk != "Tümü":
        lines.append(f"Renk (son kod): <b>{sel_renk}</b>")
    if sel_pfx != "Tümü":
        lines.append(f"Ürün prefix: <b>{sel_pfx}</b>")
    if sel_urun != "Tümü":
        lines.append(f"Ürün kodu: <b>{sel_urun}</b>")
    if sel_hafta != "Tümü":
        lines.append(f"Hafta: <b>{sel_hafta}</b>")
    if sel_ay != "Tümü":
        lines.append(f"Ay: <b>{sel_ay}</b>")

    lines.append(f"Kalan grup sayısı: Makine <b>{mak_n}</b>, Rewinder <b>{rew_n}</b>")

    return {
        "label": scope_label(sel_mak_list, sel_rew, sel_pfx),
        "lines": lines,
        "machine_groups": mak_n,
        "rewinder_groups": rew_n,
        "rewinder_col": rcol,
    }

def render_scope_card(scope_info: dict, title="Aktif analiz kapsamı"):
    body = "<br>".join(scope_info.get("lines", []))
    st.markdown(
        f'<div class="box-info"><b>{title}</b><br>'
        f'<span style="font-size:.84rem"><b>{scope_info.get("label","")}</b></span><br>'
        f'<span style="font-size:.80rem">{body}</span></div>',
        unsafe_allow_html=True,
    )

def cpk_explanation_box(m: dict):
    """Cpk/Ppk değerleri için detaylı açıklama kutusu."""
    cpk = m.get("cpk")
    ppk = m.get("ppk")
    
    lines = ["| Gösterge | Değer | Yorum |", "|---|---|---|"]
    
    if has_value(cpk):
        iv, il, cls, _ = cpk_level(cpk)
        lines.append(f"| **Cpk** | {cpk:.4f} | {iv} {il} — kısa vadeli proses yeterliliği |")
    if has_value(ppk):
        iv2, il2, cls2, _ = cpk_level(ppk)
        lines.append(f"| **Ppk** | {ppk:.4f} | {iv2} {il2} — uzun vadeli proses performansı |")
    if has_value(m.get("cp")):
        lines.append(f"| **Cp** | {m['cp']:.4f} | Tolerans / proses yayılımı oranı |")
    if has_value(m.get("pp")):
        lines.append(f"| **Pp** | {m['pp']:.4f} | Uzun vadeli Cp eşdeğeri |")
    if has_value(m.get("sigma_level")):
        lines.append(f"| **Sigma Seviyesi** | {m['sigma_level']:.2f} | Cpk×3 |")
    if has_value(m.get("ppm")):
        ppm_txt = f"{m['ppm']:,.0f} PPM" if m['ppm'] < 999999 else "> 999,999 PPM"
        lines.append(f"| **Tahmini Hata** | {ppm_txt} | Normal dağılım varsayımı ile |")
    
    if len(lines) > 2:
        st.markdown("\n".join(lines))
    
    # Cpk güven aralığı
    if has_value(m.get("cpk_lo")) and has_value(m.get("cpk_hi")):
        st.caption(f"📊 Cpk %95 Güven Aralığı: [{m['cpk_lo']:.4f}, {m['cpk_hi']:.4f}] (n={m['n']})")
    
    # Cpk referans tablosu
    st.markdown("""
<div style='font-size:.78rem;background:#f8fafc;border-radius:6px;padding:.6rem 1rem;margin-top:.3rem;'>
<b>Cpk Referans Değerleri:</b><br>
🌟 Cpk  1.67  Mükemmel (Six Sigma hedefi, < 1 PPM)<br>
 Cpk  1.33  İyi (Endüstri standardı, ~63 PPM)<br>
 Cpk  1.00  Sınırda kabul (~2,700 PPM)<br>
 Cpk < 1.00  Yetersiz (yüksek hata oranı)
</div>
""", unsafe_allow_html=True)

def nelson_rule_card(rule_num: int, points: list, data_len: int):
    """Nelson kural ihlali için detaylı kart."""
    nr = NELSON_RULES.get(rule_num, {})
    oc = OCAP.get(rule_num, {})
    sev_colors = {"high": "#fee2e2", "medium": "#fef9c3", "low": "#eff6ff"}
    sev_icons  = {"high": "🔴", "medium": "🟡", "low": "🔵"}
    sev = nr.get("sev", "low")
    
    bg = sev_colors.get(sev, "#f8fafc")
    icon = sev_icons.get(sev, "🔵")
    pct = len(points) / data_len * 100 if data_len > 0 else 0
    
    st.markdown(f"""
<div style='background:{bg};border-radius:8px;padding:.7rem 1rem;margin:.3rem 0;
            border-left:4px solid {"#dc2626" if sev=="high" else "#d97706" if sev=="medium" else "#3b82f6"}'>
<b>{icon} Kural {rule_num} — {nr.get("title","")}</b>
<span style='float:right;font-size:.78rem;color:#64748b'>{len(points)} nokta / {pct:.1f}%</span><br>
<span style='font-size:.82rem;color:#374151'>📌 <b>Açıklama:</b> {nr.get("desc","")}</span><br>
<span style='font-size:.82rem;color:#7f1d1d'>🔬 <b>Olası Neden:</b> {nr.get("cause","")}</span>
</div>
""", unsafe_allow_html=True)
    
    if oc.get("actions"):
        with st.expander(f"📋 OCAP Aksiyon Planı — Kural {rule_num}", expanded=False):
            st.markdown("**Ne yapmalısınız?**")
            for j, a in enumerate(oc["actions"], 1):
                priority = "🚨" if j == 1 else ("" if j == 2 else "")
                st.markdown(f"{priority} **Adım {j}:** {a}")
            st.caption("Not: Aksiyonlar öncelik sırasına göre listelenmiştir. İlk adımdan başlayın.")


def split_product_code(product_code: str) -> tuple[str, str, str, str]:
    parts = [part.strip() for part in str(product_code).split("-") if str(part).strip()]
    if not parts:
        return "", "", "", ""

    code_type = parts[0] if len(parts) >= 1 else ""
    section = parts[1] if len(parts) >= 2 else ""
    if len(parts) <= 2:
        return code_type, section, "", ""
    if len(parts) == 3:
        return code_type, section, parts[2], ""

    structure = parts[2] if len(parts) == 4 else "-".join(parts[2:-1])
    color_code = parts[3] if len(parts) == 4 else parts[-1]
    return code_type, section, structure, color_code


def build_product_prefix(code_type: str, section: str, structure: str = "") -> str:
    """_Prefix = TİP-KESİT-YAPI (renk dahil değil)"""
    parts = [p for p in [code_type, section, structure] if p]
    return "-".join(parts) if parts else ""


@st.cache_data(show_spinner="Veri yükleniyor…")
def load_df(source) -> pd.DataFrame:
    name = source.name if hasattr(source, "name") else str(source)
    try:
        if name.lower().endswith(".csv"):
            df = pd.read_csv(source)
        else:
            try:    df = pd.read_excel(source, engine="openpyxl")
            except: df = pd.read_excel(source, engine="xlrd")
    except Exception as e:
        st.error(f"Dosya okunamadı: {e}"); st.stop()

    df.columns = [str(c).strip() for c in df.columns]
    # Kaynak veri kolon adı typo düzeltmesi
    df.rename(columns={"Min. İzonlasyon": "Min. İzolasyon"}, inplace=True)

    if "Üretim Tarihi" in df.columns:
        def _pd(v):
            if pd.isna(v): return pd.NaT
            if isinstance(v, (int, float)):
                try: return pd.Timestamp("1899-12-30") + pd.to_timedelta(float(v), unit="D")
                except: return pd.NaT
            return pd.to_datetime(v, errors="coerce")
        df["Üretim Tarihi"] = df["Üretim Tarihi"].apply(_pd)

    NUM = ["Uzunluk(m)","Tel Sayısı","Ort. İzolasyon","Min. İzolasyon",
           "Kopma","Uzama","İç Çap","Dış Çap","Direnç","Tel Çapı"]
    for c in NUM:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    if "Üretim Tarihi" in df.columns:
        df["_Tarih"]    = df["Üretim Tarihi"].dt.date
        df["_Hafta"]    = df["Üretim Tarihi"].dt.isocalendar().week.astype("Int64")
        df["_HaftaLbl"] = df["_Hafta"].apply(lambda w: f"Hafta {w}" if pd.notna(w) else "?")

    if "Ürün Kodu" in df.columns:
        parts = df["Ürün Kodu"].fillna("").astype(str).map(split_product_code)
        parts_df = pd.DataFrame(parts.tolist(), columns=["_KodTipi", "_Kesit", "_Yapi", "_Renk"], index=df.index)
        for col in parts_df.columns:
            df[col] = parts_df[col]
        df["_Prefix"] = [
            build_product_prefix(code_type, section, structure) or str(product_code)[:9]
            for code_type, section, structure, product_code
            in zip(df["_KodTipi"], df["_Kesit"], df["_Yapi"], df["Ürün Kodu"])
        ]

    if "Rewinder" in df.columns:
        df["_Rewinder"] = df["Rewinder"].astype(str).str.strip().replace({"":"Direkt","nan":"Direkt"})

    if "Üretim Tarihi" in df.columns:
        df = df.sort_values("Üretim Tarihi")
    return df.reset_index(drop=True)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  İSTATİSTİK
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
def spc_metrics(data: pd.Series, usl=None, lsl=None) -> dict | None:
    d = data.dropna()
    n = len(d)
    if n < 2: return None
    mean  = d.mean()
    std_s = d.std(ddof=1)
    mr    = d.diff().abs().dropna()
    mr_mean = mr.mean() if len(mr) > 0 else 0.0
    sigma_w = mr_mean / 1.128 if mr_mean > 0 else std_s
    ucl = mean + 3 * sigma_w
    lcl = mean - 3 * sigma_w
    mr_ucl = 3.267 * mr_mean

    cp = cpk = cpu = cpl = pp = ppk = ppm = sigma_level = None
    if sigma_w == 0:
        return dict(
            mean=mean, std=std_s, sigma_w=0, n=n,
            ucl=mean, lcl=mean, mr_mean=0, mr_ucl=0,
            cp=None, cpk=None, cpu=None, cpl=None,
            pp=None, ppk=None, ppm=None, sigma_level=None,
            cpk_lo=None, cpk_hi=None, norm_p=None,
            skew=float(stats.skew(d)), kurt=float(stats.kurtosis(d)),
            min=float(d.min()), max=float(d.max()), median=float(d.median()),
            q1=float(d.quantile(.25)), q3=float(d.quantile(.75)),
            out_ctrl=0, out_spec=0,
            _zero_sigma=True,
        )
    if has_value(usl) and has_value(lsl) and sigma_w > 0:
        cp  = (usl - lsl) / (6 * sigma_w)
        cpu = (usl - mean) / (3 * sigma_w)
        cpl = (mean - lsl) / (3 * sigma_w)
        cpk = min(cpu, cpl)
    if has_value(usl) and has_value(lsl) and std_s > 0:
        ppu = (usl - mean) / (3 * std_s)
        ppl = (mean - lsl) / (3 * std_s)
        pp  = (usl - lsl) / (6 * std_s)
        ppk = min(ppu, ppl)
    # PPM: tek taraflı tolerans desteği (düzeltildi)
    if sigma_w > 0 and (has_value(usl) or has_value(lsl)):
        ppm = 0.0
        if has_value(usl):
            z_u = (usl - mean) / sigma_w
            ppm += (1 - stats.norm.cdf(z_u)) * 1e6
        if has_value(lsl):
            z_l = (mean - lsl) / sigma_w
            ppm += stats.norm.cdf(-z_l) * 1e6
        if has_value(cpk) and cpk > 0:
            sigma_level = cpk * 3

    # Cpk güven aralığı (Bissell yaklaşımı)
    cpk_lo = cpk_hi = None
    if has_value(cpk) and n >= 10:
        se_cpk = np.sqrt(1/(9*n) + cpk**2/(2*(n-1)))
        cpk_lo = cpk - 1.96 * se_cpk
        cpk_hi = cpk + 1.96 * se_cpk

    norm_p = None
    if 3 <= n <= 5000:
        try: _, norm_p = stats.shapiro(d)
        except: pass

    out_ctrl = int(((d > ucl) | (d < lcl)).sum())
    out_spec = 0
    if has_value(usl): out_spec += int((d > usl).sum())
    if has_value(lsl): out_spec += int((d < lsl).sum())

    return dict(
        mean=mean, std=std_s, sigma_w=sigma_w, n=n,
        ucl=ucl, lcl=lcl, mr_mean=mr_mean, mr_ucl=mr_ucl,
        cp=cp, cpk=cpk, cpu=cpu, cpl=cpl,
        pp=pp, ppk=ppk, ppm=ppm, sigma_level=sigma_level,
        cpk_lo=cpk_lo, cpk_hi=cpk_hi,
        norm_p=norm_p,
        skew=float(stats.skew(d)), kurt=float(stats.kurtosis(d)),
        min=float(d.min()), max=float(d.max()), median=float(d.median()),
        q1=float(d.quantile(.25)), q3=float(d.quantile(.75)),
        out_ctrl=out_ctrl, out_spec=out_spec,
    )

def nelson_rules(data: pd.Series, mean: float, sigma: float):
    """8 Nelson kuralını kontrol eder."""
    violations, all_pts = [], set()
    n = len(data)
    if n < 8: return violations, []
    a = data.values

    # Kural 1: 1 nokta 3σ dışında
    r1 = [i for i,v in enumerate(a) if abs(v - mean) > 3*sigma]
    if r1: violations.append({"rule":1, "pts":r1, "sev":"high"})

    # Kural 2: 9 ardışık aynı tarafta
    r2 = []
    for i in range(8, n):
        seg = a[i-8:i+1]
        if np.all(seg > mean) or np.all(seg < mean):
            r2.append(i)
    if r2: violations.append({"rule":2, "pts":r2, "sev":"medium"})

    # Kural 3: 6 ardışık monoton trend
    r3 = []
    for i in range(5, n):
        seg = a[i-5:i+1]
        diffs = np.diff(seg)
        if np.all(diffs > 0) or np.all(diffs < 0):
            r3.append(i)
    if r3: violations.append({"rule":3, "pts":r3, "sev":"medium"})

    # Kural 4: 14 ardışık dönüşümlü
    r4 = []
    for i in range(13, n):
        seg = a[i-13:i+1]
        diffs = np.diff(seg)
        if np.all(diffs[::2] > 0) and np.all(diffs[1::2] < 0):
            r4.append(i)
        elif np.all(diffs[::2] < 0) and np.all(diffs[1::2] > 0):
            r4.append(i)
    if r4: violations.append({"rule":4, "pts":r4, "sev":"low"})

    # Kural 5: 3'ten 2'si 2σ dışında (aynı taraf)
    r5 = []
    for i in range(2, n):
        seg = a[i-2:i+1]
        above = np.sum(seg - mean > 2*sigma)
        below = np.sum(mean - seg > 2*sigma)
        if above >= 2 or below >= 2:
            r5.append(i)
    if r5: violations.append({"rule":5, "pts":r5, "sev":"medium"})

    # Kural 6: 5'ten 4'ü 1σ dışında (aynı taraf)
    r6 = []
    for i in range(4, n):
        seg = a[i-4:i+1]
        above = np.sum(seg - mean > sigma)
        below = np.sum(mean - seg > sigma)
        if above >= 4 or below >= 4:
            r6.append(i)
    if r6: violations.append({"rule":6, "pts":r6, "sev":"medium"})

    # Kural 7: 15 ardışık ±1σ içinde
    r7 = []
    for i in range(14, n):
        seg = a[i-14:i+1]
        if np.all(np.abs(seg - mean) < sigma):
            r7.append(i)
    if r7: violations.append({"rule":7, "pts":r7, "sev":"low"})

    # Kural 8: 8 ardışık ±1σ dışında (her iki taraf)
    r8 = []
    for i in range(7, n):
        seg = a[i-7:i+1]
        if np.all(np.abs(seg - mean) > sigma):
            r8.append(i)
    if r8: violations.append({"rule":8, "pts":r8, "sev":"medium"})

    for v in violations:
        all_pts.update(v["pts"])
    return violations, list(all_pts)

def western_electric_rules(data: pd.Series, mean: float, sigma: float):
    """Western Electric 4 kuralı (Zone rules)."""
    d = pd.to_numeric(data, errors="coerce").dropna()
    a = d.values
    n = len(a)
    if n < 3 or not has_value(sigma) or sigma <= 0:
        return [], []

    violations, all_pts = [], set()

    # WE-1: 1 nokta 3σ dışında
    r1 = [i for i, v in enumerate(a) if abs(v - mean) > 3 * sigma]
    if r1:
        violations.append({"rule": "WE1", "title": "1 nokta 3σ dışında", "pts": r1, "sev": "high"})

    # WE-2: 3 ardışık noktadan 2'si 2σ dışında (aynı taraf)
    r2 = []
    for i in range(2, n):
        seg = a[i - 2:i + 1]
        hi = np.sum(seg > mean + 2 * sigma)
        lo = np.sum(seg < mean - 2 * sigma)
        if hi >= 2 or lo >= 2:
            r2.append(i)
    if r2:
        violations.append({"rule": "WE2", "title": "3'ten 2'si 2σ dışında", "pts": r2, "sev": "medium"})

    # WE-3: 5 ardışık noktadan 4'ü 1σ dışında (aynı taraf)
    r3 = []
    for i in range(4, n):
        seg = a[i - 4:i + 1]
        hi = np.sum(seg > mean + sigma)
        lo = np.sum(seg < mean - sigma)
        if hi >= 4 or lo >= 4:
            r3.append(i)
    if r3:
        violations.append({"rule": "WE3", "title": "5'ten 4'ü 1σ dışında", "pts": r3, "sev": "medium"})

    # WE-4: 8 ardışık nokta ortalamanın aynı tarafında
    r4 = []
    for i in range(7, n):
        seg = a[i - 7:i + 1]
        if np.all(seg > mean) or np.all(seg < mean):
            r4.append(i)
    if r4:
        violations.append({"rule": "WE4", "title": "8 ardışık aynı tarafta", "pts": r4, "sev": "low"})

    for v in violations:
        all_pts.update(v["pts"])
    return violations, sorted(all_pts)

def compute_cusum(data, mean, sigma, k=0.5, h=5.0):
    n, K, H = len(data), k*sigma, h*sigma
    cp, cm = np.zeros(n), np.zeros(n)
    for i in range(1, n):
        xi = data.iloc[i]
        cp[i] = max(0, cp[i-1] + (xi - mean) - K)
        cm[i] = max(0, cm[i-1] - (xi - mean) - K)
    sp = np.where(cp > H)[0].tolist()
    sm = np.where(cm > H)[0].tolist()
    return cp, cm, H, sp, sm

def compute_ewma(data, mean, sigma, lam=0.2, L=3.0):
    n = len(data)
    ev = np.zeros(n); ev[0] = mean
    for i in range(1, n):
        ev[i] = lam * data.iloc[i] + (1 - lam) * ev[i-1]
    ucl_e = np.array([mean + L*sigma*np.sqrt(lam/(2-lam)*(1-(1-lam)**(2*(i+1)))) for i in range(n)])
    lcl_e = 2*mean - ucl_e
    sigs  = [i for i in range(n) if ev[i] > ucl_e[i] or ev[i] < lcl_e[i]]
    return ev, ucl_e, lcl_e, sigs

def change_point(data, min_size=5):
    n = len(data)
    if n < 2*min_size: return None, None, None
    best_idx, best_p = None, 1.0
    for i in range(min_size, n - min_size):
        s1, s2 = data.iloc[:i], data.iloc[i:]
        if len(s1) < 2 or len(s2) < 2: continue
        if s1.std() == 0 or s2.std() == 0: continue
        try:
            _, p = stats.ttest_ind(s1, s2, equal_var=False)
            if p < best_p: best_p, best_idx = p, i
        except: pass
    if best_idx is None: return None, None, None
    return best_idx, best_p, (float(data.iloc[:best_idx].mean()), float(data.iloc[best_idx:].mean()))

def get_tol(prefix: str, tol_df: pd.DataFrame) -> dict | None:
    """Prefix = TİP-KESİT-YAPI; tolerans tablosu TİP-KESİT (8 karakter) ile eşleşir."""
    if tol_df is None or tol_df.empty:
        return None
    # _Prefix'ten TİP-KESİT kısmını al (ilk 2 segment)
    tip_kesit = "-".join(prefix.split("-")[:2]) if prefix else ""
    row = tol_df[tol_df["Prefix"].apply(lambda p: "-".join(str(p).split("-")[:2])) == tip_kesit]
    if row.empty: return None
    return row.iloc[0].to_dict()

def tol_limits(tol_row: dict, param: str):
    usl_map = {"Ort. İzolasyon":"İzo_USL","Min. İzolasyon":"Minİzo_USL",
               "Dış Çap":"DışÇap_USL","Direnç":"Direnç_USL","Tel Çapı":"TelÇapı_USL",
               "Ort. Soğuk Çap":"SoğukÇap_USL","Ort. Sıcak Çap":"SıcakÇap_USL",
               "Ort. Ovallik":"Ovallik_USL","Sıyırma":"Sıyırma_USL"}
    lsl_map = {"Ort. İzolasyon":"İzo_LSL","Min. İzolasyon":"Minİzo_LSL",
               "Kopma":"Kopma_LSL","Uzama":"Uzama_LSL",
               "Dış Çap":"DışÇap_LSL","Tel Çapı":"TelÇapı_LSL",
               "Ort. Soğuk Çap":"SoğukÇap_LSL","Ort. Sıcak Çap":"SıcakÇap_LSL",
               "Ort. Ovallik":"Ovallik_LSL","Sıyırma":"Sıyırma_LSL"}
    u = tol_row.get(usl_map.get(param), None)
    l = tol_row.get(lsl_map.get(param), None)
    u = float(u) if has_value(u) else None
    l = float(l) if has_value(l) else None
    return u, l


def capability_by_group(
    df_src: pd.DataFrame,
    value_col: str,
    group_cols: list[str],
    usl=None,
    lsl=None,
    min_n: int = 2,
):
    """Seçilen ölçüm kolonu için grup bazlı Cpk/Ppk özetini döndürür."""
    if not group_cols:
        return pd.DataFrame(), "Gruplama kolonu seçilemedi."
    missing = [c for c in ([value_col] + group_cols) if c not in df_src.columns]
    if missing:
        return pd.DataFrame(), f"Eksik kolon(lar): {', '.join(missing)}"

    d = df_src[[value_col] + group_cols].copy()
    d[value_col] = pd.to_numeric(d[value_col], errors="coerce")
    d = d.dropna(subset=[value_col]).copy()
    if d.empty:
        return pd.DataFrame(), "Gruplama için geçerli ölçüm verisi bulunamadı."

    # Birden fazla grup kolonu varsa tek anahtar oluştur.
    if len(group_cols) == 1:
        gkey = d[group_cols[0]].astype(str)
    else:
        gkey = d[group_cols].astype(str).agg(" | ".join, axis=1)
    d["_grp_key"] = gkey.replace({"nan": "(Boş)", "": "(Boş)"}).fillna("(Boş)")

    rows = []
    for grp, gdf in d.groupby("_grp_key", sort=False):
        series = pd.to_numeric(gdf[value_col], errors="coerce").dropna()
        n = len(series)
        if n < max(2, int(min_n)):
            continue
        met = spc_metrics(series, usl, lsl) or spc_metrics(series)
        if met is None:
            continue
        iv, il, _, _ = cpk_level(met.get("cpk"))
        rows.append({
            "Grup": str(grp),
            "n": int(met["n"]),
            "Ortalama": round(float(met["mean"]), 4),
            "σ(W)": round(float(met["sigma_w"]), 4),
            "Std": round(float(met["std"]), 4),
            "Ctrl Dışı": int(met["out_ctrl"]),
            "Spec Dışı": int(met["out_spec"]),
            "Cpk": round(float(met["cpk"]), 3) if has_value(met.get("cpk")) else np.nan,
            "Ppk": round(float(met["ppk"]), 3) if has_value(met.get("ppk")) else np.nan,
            "Durum": f"{iv} {il}",
        })

    out = pd.DataFrame(rows)
    if out.empty:
        return out, "Gruplarda yeterli örneklem yok (min_n filtresi nedeniyle sonuç üretilemedi)."
    if "Cpk" in out.columns:
        out = out.sort_values(["Cpk", "n"], ascending=[True, False], na_position="last")
    else:
        out = out.sort_values("n", ascending=False)
    return out.reset_index(drop=True), None

XBAR_R_CONST = {
    2: {"A2": 1.880, "D3": 0.000, "D4": 3.267},
    3: {"A2": 1.023, "D3": 0.000, "D4": 2.574},
    4: {"A2": 0.729, "D3": 0.000, "D4": 2.282},
    5: {"A2": 0.577, "D3": 0.000, "D4": 2.114},
    6: {"A2": 0.483, "D3": 0.000, "D4": 2.004},
    7: {"A2": 0.419, "D3": 0.076, "D4": 1.924},
    8: {"A2": 0.373, "D3": 0.136, "D4": 1.864},
    9: {"A2": 0.337, "D3": 0.184, "D4": 1.816},
    10: {"A2": 0.308, "D3": 0.223, "D4": 1.777},
}

XBAR_S_CONST = {
    2: {"A3": 2.659, "B3": 0.000, "B4": 3.267},
    3: {"A3": 1.954, "B3": 0.000, "B4": 2.568},
    4: {"A3": 1.628, "B3": 0.000, "B4": 2.266},
    5: {"A3": 1.427, "B3": 0.000, "B4": 2.089},
    6: {"A3": 1.287, "B3": 0.030, "B4": 1.970},
    7: {"A3": 1.182, "B3": 0.118, "B4": 1.882},
    8: {"A3": 1.099, "B3": 0.185, "B4": 1.815},
    9: {"A3": 1.032, "B3": 0.239, "B4": 1.761},
    10: {"A3": 0.975, "B3": 0.284, "B4": 1.716},
    11: {"A3": 0.927, "B3": 0.321, "B4": 1.679},
    12: {"A3": 0.886, "B3": 0.354, "B4": 1.646},
    13: {"A3": 0.850, "B3": 0.382, "B4": 1.618},
    14: {"A3": 0.817, "B3": 0.406, "B4": 1.594},
    15: {"A3": 0.789, "B3": 0.428, "B4": 1.572},
}

def prepare_variable_subgroups(df: pd.DataFrame, value_col: str, subgroup_col: str | None = None,
                               subgroup_size: int = 5) -> pd.DataFrame:
    dfx = df.copy()
    dfx[value_col] = pd.to_numeric(dfx[value_col], errors="coerce")
    dfx = dfx.dropna(subset=[value_col]).copy()
    rows = []

    if subgroup_col and subgroup_col in dfx.columns:
        for grp, gdf in dfx.groupby(subgroup_col, sort=False):
            vals = gdf[value_col].dropna().tolist()
            if len(vals) < 2:
                continue
            arr = np.array(vals, dtype=float)
            rows.append({
                "subgroup": str(grp),
                "n": len(arr),
                "mean": float(np.mean(arr)),
                "range": float(np.max(arr) - np.min(arr)),
                "std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
            })
    else:
        vals = dfx[value_col].dropna().tolist()
        subgroup_size = max(2, int(subgroup_size))
        for i in range(0, len(vals), subgroup_size):
            chunk = vals[i:i + subgroup_size]
            if len(chunk) < 2:
                continue
            arr = np.array(chunk, dtype=float)
            rows.append({
                "subgroup": f"G{i // subgroup_size + 1}",
                "n": len(arr),
                "mean": float(np.mean(arr)),
                "range": float(np.max(arr) - np.min(arr)),
                "std": float(np.std(arr, ddof=1)),
            })

    if not rows:
        return pd.DataFrame()

    sub = pd.DataFrame(rows)
    target_n = int(sub["n"].mode().iloc[0])
    sub = sub[sub["n"] == target_n].reset_index(drop=True)
    return sub

def compute_xbar_r_chart(sub_df: pd.DataFrame):
    if sub_df.empty or sub_df["n"].nunique() != 1:
        return None, "X̄-R için sabit alt grup büyüklüğü gereklidir."
    n = int(sub_df["n"].iloc[0])
    c = XBAR_R_CONST.get(n)
    if c is None:
        return None, f"X̄-R sabitleri yalnızca n=2..10 için tanımlı (mevcut n={n})."
    xbar = sub_df["mean"].astype(float).values
    r = sub_df["range"].astype(float).values
    xbarbar = float(np.mean(xbar))
    rbar = float(np.mean(r))
    ucl_x = xbarbar + c["A2"] * rbar
    lcl_x = xbarbar - c["A2"] * rbar
    ucl_r = c["D4"] * rbar
    lcl_r = max(0.0, c["D3"] * rbar)
    return {
        "n": n, "subgroup": sub_df["subgroup"].tolist(),
        "xbar": xbar, "r": r,
        "cl_x": xbarbar, "ucl_x": ucl_x, "lcl_x": lcl_x,
        "cl_r": rbar, "ucl_r": ucl_r, "lcl_r": lcl_r,
    }, None

def compute_xbar_s_chart(sub_df: pd.DataFrame):
    if sub_df.empty or sub_df["n"].nunique() != 1:
        return None, "X̄-S için sabit alt grup büyüklüğü gereklidir."
    n = int(sub_df["n"].iloc[0])
    c = XBAR_S_CONST.get(n)
    if c is None:
        return None, f"X̄-S sabitleri yalnızca n=2..15 için tanımlı (mevcut n={n})."
    xbar = sub_df["mean"].astype(float).values
    s = sub_df["std"].astype(float).values
    xbarbar = float(np.mean(xbar))
    sbar = float(np.mean(s))
    ucl_x = xbarbar + c["A3"] * sbar
    lcl_x = xbarbar - c["A3"] * sbar
    ucl_s = c["B4"] * sbar
    lcl_s = max(0.0, c["B3"] * sbar)
    return {
        "n": n, "subgroup": sub_df["subgroup"].tolist(),
        "xbar": xbar, "s": s,
        "cl_x": xbarbar, "ucl_x": ucl_x, "lcl_x": lcl_x,
        "cl_s": sbar, "ucl_s": ucl_s, "lcl_s": lcl_s,
    }, None

def compute_attribute_chart(defect_series, chart_type="P", sample_size_series=None, x_labels=None):
    d = pd.to_numeric(pd.Series(defect_series), errors="coerce")
    chart_type = chart_type.upper()
    x_in = pd.Series(x_labels) if x_labels is not None else None

    if chart_type in ["P", "NP", "U"]:
        if sample_size_series is None:
            return None, "Bu kart için örneklem büyüklüğü sütunu gerekli."
        n = pd.to_numeric(pd.Series(sample_size_series), errors="coerce")
        mask = d.notna() & n.notna() & (n > 0)
        d, n = d[mask].reset_index(drop=True), n[mask].reset_index(drop=True)
        if x_in is not None:
            x_in = x_in[mask].reset_index(drop=True)
    else:
        mask = d.notna() & (d >= 0)
        d = d[mask].reset_index(drop=True)
        if x_in is not None:
            x_in = x_in[mask].reset_index(drop=True)
        n = None

    if len(d) < 2:
        return None, "Hesaplama için en az 2 nokta gerekli."

    x = x_in.astype(str).tolist() if x_in is not None else [f"G{i + 1}" for i in range(len(d))]

    if chart_type == "P":
        p = d / n
        pbar = float(d.sum() / n.sum())
        sig = np.sqrt(np.maximum((pbar * (1 - pbar)) / n, 0))
        ucl = np.clip(pbar + 3 * sig, 0, 1)
        lcl = np.clip(pbar - 3 * sig, 0, 1)
        return {"x": x, "y": p.values, "cl": pbar, "ucl": ucl.values, "lcl": lcl.values,
                "title": "P Kartı", "ylabel": "Hatalı Oranı (p)"}, None

    if chart_type == "NP":
        if n.nunique() != 1:
            return None, "NP kartı için örneklem büyüklüğü sabit olmalıdır."
        n0 = float(n.iloc[0])
        pbar = float(d.sum() / n.sum())
        npbar = n0 * pbar
        sig = np.sqrt(max(n0 * pbar * (1 - pbar), 0))
        ucl = npbar + 3 * sig
        lcl = max(0.0, npbar - 3 * sig)
        return {"x": x, "y": d.values, "cl": npbar, "ucl": ucl, "lcl": lcl,
                "title": "NP Kartı", "ylabel": "Hatalı Adet (np)"}, None

    if chart_type == "C":
        cbar = float(d.mean())
        sig = np.sqrt(max(cbar, 0))
        ucl = cbar + 3 * sig
        lcl = max(0.0, cbar - 3 * sig)
        return {"x": x, "y": d.values, "cl": cbar, "ucl": ucl, "lcl": lcl,
                "title": "C Kartı", "ylabel": "Hata Sayısı (c)"}, None

    if chart_type == "U":
        u = d / n
        ubar = float(d.sum() / n.sum())
        sig = np.sqrt(np.maximum(ubar / n, 0))
        ucl = np.maximum(0, ubar + 3 * sig)
        lcl = np.maximum(0, ubar - 3 * sig)
        return {"x": x, "y": u.values, "cl": ubar, "ucl": ucl.values, "lcl": lcl.values,
                "title": "U Kartı", "ylabel": "Birim Başına Hata (u)"}, None

    return None, "Desteklenmeyen kart tipi."

def fig_control_chart_series(x, y, cl, ucl, lcl, title="", y_title=""):
    y_s = pd.Series(y).astype(float).reset_index(drop=True)
    n = len(y_s)
    x_vals = list(x) if x is not None else [f"G{i + 1}" for i in range(n)]

    if np.isscalar(ucl):
        ucl_s = pd.Series([float(ucl)] * n)
    else:
        ucl_s = pd.Series(ucl).astype(float).reset_index(drop=True)

    if np.isscalar(lcl):
        lcl_s = pd.Series([float(lcl)] * n)
    else:
        lcl_s = pd.Series(lcl).astype(float).reset_index(drop=True)

    out_m = (y_s > ucl_s) | (y_s < lcl_s)
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=x_vals, y=y_s, mode="lines+markers", name="Noktalar",
        line=dict(color=C["blue"], width=1.8),
        marker=dict(size=6, color=C["blue"]),
        hovertemplate="Değer: %{y:.4f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=x_vals, y=[cl] * n, mode="lines", name=f"CL={cl:.4f}",
        line=dict(color=C["green"], width=2.0),
        hovertemplate="CL: %{y:.4f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=x_vals, y=ucl_s, mode="lines", name="UCL",
        line=dict(color=C["red"], dash="dash", width=1.9),
        hovertemplate="UCL: %{y:.4f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=x_vals, y=lcl_s, mode="lines", name="LCL",
        line=dict(color=C["red"], dash="dash", width=1.9),
        fill="tonexty", fillcolor="rgba(220,38,38,0.06)",
        hovertemplate="LCL: %{y:.4f}<extra></extra>",
    ))

    if out_m.any():
        fig.add_trace(go.Scatter(
            x=np.array(x_vals)[out_m.values], y=y_s[out_m].values, mode="markers",
            name=f"Kontrol Dışı ({int(out_m.sum())})",
            marker=dict(color=C["red"], size=11, symbol="x", line=dict(width=2.0)),
            hovertemplate="Kontrol dışı: %{y:.4f}<extra></extra>",
        ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=14)),
        height=430, template="plotly_white",
        margin=dict(l=65, r=40, t=55, b=70),
        legend=dict(orientation="h", y=1.08, x=0),
        hovermode="x unified", font=dict(size=12),
    )
    fig.update_xaxes(
        title=dict(text="Alt Grup / Zaman", font=dict(size=13)),
        showgrid=True, gridcolor="rgba(148,163,184,0.2)",
        showline=True, linecolor="#cbd5e1", zeroline=False,
        tickangle=-35 if n > 16 else 0, tickfont=dict(size=11),
    )
    fig.update_yaxes(
        title=dict(text=y_title, font=dict(size=13)),
        showgrid=True, gridcolor="rgba(148,163,184,0.2)",
        showline=True, linecolor="#cbd5e1", zeroline=False,
        tickfont=dict(size=11),
    )
    return fig, int(out_m.sum())

def _msa_get_series(df: pd.DataFrame, col_name: str) -> pd.Series:
    s = df[col_name]
    # Aynı isimli birden fazla kolon varsa ilkini kullanarak 1-D seri garantile.
    if isinstance(s, pd.DataFrame):
        if s.shape[1] == 0:
            return pd.Series(index=df.index, dtype="object")
        s = s.iloc[:, 0]
    return s


def compute_gage_rr_anova(msa_df: pd.DataFrame, part_col: str, operator_col: str, value_col: str):
    if part_col == operator_col:
        return None, "Parça ve Operatör kolonları farklı olmalıdır."
    if value_col in (part_col, operator_col):
        return None, "Ölçüm kolonu Parça/Operatör kolonundan farklı olmalıdır."

    try:
        d = pd.DataFrame({
            "_part": _msa_get_series(msa_df, part_col),
            "_op": _msa_get_series(msa_df, operator_col),
            "_val": pd.to_numeric(_msa_get_series(msa_df, value_col), errors="coerce"),
        })
    except Exception as exc:
        return None, f"MSA kolonları okunamadı: {exc}"

    d = d.dropna(subset=["_part", "_op", "_val"]).copy()
    if len(d) < 12:
        return None, "MSA için veri yetersiz (en az 12 satır önerilir)."

    # Dengesiz tekrarları dengelemek için her hücrede minimum tekrar kadar veri kullanılır.
    d = d.sort_values(["_part", "_op"]).copy()
    cnt = d.groupby(["_part", "_op"])["_val"].size()
    if cnt.empty:
        return None, "Parça-Operatör kesişimlerinde veri bulunamadı."
    r = int(cnt.min())
    if r < 2:
        return None, "Her Parça-Operatör hücresinde en az 2 tekrar gerekli."
    d = d.groupby(["_part", "_op"], group_keys=False).head(r)

    p = d["_part"].nunique()
    o = d["_op"].nunique()
    if p < 2 or o < 2:
        return None, "Gage R&R için en az 2 parça ve 2 operatör gereklidir."

    grand = float(d["_val"].mean())
    part_mean = d.groupby("_part")["_val"].mean()
    op_mean = d.groupby("_op")["_val"].mean()
    cell_mean = d.groupby(["_part", "_op"])["_val"].mean()

    ss_part = o * r * float(((part_mean - grand) ** 2).sum())
    ss_op = p * r * float(((op_mean - grand) ** 2).sum())

    ss_po = 0.0
    for (part, op), m in cell_mean.items():
        ss_po += (m - part_mean.loc[part] - op_mean.loc[op] + grand) ** 2
    ss_po *= r

    tmp = d.join(cell_mean.rename("_cm"), on=["_part", "_op"])
    ss_repeat = float(((tmp["_val"] - tmp["_cm"]) ** 2).sum())

    df_part = p - 1
    df_op = o - 1
    df_po = (p - 1) * (o - 1)
    df_repeat = p * o * (r - 1)
    if min(df_part, df_op, df_po, df_repeat) <= 0:
        return None, "ANOVA serbestlik dereceleri geçersiz."

    ms_part = ss_part / df_part
    ms_op = ss_op / df_op
    ms_po = ss_po / df_po
    ms_repeat = ss_repeat / df_repeat

    var_repeat = max(ms_repeat, 0.0)
    var_op = max((ms_op - ms_po) / (p * r), 0.0)
    var_po = max((ms_po - ms_repeat) / r, 0.0)
    var_part = max((ms_part - ms_po) / (o * r), 0.0)

    var_grr = var_repeat + var_op + var_po
    var_total = var_grr + var_part
    if var_total <= 0:
        return None, "Varyans bileşenleri hesaplanamadı (toplam varyans <= 0)."

    sd_repeat = np.sqrt(var_repeat)
    sd_repro = np.sqrt(var_op + var_po)
    sd_grr = np.sqrt(var_grr)
    sd_part = np.sqrt(var_part)
    sd_total = np.sqrt(var_total)

    pct_ev = sd_repeat / sd_total * 100
    pct_av = sd_repro / sd_total * 100
    pct_grr = sd_grr / sd_total * 100
    pct_pv = sd_part / sd_total * 100
    ndc = (1.41 * sd_part / sd_grr) if sd_grr > 0 else np.inf

    return {
        "rows": len(d), "parts": p, "operators": o, "repeats": r,
        "ms_part": ms_part, "ms_op": ms_op, "ms_po": ms_po, "ms_repeat": ms_repeat,
        "var_repeat": var_repeat, "var_op": var_op, "var_po": var_po, "var_part": var_part,
        "sd_repeat": sd_repeat, "sd_repro": sd_repro, "sd_grr": sd_grr,
        "sd_part": sd_part, "sd_total": sd_total,
        "pct_ev": pct_ev, "pct_av": pct_av, "pct_grr": pct_grr, "pct_pv": pct_pv,
        "ndc": ndc,
    }, None

def grr_comment(pct_grr: float):
    if pct_grr < 10:
        return "✅ Ölçüm sistemi iyi (GRR < 10%)", "ok"
    if pct_grr <= 30:
        return "⚠️ Ölçüm sistemi koşullu kabul (10-30%)", "warn"
    return "❌ Ölçüm sistemi yetersiz (GRR > 30%)", "bad"

def fig_stability_chart(msa_df: pd.DataFrame, value_col: str, time_col: str):
    if value_col == time_col:
        return None
    try:
        d = pd.DataFrame({
            "_time": pd.to_datetime(_msa_get_series(msa_df, time_col), errors="coerce"),
            "_val": pd.to_numeric(_msa_get_series(msa_df, value_col), errors="coerce"),
        })
    except Exception:
        return None
    d = d.dropna(subset=["_time", "_val"]).copy()
    if d.empty:
        return None
    d = d.sort_values("_time")
    if len(d) < 3:
        return None
    m = float(d["_val"].mean())
    s = float(d["_val"].std(ddof=1))
    ucl, lcl = m + 3 * s, m - 3 * s
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=d["_time"], y=d["_val"], mode="lines+markers", name="Ölçüm",
        line=dict(color=C["blue"], width=1.8), marker=dict(size=6),
        hovertemplate="%{x|%d.%m.%Y %H:%M}<br>Ölçüm=%{y:.4f}<extra></extra>",
    ))
    fig.add_hline(y=m, line_color=C["green"], line_width=2.0, annotation_text=f" CL={m:.4f}")
    fig.add_hline(y=ucl, line_color=C["red"], line_dash="dash", annotation_text=f" UCL={ucl:.4f}")
    fig.add_hline(y=lcl, line_color=C["red"], line_dash="dash", annotation_text=f" LCL={lcl:.4f}")
    fig.update_layout(title="Stability (Kararlılık) Grafiği", template="plotly_white", height=360)
    style_time_chart(fig, y_title="Ölçüm", add_range_selector=False, height=360, margin_r=120, margin_t=55)
    return fig

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  GRAFİKLER (iyileştirilmiş)
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
def fig_imr(data, x_ax, m, usl=None, lsl=None, title="",
            viol_pts=None, cp_idx=None, show_trend=False,
            max_pts=None, sample_method="Düzenli"):
    """
    I (Bireysel) Kontrol Grafiği — v7 Yoğun Veri + Akıllı Örnekleme
    
    n < 200   → Büyük nokta + çizgi (standart görünüm)
    n 200-500 → Orta nokta + ince çizgi  
    n > 500   → Küçük nokta (örnekleme aktif)
    İhlal noktaları her zaman belirgin kırmızı yıldız olarak gösterilir.
    """
    mean, sigma = m["mean"], m["sigma_w"]
    ucl, lcl    = m["ucl"],  m["lcl"]
    n_total     = len(data)

    def _normalize_idx_list(values, upper_bound):
        if not values:
            return []
        out = []
        for v in values:
            try:
                i = int(v)
            except Exception:
                continue
            if 0 <= i < upper_bound:
                out.append(i)
        return sorted(set(out))

    # Akıllı örnekleme
    sampling_note = None
    orig_viol_pts = _normalize_idx_list(viol_pts, n_total)
    cp_idx_int = None
    if cp_idx is not None:
        try:
            cp_idx_int = int(cp_idx)
        except Exception:
            cp_idx_int = None

    if max_pts is not None and n_total > max_pts:
        viol_mask = None
        if orig_viol_pts:
            viol_mask = np.zeros(n_total, dtype=bool)
            for vi in orig_viol_pts:
                viol_mask[vi] = True
        data, x_ax, sampling_note, chosen = smart_sample(data, x_ax, max_pts, sample_method, viol_mask)

        pos_map = {old_i: new_i for new_i, old_i in enumerate(chosen)}
        viol_pts = [pos_map[i] for i in orig_viol_pts if i in pos_map]
        cp_idx = pos_map.get(cp_idx_int) if cp_idx_int is not None else None
    else:
        viol_pts = orig_viol_pts
        cp_idx = cp_idx_int

    n_pts = len(data)
    ds    = density_style(n_pts)

    fig = go.Figure()

    #  Sigma bölgeleri (renkli bantlar)
    zone_cfg = [
        (mean-3*sigma, mean-2*sigma, "rgba(220,38,38,.06)"),
        (mean-2*sigma, mean-sigma,   "rgba(234,179,8,.08)"),
        (mean-sigma,   mean+sigma,   "rgba(34,197,94,.09)"),
        (mean+sigma,   mean+2*sigma, "rgba(234,179,8,.08)"),
        (mean+2*sigma, mean+3*sigma, "rgba(220,38,38,.06)"),
    ]
    for y0, y1, col in zone_cfg:
        fig.add_hrect(y0=y0, y1=y1, fillcolor=col, line_width=0)

    #  Yatay çizgiler ö aköllö konumlandörma 
    # Annotation'lar öaköömasön diye sol/saö alternatif konumlandörma
    line_cfg = [
        (ucl,            f"UCL = {ucl:.4f}",          C["red"],    "dash",  2.2, "right"),
        (mean+2*sigma,   f"+2 = {mean+2*sigma:.4f}",  "#f59e0b",   "dot",   1.2, "left"),
        (mean+sigma,     f"+1 = {mean+sigma:.4f}",    "#84cc16",   "dot",   1.0, "right"),
        (mean,           f"X = {mean:.4f}",            C["green"],  "solid", 2.2, "left"),
        (mean-sigma,     f"1 = {mean-sigma:.4f}",    "#84cc16",   "dot",   1.0, "right"),
        (mean-2*sigma,   f"2 = {mean-2*sigma:.4f}",  "#f59e0b",   "dot",   1.2, "left"),
        (lcl,            f"LCL = {lcl:.4f}",           C["red"],    "dash",  2.2, "right"),
    ]
    for y, lbl, col, dash, w, pos in line_cfg:
        ann_pos = "top right" if pos == "right" else "top left"
        fig.add_hline(
            y=y, line_color=col, line_dash=dash, line_width=w,
            annotation_text=f" {lbl}",
            annotation_position=ann_pos,
            annotation_font_size=10,
            annotation_font_color=col,
            annotation_bgcolor="rgba(255,255,255,0.75)",
        )

    #  Spesifikasyon limitleri
    if has_value(usl):
        fig.add_hline(
            y=usl, line_color=C["amber"], line_dash="dot", line_width=2.0,
            annotation_text=f" USL = {usl}",
            annotation_position="bottom right",
            annotation_font_color=C["amber"], annotation_font_size=10,
            annotation_bgcolor="rgba(255,255,255,0.75)",
        )
    if has_value(lsl):
        fig.add_hline(
            y=lsl, line_color=C["amber"], line_dash="dot", line_width=2.0,
            annotation_text=f" LSL = {lsl}",
            annotation_position="bottom left",
            annotation_font_color=C["amber"], annotation_font_size=10,
            annotation_bgcolor="rgba(255,255,255,0.75)",
        )

    #  Ana veri serisi — yoğunluğa göre adaptif
    # Normal noktalar (ihlalsiz)
    is_viol_set = set(_normalize_idx_list(viol_pts, n_pts))
    is_viol = sorted(is_viol_set)
    is_normal = [i for i in range(n_pts) if i not in is_viol_set]

    # Normal noktalarön rengi: kontrol limitlerine yakönlööa göre gradient
    normal_colors = []
    for i in is_normal:
        v = data.iloc[i]
        dist = abs(v - mean) / (sigma if sigma > 0 else 1)
        if dist > 2.5:
            normal_colors.append("#f97316")  # turuncu — 2.5 yakını
        elif dist > 2.0:
            normal_colors.append("#fbbf24")  # sarı — 2σ dışı
        else:
            normal_colors.append(C["blue"])  # normal

    if False:  # use_gl disabled
        TraceClass = go.Scattergl
    else:
        TraceClass = go.Scatter

    # Normal noktalar
    x_normal = x_ax.iloc[is_normal] if hasattr(x_ax, "iloc") else [x_ax[i] for i in is_normal]
    y_normal = data.iloc[is_normal]
    
    hover_tpl = "%{x}<br><b>Değer:</b> %{y:.4f}<extra></extra>"
    
    fig.add_trace(TraceClass(
        x=x_normal,
        y=y_normal,
        mode=ds["mode"],
        name=f"Ölçüm (n={n_pts})",
        line=dict(color=C["blue"], width=ds["line_width"]),
        marker=dict(
            size=ds["marker_size"],
            color=normal_colors if True else C["blue"],
            opacity=ds["opacity"],
        ),
        hovertemplate=hover_tpl,
    ))

    #  Trend çizgisi
    if show_trend and n_pts >= 3:
        xi = np.arange(n_pts)
        slope, intercept, *_ = stats.linregress(xi, data.values)
        trend_y = slope * xi + intercept
        fig.add_trace(go.Scatter(
            x=x_ax, y=trend_y, mode="lines",
            name=f"Trend (eğim={slope:+.5f}/ölçüm)",
            line=dict(color=C["purple"], dash="longdash", width=1.8),
            hovertemplate="Trend=%{y:.4f}<extra></extra>",
        ))

    #  öhlal noktalarö ö her zaman böyök ve belirgin 
    if is_viol:
        xv = x_ax.iloc[is_viol] if hasattr(x_ax, "iloc") else [x_ax[i] for i in is_viol]
        yv = data.iloc[is_viol]
        # öhlal noktalarö için ek baölantö çizgisi (veri ne kadar yoöun olursa olsun)
        fig.add_trace(go.Scatter(
            x=xv, y=yv, mode="markers",
            name=f"⚠️ Kural İhlali ({len(is_viol)} nokta)",
            marker=dict(
                color=C["red"],
                size=max(10, ds["marker_size"] + 6),  # daima büyük
                symbol="star",
                line=dict(color="darkred", width=1.5),
                opacity=1.0,
            ),
            hovertemplate=(
                "<b>⚠️ KURAL İHLALİ</b><br>"
                "%{x}<br>"
                "<b>Değer:</b> %{y:.4f}<extra></extra>"
            ),
        ))
        
        # Yoöun veride ihlal noktalarönö vurgulamak için dikey çizgi
        if n_pts > 200 and len(is_viol) <= 30:
            for i in is_viol:
                xv_i = x_ax.iloc[i] if hasattr(x_ax, "iloc") else x_ax[i]
                fig.add_vline(
                    x=xv_i if not isinstance(xv_i, pd.Timestamp) else xv_i.isoformat(),
                    line_color="rgba(220,38,38,0.25)",
                    line_width=1,
                    line_dash="dot",
                )

    #  Deöiöim noktasö işaretöisi 
    if cp_idx is not None and 0 < cp_idx < n_pts:
        xcp = x_ax.iloc[cp_idx] if hasattr(x_ax, "iloc") else x_ax[cp_idx]
        try:
            fig.add_vline(
                x=xcp if not isinstance(xcp, pd.Timestamp) else xcp.isoformat(),
                line_color=C["purple"], line_dash="dash", line_width=2.0,
                annotation_text=" Değişim Noktası",
                annotation_font=dict(color=C["purple"], size=11),
                annotation_position="top",
            )
        except Exception:
            pass

    #  Veri yoöunluk bilgi notu 
    density_note = ""
    if n_pts >= 500:
        density_note = f" | ⚡ Optimize görünüm ({n_pts} ölçüm)"
    elif n_pts >= 200:
        density_note = f" | 📊 {n_pts} ölçüm"

    #  Grafik başlığı 
    ctrl_pct = m["out_ctrl"] / n_pts * 100 if n_pts > 0 else 0
    status_icon = "" if ctrl_pct == 0 else ("" if ctrl_pct <= 5 else "🔴")
    full_title = f"{title}{density_note} | {status_icon} Ctrl dışı: {m['out_ctrl']}/{n_pts} ({ctrl_pct:.1f}%)"

    fig.update_layout(title=dict(text=full_title, font=dict(size=13)))
    style_time_chart(fig, y_title="ölçüm Değeri", height=480,
                     margin_r=160, margin_t=60)
    return fig


def fig_mr_chart(data, x_ax, mr_mean, mr_ucl):
    mr  = data.diff().abs()
    out = mr[mr > mr_ucl]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_ax, y=mr, mode="lines+markers", name="MR",
        line=dict(color=C["purple"], width=1.8),
        marker=dict(size=5),
        hovertemplate="MR = %{y:.4f}<extra></extra>",
    ))
    fig.add_hline(y=mr_mean, line_color=C["green"], line_width=1.8,
                  annotation_text=f" MR̄ = {mr_mean:.4f}",
                  annotation_position="right", annotation_font_size=11)
    fig.add_hline(y=mr_ucl, line_color=C["red"], line_dash="dash", line_width=2.0,
                  annotation_text=f" UCL = {mr_ucl:.4f}",
                  annotation_position="right", annotation_font_size=11)
    if len(out):
        fig.add_trace(go.Scatter(
            x=x_ax[out.index], y=out, mode="markers",
            name=f"MR Dışı ({len(out)})",
            marker=dict(color=C["red"], size=10, symbol="x", line=dict(width=2.5)),
        ))
    fig.update_layout(title=dict(text="Moving Range (MR) Grafiği", font=dict(size=14)))
    style_time_chart(fig, y_title="Hareketli Aralık (MR)", height=320,
                     margin_r=155, margin_t=50, add_range_selector=False)
    return fig

def fig_cusum_chart(data, x_ax, cp, cm, H, sp, sm, title=""):
    fig = make_subplots(rows=2, cols=1,
                        subplot_titles=["C⁺ — Yukarı Kayma Tespiti",
                                        "C⁻ — Aşağı Kayma Tespiti"],
                        vertical_spacing=0.14, shared_xaxes=True)
    for row, vals, sigs, col in [(1,cp,sp,C["blue"]),(2,cm,sm,C["purple"])]:
        fig.add_trace(go.Scatter(
            x=x_ax, y=vals, mode="lines+markers", showlegend=False,
            line=dict(color=col, width=1.8), marker=dict(size=4),
            hovertemplate="CUSUM = %{y:.4f}<extra></extra>",
        ), row=row, col=1)
        fig.add_hline(y=H, line_color=C["red"], line_dash="dash", line_width=2.0,
                      annotation_text=f" H = {H:.4f}",
                      annotation_position="right", annotation_font_size=11,
                      row=row, col=1)
        if sigs:
            sx = x_ax.iloc[sigs] if hasattr(x_ax, "iloc") else [x_ax[i] for i in sigs]
            sy = [vals[i] for i in sigs]
            fig.add_trace(go.Scatter(
                x=sx, y=sy, mode="markers",
                name="Sinyal" if row == 1 else None,
                showlegend=(row == 1),
                marker=dict(color=C["red"], size=11, symbol="triangle-up"),
                hovertemplate="⚡ SİNYAL<br>CUSUM = %{y:.4f}<extra></extra>",
            ), row=row, col=1)
    fig.update_layout(
        title=dict(text=title or "CUSUM Kontrol Grafiği", font=dict(size=14)),
        height=540, template="plotly_white",
        margin=dict(l=65, r=155, t=60, b=55),
        hovermode="x unified", font=dict(size=12),
    )
    for r in [1, 2]:
        fig.update_xaxes(
            showgrid=True, gridcolor="rgba(148,163,184,0.2)",
            showline=True, linecolor="#cbd5e1", zeroline=False,
            tickfont=dict(size=11), row=r, col=1,
        )
        fig.update_yaxes(
            showgrid=True, gridcolor="rgba(148,163,184,0.2)",
            showline=True, linecolor="#cbd5e1", zeroline=False,
            tickfont=dict(size=11), row=r, col=1,
        )
    return fig

def fig_ewma_chart(data, x_ax, ev, ucl_e, lcl_e, mean, sigs, lam, title=""):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_ax, y=data, mode="markers", name="Ham Ölçüm",
        marker=dict(color="#94a3b8", size=4, opacity=0.5),
        hovertemplate="Ham: %{y:.4f}<extra></extra>",
    ))
    fig.add_traces([
        go.Scatter(x=x_ax, y=ucl_e, mode="lines", name="UCL",
                   line=dict(color=C["red"], dash="dash", width=1.5),
                   hovertemplate="UCL=%{y:.4f}<extra></extra>"),
        go.Scatter(x=x_ax, y=lcl_e, mode="lines", name="LCL",
                   line=dict(color=C["red"], dash="dash", width=1.5),
                   fill="tonexty", fillcolor="rgba(220,38,38,.05)",
                   hovertemplate="LCL=%{y:.4f}<extra></extra>"),
    ])
    fig.add_hline(y=mean, line_color=C["green"], line_width=2.0,
                  annotation_text=f" X̄ = {mean:.4f}",
                  annotation_position="right", annotation_font_size=11)
    fig.add_trace(go.Scatter(
        x=x_ax, y=ev, mode="lines+markers", name=f"EWMA (λ={lam})",
        line=dict(color=C["blue"], width=2.2),
        marker=dict(size=5, color=C["blue"]),
        hovertemplate="EWMA = %{y:.4f}<extra></extra>",
    ))
    if sigs:
        sx = x_ax.iloc[sigs] if hasattr(x_ax, "iloc") else [x_ax[i] for i in sigs]
        sy = [ev[i] for i in sigs]
        fig.add_trace(go.Scatter(
            x=sx, y=sy, mode="markers", name=f"Sinyal ({len(sigs)})",
            marker=dict(color=C["red"], size=12, symbol="star", line=dict(width=1.5)),
            hovertemplate="⚡ SİNYAL<br>EWMA = %{y:.4f}<extra></extra>",
        ))
    fig.update_layout(title=dict(text=title or f"EWMA (λ={lam})", font=dict(size=14)))
    style_time_chart(fig, y_title="EWMA Değeri", height=420,
                     margin_r=155, margin_t=55, add_range_selector=False)
    return fig

def fig_histogram(data, mean, sigma_w, usl=None, lsl=None, title=""):
    fig = go.Figure()
    n_bins = max(10, min(50, int(np.sqrt(len(data))*2)))
    fig.add_trace(go.Histogram(
        x=data, nbinsx=n_bins, name="Frekans",
        marker_color=C["blue"], opacity=0.72,
        hovertemplate="Aralık: %{x:.4f}<br>Sayı: %{y}<extra></extra>",
    ))
    if sigma_w and sigma_w > 0 and np.isfinite(sigma_w) and data.max() > data.min():
        xr  = np.linspace(data.min() - 3*sigma_w, data.max() + 3*sigma_w, 400)
        yr  = stats.norm.pdf(xr, mean, sigma_w)
        bw  = (data.max() - data.min()) / n_bins
        fig.add_trace(go.Scatter(
            x=xr, y=yr * len(data) * bw, mode="lines",
            name=f"Normal Eğri (σ={sigma_w:.4f})",
            line=dict(color=C["red"], width=2.5),
        ))
    fig.add_vline(x=mean, line_color=C["green"], line_width=2.5,
                  annotation_text=f" X̄={mean:.4f}", annotation_font_size=12)
    for y, lbl in [(usl,"USL"), (lsl,"LSL")]:
        if has_value(y):
            fig.add_vline(x=y, line_color=C["amber"], line_dash="dash", line_width=2.0,
                          annotation_text=f" {lbl}={y}", annotation_font_size=12)
    # Sigma bantları
    for i, col in [(1,"rgba(34,197,94,.12)"),(2,"rgba(234,179,8,.10)"),(3,"rgba(220,38,38,.08)")]:
        fig.add_vrect(x0=mean-i*sigma_w, x1=mean+i*sigma_w,
                      fillcolor=col, line_width=0, layer="below")
    fig.update_layout(title=dict(text=title, font=dict(size=14)))
    style_dist_chart(fig, x_title="Değer", y_title="Frekans", height=400)
    return fig

def fig_qq(data, title="Normal Q-Q"):
    d = data.dropna().sort_values()
    n = len(d)
    p = (np.arange(1, n+1) - .5) / n
    theo = stats.norm.ppf(p)
    slope, intercept, r, _, _ = stats.linregress(theo, d.values)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=theo, y=d.values, mode="markers", name="Gözlem",
        marker=dict(color=C["blue"], size=6, opacity=0.8),
        hovertemplate="Teorik: %{x:.3f}<br>Gözlem: %{y:.4f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=theo, y=slope*theo + intercept, mode="lines",
        name=f"Normal Fit (R²={r**2:.4f})",
        line=dict(color=C["red"], width=2, dash="dash"),
    ))
    fig.update_layout(title=dict(text=title, font=dict(size=14)))
    style_dist_chart(fig, x_title="Teorik Kantil", y_title="Gözlem Değeri", height=400)
    return fig

def fig_gauge(value, title="Cpk"):
    if value is None: value = 0
    _, _, _, color = cpk_level(value)
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta", value=value,
        title={"text":title, "font":{"size":14}},
        delta={"reference":1.33, "increasing":{"color":C["green"]},
               "decreasing":{"color":C["red"]}},
        number={"font":{"size":32}},
        gauge={
            "axis":{"range":[0, 2.5], "tickfont":{"size":11}},
            "bar":{"color":color, "thickness":.30},
            "steps":[
                {"range":[0,  1.00],"color":"#fee2e2"},
                {"range":[1.00,1.33],"color":"#fef9c3"},
                {"range":[1.33,1.67],"color":"#dcfce7"},
                {"range":[1.67,2.50],"color":"#bbf7d0"},
            ],
            "threshold":{"line":{"color":"#0f172a","width":3},
                         "thickness":.75,"value":1.33},
        },
    ))
    fig.update_layout(height=240, margin=dict(l=20,r=20,t=60,b=10))
    return fig

def fig_pareto(df_f, col, grp_col, ucl, lcl, title=""):
    rows = []
    for grp, gdf in df_f.groupby(grp_col):
        d = pd.to_numeric(gdf[col], errors="coerce").dropna()
        if len(d) == 0: continue
        oc = int(((d > ucl) | (d < lcl)).sum())
        rows.append({"Grup":str(grp),"KontrolDışı":oc,"Toplam":len(d)})
    if not rows: return None
    pdf = pd.DataFrame(rows).sort_values("KontrolDışı", ascending=False)
    pdf["Oran(%)"] = (pdf["KontrolDışı"]/pdf["Toplam"]*100).round(1)
    tot_oc = int(pdf["KontrolDışı"].sum())
    pdf["Kümülatif(%)"] = pdf["KontrolDışı"].cumsum() / tot_oc * 100 if tot_oc > 0 else 0.0

    fig = make_subplots(specs=[[{"secondary_y":True}]])
    fig.add_trace(go.Bar(
        x=pdf["Grup"], y=pdf["KontrolDışı"], name="Kontrol Dışı",
        marker_color=C["blue"], opacity=.85,
        text=[f"{v} ({r:.1f}%)" for v,r in zip(pdf["KontrolDışı"],pdf["Oran(%)"])],
        textposition="outside",
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=pdf["Grup"], y=pdf["Kümülatif(%)"],
        mode="lines+markers+text", name="Kümülatif%",
        line=dict(color=C["red"], width=2.2),
        marker=dict(size=8),
        text=[f"{v:.0f}%" for v in pdf["Kümülatif(%)"]],
        textposition="top center",
    ), secondary_y=True)
    fig.add_hline(y=80, line_color=C["amber"], line_dash="dot", secondary_y=True,
                  annotation_text=" %80 Eşiği", annotation_font_size=11)
    fig.update_yaxes(title_text="Kontrol Dışı Sayısı", secondary_y=False)
    fig.update_yaxes(title_text="Kümülatif %", range=[0,115], secondary_y=True)
    fig.update_layout(
        title=dict(text=title, font=dict(size=14)),
        height=420, template="plotly_white",
        margin=dict(l=65, r=70, t=55, b=65),
        legend=dict(orientation="h", y=1.09, x=0),
        hovermode="x unified", font=dict(size=12),
    )
    return fig

def fig_phase2(data_full, x_full, ph1_end, frozen, usl=None, lsl=None, title=""):
    mf, ucl_f, lcl_f = frozen["mean"], frozen["ucl"], frozen["lcl"]
    d1, d2 = data_full.iloc[:ph1_end], data_full.iloc[ph1_end:]
    x1 = x_full.iloc[:ph1_end] if hasattr(x_full,"iloc") else x_full[:ph1_end]
    x2 = x_full.iloc[ph1_end:] if hasattr(x_full,"iloc") else x_full[ph1_end:]
    fig = go.Figure()
    if len(x1):
        try:
            fig.add_vrect(x0=x1.iloc[0], x1=x1.iloc[-1],
                          fillcolor="rgba(219,234,254,.20)", line_width=0,
                          annotation_text=" Phase I", annotation_position="top left",
                          annotation_font=dict(color=C["blue"],size=12))
        except: pass
    for y, lbl, col, dash in [
        (ucl_f, f"UCL(Ph1)={ucl_f:.4f}", C["red"],   "dash"),
        (mf,    f"X̄(Ph1)={mf:.4f}",      C["green"], "solid"),
        (lcl_f, f"LCL(Ph1)={lcl_f:.4f}", C["red"],   "dash"),
    ]:
        fig.add_hline(y=y, line_color=col, line_dash=dash, line_width=2.0,
                      annotation_text=f" {lbl}", annotation_position="right",
                      annotation_font_size=11)
    if has_value(usl):
        fig.add_hline(y=usl, line_color=C["amber"], line_dash="dot", line_width=1.8,
                      annotation_text=f" USL={usl}", annotation_position="right",
                      annotation_font_color=C["amber"], annotation_font_size=11)
    if has_value(lsl):
        fig.add_hline(y=lsl, line_color=C["amber"], line_dash="dot", line_width=1.8,
                      annotation_text=f" LSL={lsl}", annotation_position="right",
                      annotation_font_color=C["amber"], annotation_font_size=11)
    if len(d1):
        fig.add_trace(go.Scatter(x=x1, y=d1, mode="lines+markers", name="Phase I",
                                  line=dict(color=C["blue"],width=1.6), marker=dict(size=5),
                                  hovertemplate="Ph1: %{y:.4f}<extra></extra>"))
    if len(d2):
        out2 = (d2 > ucl_f) | (d2 < lcl_f)
        fig.add_trace(go.Scatter(x=x2, y=d2, mode="lines+markers", name="Phase II",
                                  line=dict(color=C["teal"],width=2.0),
                                  marker=dict(size=7,
                                              color=["#b91c1c" if o else C["teal"] for o in out2]),
                                  hovertemplate="Ph2: %{y:.4f}<extra></extra>"))
        if out2.any():
            fig.add_trace(go.Scatter(x=x2[out2], y=d2[out2], mode="markers",
                                      name=f"Ph2 Dışı ({int(out2.sum())})",
                                      marker=dict(color=C["red"],size=13,symbol="x",
                                                  line=dict(width=2.8)),
                                      hovertemplate="⛔ Ph2 DIŞI: %{y:.4f}<extra></extra>"))
    fig.update_layout(title=dict(text=title or "Phase I → II", font=dict(size=14)))
    style_time_chart(fig, y_title="Ölçüm Değeri", height=500, margin_r=165,
                     margin_t=60, add_range_selector=True)
    return fig

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  EXCEL RAPOR
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
def build_excel(df_f, all_metrics, nelson_results=None):
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        df_f.to_excel(w, sheet_name="Ham Veri", index=False)
        rows = []
        for pname, m in all_metrics.items():
            if m is None: continue
            iv, il, _, _ = cpk_level(m.get("cpk"))
            rows.append({
                "Parametre":pname, "n":m["n"],
                "Ortalama":round(m["mean"],4), "Medyan":round(m["median"],4),
                "σ(W)":round(m["sigma_w"],4), "Std(Overall)":round(m["std"],4),
                "UCL":round(m["ucl"],4), "LCL":round(m["lcl"],4),
                "Min":round(m["min"],4), "Max":round(m["max"],4),
                "Ctrl Dışı":m["out_ctrl"], "Spec Dışı":m["out_spec"],
                "Cp":round(m["cp"],3) if has_value(m["cp"]) else None,
                "Cpk":round(m["cpk"],3) if has_value(m["cpk"]) else None,
                "Cpu":round(m["cpu"],3) if has_value(m.get("cpu")) else None,
                "Cpl":round(m.get("cpl",None),3) if has_value(m.get("cpl")) else None,
                "Pp":round(m["pp"],3) if has_value(m["pp"]) else None,
                "Ppk":round(m["ppk"],3) if has_value(m["ppk"]) else None,
                "PPM":round(m["ppm"],1) if has_value(m["ppm"]) else None,
                "Sigma Seviyesi":round(m["sigma_level"],2) if has_value(m["sigma_level"]) else None,
                "Çarpıklık":round(m["skew"],3), "Basıklık":round(m["kurt"],3),
                "Normallik_p":round(m["norm_p"],4) if has_value(m["norm_p"]) else None,
                "Durum":f"{iv} {il}",
            })
        if rows: pd.DataFrame(rows).to_excel(w, sheet_name="SPC Özet", index=False)
        grp_rows = []
        for pname, pcfg in PARAMS.items():
            col = pcfg["col"]
            if col not in df_f.columns: continue
            for mak, gdf in df_f.groupby("Makine"):
                d = pd.to_numeric(gdf[col], errors="coerce").dropna()
                if len(d) < 2: continue
                mt = spc_metrics(d)
                if mt: grp_rows.append({"Parametre":pname,"Makine":mak,"n":len(d),
                                        "Ort.":round(d.mean(),4),"Std":round(d.std(ddof=1),4),
                                        "σ(W)":round(mt["sigma_w"],4),
                                        "UCL":round(mt["ucl"],4),"LCL":round(mt["lcl"],4),
                                        "Min":round(d.min(),4),"Max":round(d.max(),4),
                                        "Ctrl Dışı":mt["out_ctrl"]})
        if grp_rows: pd.DataFrame(grp_rows).to_excel(w, sheet_name="Makine Bazlı", index=False)
        if "Durum" in df_f.columns:
            red_df = df_f[df_f["Durum"] == "Red"]
            if len(red_df): red_df.to_excel(w, sheet_name="Red Kayıtlar", index=False)
        if nelson_results:
            nl_rows = []
            for pname, viols in nelson_results.items():
                for v in viols:
                    nr = NELSON_RULES.get(v["rule"],{})
                    nl_rows.append({"Parametre":pname,"Kural":v["rule"],
                                    "Açıklama":nr.get("title",""),"Nokta Sayısı":len(v["pts"]),
                                    "Ciddiyet":nr.get("sev","")})
            if nl_rows: pd.DataFrame(nl_rows).to_excel(w, sheet_name="Nelson İhlalleri", index=False)
    buf.seek(0)
    return buf

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  SESSION STATE
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
if "frozen"  not in st.session_state: st.session_state["frozen"]  = {}
if "tol_tbl" not in st.session_state:
    st.session_state["tol_tbl"] = pd.DataFrame(DEFAULT_TOL, columns=TOL_COLS)
if "filters_cleared" not in st.session_state:
    st.session_state["filters_cleared"] = False
if "manual_entries" not in st.session_state:
    st.session_state["manual_entries"] = pd.DataFrame()

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  SİDEBAR
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
with st.sidebar:
    st.markdown("## 📊 SPC Pro v7.0")
    st.caption("Kablo Kalite İzleme Sistemi | Gelişmiş SPC Analizi")
    st.markdown("---")

    uploaded = st.file_uploader("📁 Veri Dosyası (.xlsx/.xls/.csv)",
                                 type=["xlsx","xls","csv"],
                                 help="Excel veya CSV formatında veri yükleyin")
    df_raw = None
    if uploaded:
        df_raw = load_df(uploaded)
        st.success(f"✅ {uploaded.name}  —  **{len(df_raw):,}** kayıt")

    if df_raw is None:
        st.warning("⚠️ Lütfen veri dosyası yükleyin.")
        st.markdown("""
        <div style='font-size:.78rem;color:#64748b;margin-top:1rem;'>
        <b>Desteklenen formatlar:</b><br>
        • Excel (.xlsx, .xls)<br>
        • CSV (UTF-8)<br><br>
        <b>Gerekli sütunlar:</b><br>
        Makine, Ürün Kodu, Barkod, Üretim Tarihi,<br>
        Durum, Uzunluk(m), Rewinder,<br>
        Ort. İzolasyon, Min. İzolasyon,<br>
        Kopma, Uzama, İç Çap, Dış Çap, Direnç, Tel Çapı<br><br>
        <b>Opsiyonel sütunlar:</b><br>
        Sıyırma, Ort. Soğuk Çap, Soğuk Çap Cpk,<br>
        Ort. Sıcak Çap, Sıcak Çap Cpk,<br>
        Ort. Ovallik, Ovallik Cpk
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    required_cols = ["Makine", "Ürün Kodu"]
    missing_required = [c for c in required_cols if c not in df_raw.columns]
    if missing_required:
        st.error(
            "Eksik zorunlu sütun(lar): "
            + ", ".join(missing_required)
            + ". Lütfen dosya şemasını kontrol edin."
        )
        st.stop()

    def _non_empty_sorted(series: pd.Series):
        values = {str(v).strip() for v in series.dropna().astype(str) if str(v).strip()}
        return sorted(values)

    st.markdown("### 🔍 Filtreler")
    st.markdown('<div class="box-info" style="font-size:.78rem;padding:.4rem .7rem;">Filtreler birbiriyle kombinlenebilir. <b>Tümü</b> seçili iken tüm veri görünür.</div>', unsafe_allow_html=True)

    with st.expander("🏭 Makine & Üretim Filtreleri", expanded=True):
        # Makine — ÇOK SEÇİMLİ
        mak_all = sorted(df_raw["Makine"].dropna().astype(str).unique().tolist())
        sel_mak_list = st.multiselect("🏭 Makine(ler)", mak_all, key="flt_mak_multi",
                                       help="Birden fazla makine seçebilirsiniz. Boş bırakırsanız tümü gösterilir.")
        sel_mak = sel_mak_list[0] if len(sel_mak_list) == 1 else "Tümü"  # compat

        # Rewinder
        if "_Rewinder" in df_raw.columns:
            rew_opts = ["Tümü"] + sorted(df_raw["_Rewinder"].dropna().astype(str).unique().tolist())
        else:
            rew_opts = ["Tümü"]
        sel_rew = st.selectbox("🔄 Rewinder", rew_opts, key="flt_rew")

        # Durum — ÇOK SEÇİMLİ
        if "Durum" in df_raw.columns:
            dur_all = sorted(df_raw["Durum"].dropna().astype(str).unique().tolist())
            sel_dur_list = st.multiselect("📌 Durum(lar)", dur_all, key="flt_dur_multi",
                                           help="Kabul, Red, Barkodlandı gibi durumları filtreleyin.")
            sel_dur = sel_dur_list[0] if len(sel_dur_list) == 1 else "Tümü"
        else:
            sel_dur_list = []
            sel_dur = "Tümü"

    with st.expander("📦 Ürün Filtreleri", expanded=True):
        urun_sel_df = df_raw.copy()

        sel_kod_tipi = "Tümü"
        if "_KodTipi" in urun_sel_df.columns:
            kod_tipi_opts = ["Tümü"] + _non_empty_sorted(urun_sel_df["_KodTipi"])
            sel_kod_tipi = st.selectbox(
                "🧩 Kod Tipi",
                kod_tipi_opts,
                key="flt_kod_tipi",
                help="Ürün kodunun ilk kısmı (örn: SC).",
            )
            if sel_kod_tipi != "Tümü":
                urun_sel_df = urun_sel_df[urun_sel_df["_KodTipi"].astype(str).str.strip() == sel_kod_tipi]

        sel_kesit = "Tümü"
        if "_Kesit" in urun_sel_df.columns:
            kesit_opts = ["Tümü"] + _non_empty_sorted(urun_sel_df["_Kesit"])
            sel_kesit = st.selectbox(
                "📏 Kesit",
                kesit_opts,
                key="flt_kesit",
                help="Ürün kodunun ikinci kısmı (örn: 06.00).",
            )
            if sel_kesit != "Tümü":
                urun_sel_df = urun_sel_df[urun_sel_df["_Kesit"].astype(str).str.strip() == sel_kesit]

        sel_yapi = "Tümü"
        if "_Yapi" in urun_sel_df.columns:
            yapi_opts = ["Tümü"] + _non_empty_sorted(urun_sel_df["_Yapi"])
            sel_yapi = st.selectbox(
                "🧵 Yapı",
                yapi_opts,
                key="flt_yapi",
                help="Ürün kodunun üçüncü kısmı (örn: 3TSD).",
            )
            if sel_yapi != "Tümü":
                urun_sel_df = urun_sel_df[urun_sel_df["_Yapi"].astype(str).str.strip() == sel_yapi]

        # Renk filtresi kaldırıldı (kullanılmıyor)
        sel_renk = "Tümü"

        # Ürün Prefix
        if "_Prefix" in urun_sel_df.columns:
            pfx_opts = ["Tümü"] + _non_empty_sorted(urun_sel_df["_Prefix"])
        else:
            pfx_opts = ["Tümü"]
        pfx_index = 1 if len(pfx_opts) == 2 else 0
        sel_pfx = st.selectbox(
            "📦 Ürün Prefix",
            pfx_opts,
            index=pfx_index,
            key="flt_pfx",
            help="Tip + Kesit + Yapı (renk hariç) — örn: MK-00.30-AVSSXF, SC-06.00-3TSD",
        )
        if sel_pfx != "Tümü" and "_Prefix" in urun_sel_df.columns:
            urun_sel_df = urun_sel_df[urun_sel_df["_Prefix"].astype(str).str.strip() == sel_pfx]

        # Ürün Kodu (renk hariç — seçili kırılımlara bağlı cascade)
        # Tam ürün kodunu göstermek yerine renksiz prefix üzerinden filtrele
        # (Renk kodu analiz dışıdır; Ürün Prefix seçimi bu satırı kapsar)
        sel_urun = "Tümü"  # Renk bazlı seçim kaldırıldı

        # Barkod arama
        barkod_search = st.text_input("🔎 Barkod Ara", value="", key="flt_barkod",
                                       placeholder="Barkod numarası girin...",
                                       help="Kısmi eşleşme ile arama yapar")

    with st.expander("📅 Zaman Filtreleri", expanded=True):
        # Tarih aralığı
        if "Üretim Tarihi" in df_raw.columns:
            valid_dt = df_raw["Üretim Tarihi"].dropna()
            if len(valid_dt):
                min_d, max_d = valid_dt.min().date(), valid_dt.max().date()
                tarih_aralik = st.date_input("📆 Tarih Aralığı", value=(min_d, max_d),
                                              min_value=min_d, max_value=max_d, key="flt_tarih")
            else:
                tarih_aralik = None
        else:
            tarih_aralik = None

        # Hafta
        if "_Hafta" in df_raw.columns:
            hafta_vals = sorted(df_raw["_Hafta"].dropna().unique().tolist())
            hafta_opts = ["Tümü"] + [f"Hafta {int(h)}" for h in hafta_vals]
            sel_hafta  = st.selectbox("📅 Hafta", hafta_opts, key="flt_hafta")
        else:
            hafta_opts = ["Tümü"]
            sel_hafta  = "Tümü"

        # Ay filtresi
        if "_Tarih" in df_raw.columns and "Üretim Tarihi" in df_raw.columns:
            ay_vals = sorted(df_raw["Üretim Tarihi"].dropna().dt.month.unique().tolist())
            ay_isimleri = {1:"Ocak",2:"Şubat",3:"Mart",4:"Nisan",5:"Mayıs",6:"Haziran",
                           7:"Temmuz",8:"Ağustos",9:"Eylül",10:"Ekim",11:"Kasım",12:"Aralık"}
            ay_opts = ["Tümü"] + [ay_isimleri.get(a, str(a)) for a in ay_vals]
            sel_ay = st.selectbox("🗓️ Ay", ay_opts, key="flt_ay")
            sel_ay_num = ay_vals[ay_opts.index(sel_ay)-1] if sel_ay != "Tümü" else None
        else:
            sel_ay = "Tümü"
            sel_ay_num = None

    with st.expander("📏 Sayısal Aralık Filtreleri", expanded=False):
        st.caption("Ölçüm değerlerine göre veri aralığını daraltın")

        # Uzunluk filtresi
        if "Uzunluk(m)" in df_raw.columns:
            uz_min = float(df_raw["Uzunluk(m)"].dropna().min())
            uz_max = float(df_raw["Uzunluk(m)"].dropna().max())
            if uz_min < uz_max:
                uzunluk_range = st.slider("📏 Uzunluk(m) Aralığı",
                                           min_value=uz_min, max_value=uz_max,
                                           value=(uz_min, uz_max), key="flt_uzunluk",
                                           help="Seçili uzunluk aralığındaki bobinleri filtreler")
            else:
                uzunluk_range = (uz_min, uz_max)
        else:
            uzunluk_range = None

        # Tel Sayısı filtresi
        if "Tel Sayısı" in df_raw.columns:
            ts_vals = sorted(df_raw["Tel Sayısı"].dropna().astype(int).unique().tolist())
            ts_opts = ["Tümü"] + [str(v) for v in ts_vals]
            sel_tel_sayisi = st.selectbox("🔗 Tel Sayısı", ts_opts, key="flt_tel_sayisi",
                                          help="Belirli tel sayısına göre filtrele")
        else:
            sel_tel_sayisi = "Tümü"

        # Min. İzolasyon değer aralığı
        for col_check, lbl_check, key_check in [
            ("Ort. İzolasyon", "Ort. İzolasyon (mm)", "flt_izo"),
            ("Min. İzolasyon", "Min. İzolasyon (mm)", "flt_min_izo"),
            ("Kopma", "Kopma (N/mm²)", "flt_kopma"),
            ("Uzama", "Uzama (%)", "flt_uzama"),
            ("Dış Çap", "Dış Çap (mm)", "flt_dis_cap"),
            ("Direnç", "Direnç (Ω/km)", "flt_direnc"),
        ]:
            if col_check in df_raw.columns:
                col_data = pd.to_numeric(df_raw[col_check], errors="coerce").dropna()
                if len(col_data) >= 2:
                    v_min, v_max = float(col_data.min()), float(col_data.max())
                    v_rng = st.slider(f"📊 {lbl_check}", min_value=round(v_min,4),
                                      max_value=round(v_max,4),
                                      value=(round(v_min,4), round(v_max,4)),
                                      key=key_check)
                    st.session_state[key_check + "_range"] = v_rng
                else:
                    st.session_state[key_check + "_range"] = None
            else:
                st.session_state[key_check + "_range"] = None

    with st.expander("📊 Grafik Görünüm Ayarları", expanded=False):
        max_grafik_nokta = st.slider(
            "Maksimum Gösterilecek Nokta", min_value=100, max_value=5000, value=1000, step=100,
            key="flt_max_pts",
            help="Çok fazla veri olduğunda grafik yavaşlayabilir. Bu slider ile gösterilen nokta sayısını sınırlayabilirsiniz. İhlal noktaları daima gösterilir."
        )
        grafik_ornekleme = st.radio(
            "Örnekleme Yöntemi", ["Düzenli", "Rastgele"], index=0, horizontal=True,
            key="flt_sample_method",
            help="Düzenli: eşit aralıklarla. Rastgele: rasgele örneklem."
        )

    with st.expander("🧭 Hesaplama Asistanı", expanded=False):
        st.markdown("""
| Hedef | Sol panelde nasıl seçilmeli? | Nerede / hangi mod? |
|---|---|---|
| Tek bir üretim grubunun Cpk'si | Gerekirse 1 makine + 1 rewinder seç | Proses Yeterliliği → **Tek Cpk** |
| Makineleri kıyasla | Makine filtresini boş bırak veya çoklu makine seç | Proses Yeterliliği → **Makine bazlı Cpk** |
| Rewinder'ları kıyasla | Rewinder filtresini **Tümü** bırak | Proses Yeterliliği → **Rewinder bazlı Cpk** |
| Makine + rewinder kombinasyonlarını kıyasla | Makine ve rewinder filtrelerini mümkünse geniş bırak | Proses Yeterliliği → **Makine x Rewinder Cpk** |
| Zaman içindeki kararlılığı izle | İlgili makine/ürün/tarih filtresini daralt | **SPC Analiz** (I-MR, CUSUM, EWMA) |
""")
        st.caption(
            "Not: Sol panel filtreleri tüm sayfalara aynen uygulanır. "
            "SPC Analiz tek seri hesaplar; grup karşılaştırmaları Proses Yeterliliği sayfasındadır."
        )

    # Filtre temizle
    if st.button("🗑️ Tüm Filtreleri Temizle", use_container_width=True):
        for k in ["flt_mak_multi","flt_rew","flt_dur_multi",
                  "flt_kod_tipi","flt_kesit","flt_yapi",
                  "flt_pfx","flt_urun",
                  "flt_barkod","flt_hafta","flt_tarih","flt_ay","flt_uzunluk",
                  "flt_tel_sayisi","flt_izo","flt_min_izo","flt_kopma","flt_uzama","flt_dis_cap","flt_direnc","flt_max_pts"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

    st.markdown("---")

    # Aktif filtre sayısı
    active_filters = sum([
        bool(sel_mak_list), bool(sel_dur_list),
        sel_rew != "Tümü",
        sel_kod_tipi != "Tümü", sel_kesit != "Tümü", sel_yapi != "Tümü", sel_renk != "Tümü",
        sel_pfx != "Tümü",
        sel_urun != "Tümü", sel_hafta != "Tümü",
        sel_ay != "Tümü",
        bool(barkod_search.strip()),
        sel_tel_sayisi != "Tümü",
    ])
    if active_filters > 0:
        st.markdown(f'<span class="filter-badge">🔎 {active_filters} aktif filtre</span>',
                    unsafe_allow_html=True)

    st.markdown("### 📌 Menü")
    page = st.radio("", [
        "🏠 Dashboard",
        "🧾 Veri Girişi",
        "📉 SPC Analiz",
        "🧭 Klasik Kontrol Kartları",
        "⭐ Proses Yeterliliği",
        "🚨 Red / Ret Analizi",
        "📊 Gelişmiş Analiz",
        "🧪 MSA (Gage R&R)",
        "🔒 Phase I → II",
        "📋 Tolerans Tablosu",
        "📄 Rapor & Export",
        "❓ Kullanım Rehberi",
    ], label_visibility="collapsed")

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
#  FİLTRE UYGULA
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
df = df_raw.copy()
# Makine — çoklu seçim
if sel_mak_list:
    df = df[df["Makine"].astype(str).isin(sel_mak_list)]
# Rewinder
if "_Rewinder" in df.columns and sel_rew != "Tümü":
    df = df[df["_Rewinder"].astype(str)==sel_rew]
# Durum — çoklu seçim
if sel_dur_list and "Durum" in df.columns:
    df = df[df["Durum"].astype(str).isin(sel_dur_list)]
# Kod Tipi / Kesit / Yapı / Renk
if "_KodTipi" in df.columns and sel_kod_tipi != "Tümü":
    df = df[df["_KodTipi"].astype(str).str.strip() == sel_kod_tipi]
if "_Kesit" in df.columns and sel_kesit != "Tümü":
    df = df[df["_Kesit"].astype(str).str.strip() == sel_kesit]
if "_Yapi" in df.columns and sel_yapi != "Tümü":
    df = df[df["_Yapi"].astype(str).str.strip() == sel_yapi]
# Prefix
if "_Prefix" in df.columns and sel_pfx != "Tümü":
    df = df[df["_Prefix"]==sel_pfx]
# Ürün Kodu
if "Ürün Kodu" in df.columns and sel_urun != "Tümü":
    df = df[df["Ürün Kodu"].astype(str)==sel_urun]
# Hafta
if "_Hafta" in df.columns and sel_hafta != "Tümü":
    hw = int(sel_hafta.split()[1])
    df = df[df["_Hafta"]==hw]
# Ay
if "Üretim Tarihi" in df.columns and sel_ay_num is not None:
    df = df[df["Üretim Tarihi"].dt.month == sel_ay_num]
# Tarih aralığı
if tarih_aralik is not None:
    _ta = list(tarih_aralik) if isinstance(tarih_aralik, (list,tuple)) else [tarih_aralik, tarih_aralik]
    if len(_ta) == 2 and "Üretim Tarihi" in df.columns:
        df = df[(df["Üretim Tarihi"].dt.date >= _ta[0]) &
                (df["Üretim Tarihi"].dt.date <= _ta[1])]
# Barkod arama
if barkod_search.strip() and "Barkod" in df.columns:
    df = df[df["Barkod"].astype(str).str.contains(barkod_search.strip(), case=False, na=False)]
# Uzunluk aralığı
if uzunluk_range is not None and "Uzunluk(m)" in df.columns:
    df = df[(df["Uzunluk(m)"] >= uzunluk_range[0]) & (df["Uzunluk(m)"] <= uzunluk_range[1])]
# Tel Sayısı
if sel_tel_sayisi != "Tümü" and "Tel Sayısı" in df.columns:
    df = df[df["Tel Sayısı"].astype(str) == sel_tel_sayisi]
# Sayısal parametre aralıkları
for col_check, key_check in [("Ort. İzolasyon","flt_izo"), ("Min. İzolasyon","flt_min_izo"), ("Kopma","flt_kopma"), ("Uzama","flt_uzama"), ("Dış Çap","flt_dis_cap"), ("Direnç","flt_direnc")]:
    rng = st.session_state.get(key_check + "_range")
    if rng is not None and col_check in df.columns:
        col_numeric = pd.to_numeric(df[col_check], errors="coerce")
        df = df[(col_numeric >= rng[0]) & (col_numeric <= rng[1])]

df = df.sort_values("Üretim Tarihi").reset_index(drop=True) if "Üretim Tarihi" in df.columns else df.reset_index(drop=True)
scope_info = build_scope_summary(
    df_filtered=df,
    df_total=df_raw,
    sel_mak_list=sel_mak_list,
    sel_rew=sel_rew,
    sel_dur_list=sel_dur_list,
    sel_kod_tipi=sel_kod_tipi,
    sel_kesit=sel_kesit,
    sel_yapi=sel_yapi,
    sel_renk=sel_renk,
    sel_pfx=sel_pfx,
    sel_urun=sel_urun,
    sel_hafta=sel_hafta,
    sel_ay=sel_ay,
)

with st.sidebar:
    red_cnt = int((df["Durum"]=="Red").sum()) if "Durum" in df.columns else 0
    st.markdown(f"**Filtrelenmiş:** `{len(df):,}` kayıt")
    if red_cnt > 0:
        st.markdown(f'<span class="red-badge">🔴 Red: {red_cnt}</span>', unsafe_allow_html=True)
    render_scope_card(scope_info)

x_full = df["Üretim Tarihi"] if "Üretim Tarihi" in df.columns else pd.Series(range(len(df)))
tol_row = get_tol(sel_pfx, st.session_state["tol_tbl"]) if sel_pfx != "Tümü" else None

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 1 — DASHBOARD
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
if page == "🏠 Dashboard":
    st.markdown('<p class="pg-title">🏠 Üretim Kalite Dashboard</p>', unsafe_allow_html=True)
    page_guide(
        "🏠 Genel Bakış Paneli",
        "Tüm üretim verilerinin özet görünümü. Sol panelden makine, ürün prefix veya"
        " tarih aralığı seçerek filtreleyebilirsiniz. Her parametre kartı,"
        " kontrol limitleri dışında kalan ölçüm oranını gösterir.",
        methodology=(
            "**SPC Sağlık Skoru:** Tüm parametrelerin ağırlıklı kontrol performansı (0-100).\n\n"
            "**Kontrol Dışı %:** UCL veya LCL sınırını aşan ölçüm oranı.\n\n"
            "**PPM Tahmini:** Normal dağılım ile 1 milyonda beklenen hatalı ürün sayısı.\n\n"
            "**UCL/LCL:** Üst/Alt Kontrol Limiti — proses veriden otomatik hesaplanır (±3σ).\n\n"
            "**Cpk:** Proses yeterliliği endeksi. Cpk ≥ 1.33 = iyi, Cpk < 1.00 = yetersiz."
        ),
        tips=(
            "🔴 Kırmızı/turuncu kart → öncelikli müdahale noktası.\n\n"
            "📅 Haftalık olarak tam SPC analizi (SPC Analiz sayfası) yapılması önerilir.\n\n"
            "📋 Phase I analizi tamamlanmadan önce Tolerans Tablosu dolu olmalıdır.\n\n"
            "🔍 Sol panelden **Filtreler** ile makine, ürün, tarih ve barkod bazında filtreleme yapın.\n\n"
            "📏 'Sayısal Aralık Filtreleri' ile belirli uzunluk veya izolasyon aralığını seçin."
        ),
    )

    total    = len(df_raw)
    f_total  = len(df)
    red_all  = int((df_raw["Durum"]=="Red").sum()) if "Durum" in df_raw.columns else 0
    red_oran = red_all / total * 100 if total > 0 else 0
    gun_say  = df_raw["_Tarih"].nunique() if "_Tarih" in df_raw.columns else "—"
    mak_say  = df_raw["Makine"].nunique()
    urun_say = df_raw["Ürün Kodu"].nunique()
    top_m    = df_raw["Uzunluk(m)"].sum() if "Uzunluk(m)" in df_raw.columns else 0

    # SPC Sağlık Skoru
    all_mt_dash = []
    for pn, pc in PARAMS.items():
        c = pc["col"]
        if c not in df.columns: continue
        d = pd.to_numeric(df[c], errors="coerce").dropna()
        if len(d) < 2: continue
        mt = spc_metrics(d)
        if mt: all_mt_dash.append(mt)
    hs, hs_color = health_score(all_mt_dash)

    # KPI ROW 1
    c1,c2,c3,c4,c5,c6,c7 = st.columns(7)
    kpi_data = [
        (c1,"Toplam Bobin",  f"{total:,}",          "—",               ""),
        (c2,"Aktif Makine",  str(mak_say),           "—",               ""),
        (c3,"Ürün Çeşidi",   f"{urun_say}",          "725 kod",         ""),
        (c4,"Üretim Günü",   str(gun_say),           "—",               ""),
        (c5,"Toplam (km)",   f"{top_m/1000:,.1f}",   "—",               ""),
        (c6,"Red Oranı",     f"{red_oran:.2f}%",     f"{red_all} bobin",
                             "bad" if red_oran>1 else "warn" if red_oran>0 else "ok"),
        (c7,"Filtre Kaydı",  f"{f_total:,}",
                             f"{f_total/total*100:.0f}%" if total>0 else "—", "gray"),
    ]
    for col_w, lbl, val, sub, cls in kpi_data:
        col_w.markdown(
            f'<div class="kpi {cls}"><div class="kpi-lbl">{lbl}</div>'
            f'<div class="kpi-val">{val}</div><div class="kpi-sub">{sub}</div></div>',
            unsafe_allow_html=True)

    st.markdown("---")

    # SPC Sağlık Skoru + Trafik Işığı
    sc1, sc2 = st.columns([1, 3])
    with sc1:
        st.markdown('<div class="sec">🩺 SPC Sağlık Skoru</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="kpi" style="border-top-color:{hs_color};">'
            f'<div class="kpi-lbl">Toplam SPC Sağlık</div>'
            f'<div class="health-score" style="color:{hs_color};">{hs}/100</div>'
            f'<div class="kpi-sub">{"✅ İyi" if hs>=80 else "⚠️ Dikkat" if hs>=60 else "❌ Kritik"}</div>'
            f'</div>', unsafe_allow_html=True)

    with sc2:
        st.markdown('<div class="sec">🚦 Parametre Trafik Işığı</div>', unsafe_allow_html=True)
        st.markdown('<div class="box-info">🟢 Kontrol içi  |  🟡 0‑5% dışarıda  |  🔴 >5% dışarıda</div>',
                    unsafe_allow_html=True)
        cols_tl = st.columns(4)
        for i, (pname, pcfg) in enumerate(PARAMS.items()):
            c = pcfg["col"]
            if c not in df.columns: continue
            d = pd.to_numeric(df[c], errors="coerce").dropna()
            if len(d) < 2: continue
            mt = spc_metrics(d)
            if mt is None: continue
            oc_pct = mt["out_ctrl"] / len(d) * 100
            cls = "ok" if oc_pct==0 else ("warn" if oc_pct<=5 else "bad")
            dot = "🟢" if oc_pct==0 else ("🟡" if oc_pct<=5 else "🔴")
            cols_tl[i%4].markdown(
                f'<div class="kpi {cls}">'
                f'<div class="kpi-lbl">{pcfg["icon"]} {pname}</div>'
                f'<div class="kpi-val">{dot} {oc_pct:.1f}%</div>'
                f'<div class="kpi-sub">Ctrl dışı: {mt["out_ctrl"]}/{len(d)}</div>'
                f'</div>', unsafe_allow_html=True)

    # Durum & Makine
    st.markdown('<div class="sec">📊 Üretim Durumu & Makine Dağılımı</div>', unsafe_allow_html=True)
    d_col1, d_col2 = st.columns(2)
    with d_col1:
        if "Durum" in df_raw.columns:
            dur_df = df_raw["Durum"].value_counts().reset_index()
            dur_df.columns = ["Durum","Sayı"]
            fig_dur = px.pie(dur_df, names="Durum", values="Sayı",
                             title="Bobin Durum Dağılımı",
                             color="Durum",
                             color_discrete_map={"Barkodlandı":"#3b82f6",
                                                  "Kabul":"#22c55e","Red":"#ef4444"},
                             template="plotly_white")
            fig_dur.update_traces(textposition="inside", textinfo="percent+label",
                                   textfont_size=13)
            fig_dur.update_layout(height=340, showlegend=False, font=dict(size=12))
            st.plotly_chart(fig_dur, use_container_width=True)

    with d_col2:
        if "Uzunluk(m)" in df_raw.columns:
            mak_df = df_raw.groupby("Makine").agg(
                Bobin=("Barkod","count"),
                Uzunluk_km=("Uzunluk(m)", lambda x: x.sum()/1000)
            ).reset_index().sort_values("Uzunluk_km", ascending=False)
            fig_mak = px.bar(mak_df, x="Makine", y="Uzunluk_km",
                             color="Bobin", text=mak_df["Bobin"].apply(lambda x: f"{x}"),
                             title="Makine Bazlı Üretim (km)",
                             color_continuous_scale="Blues",
                             template="plotly_white")
            fig_mak.update_layout(height=340, showlegend=False,
                                   coloraxis_showscale=False, font=dict(size=12))
            fig_mak.update_traces(textposition="outside")
            st.plotly_chart(fig_mak, use_container_width=True)

    # Haftalık trend
    st.markdown('<div class="sec">📅 Haftalık Üretim & Red Trendi</div>', unsafe_allow_html=True)
    if "_HaftaLbl" in df_raw.columns and "Durum" in df_raw.columns:
        hf_df = df_raw.groupby("_HaftaLbl").agg(
            Toplam=("Barkod","count"),
            Red=("Durum", lambda x: (x=="Red").sum()),
            Uzunluk_km=("Uzunluk(m)", lambda x: x.sum()/1000)
        ).reset_index()
        hf_df["Red_Oran"] = (hf_df["Red"]/hf_df["Toplam"]*100).round(2)
        fig_hf = make_subplots(specs=[[{"secondary_y":True}]])
        fig_hf.add_trace(go.Bar(x=hf_df["_HaftaLbl"], y=hf_df["Uzunluk_km"],
                                 name="Üretim (km)", marker_color=C["blue"], opacity=.8),
                          secondary_y=False)
        fig_hf.add_trace(go.Scatter(x=hf_df["_HaftaLbl"], y=hf_df["Red_Oran"],
                                     mode="lines+markers+text", name="Red %",
                                     line=dict(color=C["red"],width=2.5),
                                     marker=dict(size=9),
                                     text=[f"{v:.2f}%" for v in hf_df["Red_Oran"]],
                                     textposition="top center"),
                          secondary_y=True)
        fig_hf.update_yaxes(title_text="Üretim (km)", secondary_y=False)
        fig_hf.update_yaxes(title_text="Red Oranı (%)", secondary_y=True)
        fig_hf.update_layout(title="Haftalık Üretim ve Red Oranı",
                              height=360, template="plotly_white",
                              legend=dict(orientation="h",y=1.08), font=dict(size=12))
        st.plotly_chart(fig_hf, use_container_width=True)

    # Zaman akışı
    st.markdown('<div class="sec">⏱ Bobin Zaman Akışı</div>', unsafe_allow_html=True)
    if "Uzunluk(m)" in df.columns and "Üretim Tarihi" in df.columns:
        fig_flow = px.scatter(df, x="Üretim Tarihi", y="Uzunluk(m)",
                              color="Makine", symbol="Durum" if "Durum" in df.columns else None,
                              hover_data=["Ürün Kodu","Barkod"] if "Barkod" in df.columns else ["Ürün Kodu"],
                              title="Bobin Uzunluğu — Zaman Akışı",
                              template="plotly_white",
                              color_discrete_sequence=px.colors.qualitative.Set1)
        fig_flow.update_traces(marker=dict(size=8, opacity=.75))
        fig_flow.update_layout(height=380, font=dict(size=12))
        st.plotly_chart(fig_flow, use_container_width=True)

    # Top-10 prefix
    st.markdown('<div class="sec">📦 En Çok Üretilen Ürün Prefixleri</div>', unsafe_allow_html=True)
    if "_Prefix" in df.columns:
        pfx_df = df.groupby("_Prefix").agg(
            Bobin=("Barkod","count") if "Barkod" in df.columns else ("Ürün Kodu","count"),
            Uzunluk_km=("Uzunluk(m)", lambda x: x.sum()/1000) if "Uzunluk(m)" in df.columns else ("Ürün Kodu", "count")
        ).reset_index().sort_values("Bobin", ascending=False).head(10)
        fig_pfx = px.bar(pfx_df, x="_Prefix", y="Bobin",
                          color="Uzunluk_km", title="Top-10 Ürün Prefix (Bobin Sayısı)",
                          color_continuous_scale="Blues", template="plotly_white")
        fig_pfx.update_layout(height=340, coloraxis_showscale=False, font=dict(size=12))
        st.plotly_chart(fig_pfx, use_container_width=True)

# 
#  SAYFA 2 ö VERö GöRööö
# 
elif page == "🧾 Veri Girişi":
    st.markdown('<p class="pg-title">🧾 Operatör Veri Giriş Altyapısı</p>', unsafe_allow_html=True)

    # ─── Kullanım rehberi ───────────────────────────────────────────────
    page_guide(
        "🧾 Operatör Veri Girişi",
        "Bu sayfa, üretim hattındaki operatörlerin kalite ölçüm verilerini manuel olarak sisteme girdiği "
        "altyapıyı sağlar. Excel dosyası olmadan anlık kayıt, izlenebilirlik ve SPC analizine hazır veri "
        "üretimi sağlanır.",
        methodology=(
            "**Kayıt Akışı:** Operatör → Makine → Barkod/QR → Ölçüm → Kaydet → SPC Analiz.\n\n"
            "**Zorunlu Alanlar:** Makine ve Ürün Kodu olmadan kayıt reddedilir; diğer alanlar isteğe bağlıdır.\n\n"
            "**Barkod Okuyucu:** USB/Bluetooth barkod okuyucu klavye gibi çalışıyorsa 'Barkod / QR' alanına "
            "doğrudan okutabilirsiniz — Enter tuşu otomatik geçiş yapar.\n\n"
            "**Ölçüm Değerleri:** Boş bırakılan parametreler NaN (eksik veri) olarak kaydedilir; "
            "SPC analizinde bu satırlar o parametre için atlanır.\n\n"
            "**Durum Kodu Anlamları:** Barkodlandı = henüz test edilmedi, "
            "Kabul = spesifikasyon içinde, Red = spesifikasyon dışı."
        ),
        tips=(
            "⌨️ Tab tuşu ile alanlar arasında hızlı geçiş yapabilirsiniz.\n\n"
            "📋 Girilen kayıtlar oturum boyunca bellekte tutulur; tarayıcı yenilenmeden önce CSV/XLSX olarak indirin.\n\n"
            "🔗 Manuel kayıtlar Excel dosyasıyla birleştirilmez — ayrı bir veri kümesi oluşturur.\n\n"
            "📊 Kayıtlarınız SPC analizinde kullanılmak için 'yüklenen veri' sekmesine otomatik eklenmez; "
            "CSV'yi indirip yeniden yükleyin."
        ),
    )

    # ─── Alan açıklamaları ──────────────────────────────────────────────
    with st.expander("📖 Alan Açıklamaları — Her Sütun Ne Anlama Gelir?", expanded=False):
        st.markdown("""
| Alan | Zorunlu | Açıklama |
|---|:---:|---|
| **Operatör** | | Ölçümü yapan kişinin adı/sicil numarası. İzlenebilirlik ve MSA için önemlidir. |
| **Makine** | ✅ | Üretim makinesi kodu (örn: M01, M02). Makine bazlı SPC analizi için şarttır. |
| **Ürün Kodu** | ✅ | Üretilen ürünün kodu veya prefix'i (örn: MK-00.50). Tolerans tablosu ile eşleşir. |
| **Lot / Parti** | | Üretim lot numarası. Aynı lottaki bobinleri gruplamak ve geri çağırma senaryoları için kullanılır. |
| **Barkod / QR** | | Bobin barkodu veya QR kodu. Barkod okuyucu ile otomatik doldurun. |
| **Rewinder** | | Hangi rewinder makinesinde işlendiği. Makineler arası karşılaştırma için. |
| **Durum** | | Barkodlandı / Kabul / Red — test sonucu veya üretim aşaması. |
| **Üretim Tarihi** | | Bobin üretim tarihi. Zaman serisi analizi için kullanılır. |
| **Ölçüm Değerleri** | | Kalite parametrelerinin sayısal ölçüm değerleri. SPC ve Cpk hesaplamalarında kullanılır. |
""")
        st.markdown("""
**Ölçüm Parametreleri Referansı:**
""")
        param_rows = []
        for pname, pcfg in PARAMS.items():
            param_rows.append({
                "Parametre": f"{pcfg.get('icon','📏')} {pname}",
                "Sütun Adı": pcfg['col'],
                "Birim": pcfg['unit'],
                "Açıklama": pcfg.get('desc', '—')
            })
        st.dataframe(pd.DataFrame(param_rows), use_container_width=True, hide_index=True)

    st.markdown("---")

    # ─── Giriş formu ────────────────────────────────────────────────────
    st.markdown('<div class="sec">📝 Yeni Kayıt Girişi</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="box-info">💡 <b>Makine</b> ve <b>Ürün Kodu</b> zorunludur. '
        'Barkod okuyucu klavye gibi çalışıyorsa doğrudan <b>Barkod / QR</b> alanına okutabilirsiniz. '
        'Tüm alanları doldurduktan sonra <b>💾 Kayıt Ekle</b> butonuna basın.</div>',
        unsafe_allow_html=True)

    with st.form("manual_entry_form", clear_on_submit=True):
        st.markdown("**🏷️ Kimlik Bilgileri**")
        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        m_operator = r1c1.text_input("👤 Operatör",
                                      help="Ölçümü yapan operatörün adı veya sicil numarası")
        m_machine  = r1c2.text_input("⚙️ Makine ✱",
                                      value=sel_mak if sel_mak != "Tümü" else "",
                                      help="Makine kodu zorunludur (örn: M01)")
        m_product  = r1c3.text_input("📦 Ürün Kodu ✱",
                                      value=sel_urun if sel_urun != "Tümü" else "",
                                      help="Ürün kodu zorunludur (örn: MK-00.50.19)")
        m_lot      = r1c4.text_input("🗂️ Lot / Parti",
                                      help="Üretim lot numarası — izlenebilirlik için girilmesi önerilir")

        st.markdown("**🏭 Üretim Detayları**")
        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        m_barcode = r2c1.text_input("🔲 Barkod / QR",
                                     help="Bobin barkodu — barkod okuyucu ile otomatik doldurabilirsiniz")
        m_rew     = r2c2.text_input("🔁 Rewinder",
                                     help="Rewinder makine kodu")
        m_status  = r2c3.selectbox("🚦 Durum",
                                    ["Barkodlandı", "Kabul", "Red"],
                                    help="Barkodlandı: Henüz test edilmedi | Kabul: Spek içinde | Red: Spek dışı")
        m_ts      = r2c4.date_input("📅 Üretim Tarihi",
                                     value=datetime.datetime.now().date(),
                                     help="Bobin üretim tarihi")

        st.markdown("**📏 Ölçüm Değerleri** — Boş bırakılan parametreler eksik veri (NaN) olarak kaydedilir")
        meas = {}
        m_cols = st.columns(4)
        for i, (pname, pcfg) in enumerate(PARAMS.items()):
            meas[pcfg["col"]] = m_cols[i % 4].number_input(
                f"{pcfg.get('icon','📏')} {pname} ({pcfg['unit']})",
                value=None, format="%.4f", key=f"man_in_{i}",
                help=pcfg.get('desc', f'{pname} ölçüm değeri')
            )

        fc1, fc2, fc3 = st.columns([2, 1, 1])
        submitted = fc1.form_submit_button("💾 Kayıt Ekle", type="primary", use_container_width=True)
        fc2.form_submit_button("🔄 Temizle", use_container_width=True)

        if submitted:
            row = {
                "Operatör":     m_operator.strip() if m_operator else "",
                "Makine":       m_machine.strip()  if m_machine  else "",
                "Ürün Kodu":    m_product.strip()  if m_product  else "",
                "Lot":          m_lot.strip()       if m_lot      else "",
                "Barkod":       m_barcode.strip()   if m_barcode  else "",
                "Rewinder":     m_rew.strip()        if m_rew      else "",
                "Durum":        m_status,
                "Üretim Tarihi": pd.to_datetime(m_ts),
            }
            for col_name, val in meas.items():
                row[col_name] = float(val) if has_value(val) else np.nan

            # Validasyon
            errors = []
            if not row["Makine"]:
                errors.append("⚙️ **Makine** alanı zorunludur.")
            if not row["Ürün Kodu"]:
                errors.append("📦 **Ürün Kodu** alanı zorunludur.")
            filled_measurements = sum(1 for v in meas.values() if has_value(v))
            if filled_measurements == 0:
                errors.append("📏 En az bir **ölçüm değeri** girilmelidir.")

            if errors:
                for err in errors:
                    st.error(err)
            else:
                cur = st.session_state["manual_entries"]
                st.session_state["manual_entries"] = pd.concat(
                    [cur, pd.DataFrame([row])], ignore_index=True)
                st.success(
                    f"✅ Kayıt eklendi — Makine: **{row['Makine']}** | "
                    f"Ürün: **{row['Ürün Kodu']}** | "
                    f"{filled_measurements} ölçüm değeri kaydedildi.")

    # ─── Girilen kayıtlar ───────────────────────────────────────────────
    manual_df = st.session_state["manual_entries"].copy()
    st.markdown("---")

    n_records = len(manual_df)
    st.markdown(
        f'<div class="sec">📋 Girilen Kayıtlar '
        f'<span style="font-size:.8rem;font-weight:400;color:#64748b;">({n_records} kayıt)</span>'
        f'</div>', unsafe_allow_html=True)

    if n_records > 0:
        # Özet metrikler
        sm1, sm2, sm3, sm4 = st.columns(4)
        sm1.metric("Toplam Kayıt", n_records)
        sm2.metric("Kabul", int((manual_df["Durum"] == "Kabul").sum()) if "Durum" in manual_df.columns else 0)
        sm3.metric("Red", int((manual_df["Durum"] == "Red").sum()) if "Durum" in manual_df.columns else 0,
                   delta_color="inverse")
        sm4.metric("Benzersiz Makine", manual_df["Makine"].nunique() if "Makine" in manual_df.columns else 0)

        st.dataframe(manual_df, use_container_width=True, height=300)

        # İndirme butonları
        dl1, dl2, dl3 = st.columns(3)
        dl1.download_button(
            "📥 CSV İndir",
            data=manual_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
            file_name="manuel_kalite_kayitlari.csv",
            mime="text/csv",
            use_container_width=True,
        )
        xbuf = BytesIO()
        manual_df.to_excel(xbuf, index=False, engine="openpyxl")
        xbuf.seek(0)
        dl2.download_button(
            "📥 Excel İndir",
            data=xbuf,
            file_name="manuel_kalite_kayitlari.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        if dl3.button("🗑️ Tüm Kayıtları Sil", use_container_width=True, type="secondary"):
            st.session_state["manual_entries"] = pd.DataFrame()
            st.rerun()

        # ─── İzlenebilirlik özetleri ────────────────────────────────────
        st.markdown('<div class="sec">🔎 İzlenebilirlik Özetleri</div>', unsafe_allow_html=True)
        st.caption("Lot, operatör ve makine bazında kayıt dağılımı — anomali ve sorumluluk takibi için kullanın.")
        c1, c2, c3 = st.columns(3)

        if "Lot" in manual_df.columns:
            c1.markdown("**🗂️ Lot Bazında**")
            lot_sum = (manual_df.assign(Kayit=1)
                       .groupby("Lot", dropna=False)
                       .agg(Kayıt=("Kayit", "sum"),
                            Operatörler=("Operatör", lambda x: ", ".join(
                                sorted(set([str(v) for v in x if str(v).strip()]))[:4])),
                            Makineler=("Makine", lambda x: ", ".join(
                                sorted(set([str(v) for v in x if str(v).strip()]))[:4])))
                       .reset_index().sort_values("Kayıt", ascending=False))
            c1.dataframe(lot_sum.head(12), use_container_width=True, height=260)

        if "Operatör" in manual_df.columns:
            c2.markdown("**👤 Operatör Bazında**")
            op_sum = (manual_df["Operatör"].fillna("").astype(str)
                      .replace("", "(Boş)").value_counts().reset_index())
            op_sum.columns = ["Operatör", "Kayıt Sayısı"]
            c2.dataframe(op_sum.head(12), use_container_width=True, height=260)

        if "Makine" in manual_df.columns:
            c3.markdown("**⚙️ Makine Bazında**")
            mk_sum = (manual_df["Makine"].fillna("").astype(str)
                      .replace("", "(Boş)").value_counts().reset_index())
            mk_sum.columns = ["Makine", "Kayıt Sayısı"]
            c3.dataframe(mk_sum.head(12), use_container_width=True, height=260)

        # ─── Ölçüm özet tablosu ─────────────────────────────────────────
        st.markdown('<div class="sec">📊 Ölçüm Değerleri Özeti</div>', unsafe_allow_html=True)
        st.caption("Manuel girilen ölçümlerin istatistiksel özeti — SPC analizine geçmeden önce veri kalitesini kontrol edin.")
        param_cols = [pcfg["col"] for pcfg in PARAMS.values() if pcfg["col"] in manual_df.columns]
        if param_cols:
            desc = manual_df[param_cols].describe().T.round(4)
            desc.index = [f"{pcfg.get('icon','📏')} {pname}"
                          for pname, pcfg in PARAMS.items()
                          if pcfg["col"] in param_cols]
            st.dataframe(desc, use_container_width=True)
        else:
            st.info("Henüz ölçüm değeri girilmedi.")
    else:
        st.markdown("""
<div class="box-info" style="text-align:center;padding:2rem;">
<div style="font-size:2.5rem;">📋</div>
<div style="font-size:1.1rem;font-weight:600;margin:.5rem 0;">Henüz manuel kayıt girilmedi</div>
<div style="font-size:.9rem;color:#64748b;">Yukarıdaki formu doldurup <b>💾 Kayıt Ekle</b> butonuna basın.</div>
</div>""", unsafe_allow_html=True)

# 
#  SAYFA 3 — SPC ANALİZ
# 
elif page == "📉 SPC Analiz":
    st.markdown('<p class="pg-title">📉 SPC Kontrol Grafiği Analizi</p>', unsafe_allow_html=True)
    page_guide(
        "📉 I-MR Kontrol Grafiği & SPC Analizi",
        "Seçilen parametrenin bireysel ölçüm grafiği (I Chart), MR grafiği, CUSUM ve EWMA"
        " analizlerini gösterir. Nelson 8 kuralı + Western Electric kuralları otomatik kontrol edilir.",
        methodology=(
            "**I Chart:** Bireysel ölçümlerin zaman serisinde görselleştirilmesi.\n\n"
            "**UCL/LCL:** X̄ ± 3×σ_within. σ_within = MR̄ / 1.128 formülüyle hesaplanır.\n\n"
            "**Nelson Kuralları:** 8 istatistiksel kural — proses kararsızlık tiplerini tespit eder.\n\n"
            "**CUSUM:** Küçük kaymaları I-MR'den çok daha erken yakalar.\n\n"
            "**EWMA:** Üstel ağırlıklı hareketli ortalama — son ölçümlere daha fazla ağırlık verir."
        ),
        tips=(
            "Tolerans limitlerini kullanmak için Tolerans Tablosu sayfasını doldurun.\n\n"
            "Yoğun veri (>500 ölçüm) için grafik otomatik optimize edilir — ihlal noktaları kırmızı yıldız.\n\n"
            "Phase II analizine geçmeden önce Phase I'de 20+ nokta ile çalışın."
        ),
    )
    render_scope_card(
        scope_info,
        title="Bu sayfada hesaplanan veri kapsamı (tek seri SPC)",
    )
    st.caption(
        "SPC Analiz sayfası tek bir kontrol serisi hesaplar. "
        "Makine/Rewinder kıyaslaması için Proses Yeterliliği sayfasındaki grup modlarını kullanın."
    )

    c_par, c_lim, c_opt = st.columns([1, 1, 1])
    sel_param  = c_par.selectbox("📌 Parametre", list(PARAMS.keys()))
    lim_mode   = c_lim.selectbox("🎯 Limit Modu", [
        "🔄 Otomatik (±3σ veriden)",
        "📐 Manuel Giriş",
        "📋 Tolerans Tablosundan",
        "🔒 Phase II (Dondurulmuş)",
    ])
    show_trend = c_opt.checkbox("📈 Trend Çizgisi", value=False)

    pcfg     = PARAMS[sel_param]
    col_name = pcfg["col"]
    if col_name not in df.columns:
        st.error(f"'{col_name}' sütunu bulunamadı."); st.stop()
    data = pd.to_numeric(df[col_name], errors="coerce").dropna()
    if len(data) < 2:
        st.warning("Yeterli veri yok (min 2 ölçüm gerekli)."); st.stop()
    x_ax = x_full.loc[data.index] if hasattr(x_full, "loc") else x_full

    m0 = spc_metrics(data)
    man_usl = man_lsl = None

    if lim_mode == "📐 Manuel Giriş":
        mc1, mc2 = st.columns(2)
        man_usl = mc1.number_input(f"USL ({pcfg['unit']})", value=None, format="%.4f", key="usl_s")
        man_lsl = mc2.number_input(f"LSL ({pcfg['unit']})", value=None, format="%.4f", key="lsl_s")

    if lim_mode == "🔄 Otomatik (±3σ veriden)":
        usl, lsl, lbl_lim = m0["ucl"], m0["lcl"], "Otomatik ±3σ"
    elif lim_mode == "📐 Manuel Giriş":
        usl, lsl, lbl_lim = man_usl, man_lsl, "Manuel"
    elif lim_mode == "📋 Tolerans Tablosundan":
        if tol_row:
            usl, lsl = tol_limits(tol_row, sel_param)
            lbl_lim = "Tolerans Tablosu"
        else:
            usl, lsl, lbl_lim = None, None, "⚠️ Tolerans bulunamadı — önce prefix seçin"
    else:
        fz = st.session_state["frozen"].get(sel_param)
        if fz: usl, lsl, lbl_lim = fz.get("usl"), fz.get("lsl"), "Phase II Frozen"
        else:   usl, lsl, lbl_lim = None, None, "⚠️ Frozen limit yok — önce Phase I'i dondurun"

    m = spc_metrics(data, usl, lsl) or m0
    if m and m.get('_zero_sigma'):
        st.warning("⚠️ Tüm ölçümler aynı değer — sigma sıfır (0). Cpk/Cp hesaplanamıyor.")

    st.markdown(
        f'<div class="box-info"><b>Limit:</b> {lbl_lim} &nbsp;|&nbsp; '
        f'USL=<b>{f(usl)}</b>  LSL=<b>{f(lsl)}</b> &nbsp;|&nbsp; '
        f'UCL=<b>{f(m["ucl"])}</b>  LCL=<b>{f(m["lcl"])}</b> &nbsp;|&nbsp; '
        f'n=<b>{m["n"]}</b></div>', unsafe_allow_html=True)

    # KPI
    k1,k2,k3,k4,k5,k6 = st.columns(6)
    # v6: Detaylı yardım metinleri ile KPI kartları
    kpi_helps = {
        "Ortalama": "ölçüm ortalaması (X̄). (Within) için hareketli aralık (MR) kullanılır.",
        " (Within)": "Within-subgroup sigma: MR_ort / 1.128. Kısa vadeli proses değişkenliği.",
        "UCL / LCL": "Kontrol limitleri: X̄ ± 3σ(Within). Bu limitler spesifikasyon limiti DEĞİLDİR.",
        "Min / Max": "Veri seti içindeki en küçük ve en büyük gözlem değeri.",
        "Ctrl Dışı": "UCL veya LCL sınırını aşan ölçüm sayısı. Proses kararsızlık sinyali.",
        "Spec Dışı": "USL veya LSL spesifikasyon sınırını aşan ölçüm sayısı. Müşteri şikayeti riski.",
    }
    for col_w, lbl, val, sub, cls in [
        (k1,"Ortalama",   f(m["mean"]),       f"Med={f(m['median'])}", ""),
        (k2," (Within)", f(m["sigma_w"]),    f"Std={f(m['std'])}", ""),
        (k3,"UCL / LCL",  f"{f(m['ucl'])} / {f(m['lcl'])}", "±3σ sınır", ""),
        (k4,"Min / Max",  f"{f(m['min'])} / {f(m['max'])}", "", ""),
        (k5,"Ctrl Dışı",  str(m["out_ctrl"]), f"/{m['n']}", "bad" if m["out_ctrl"] else "ok"),
        (k6,"Spec Dışı",  str(m["out_spec"]), f"/{m['n']}", "bad" if m["out_spec"] else "ok"),
    ]:
        col_w.markdown(
            f'<div class="kpi {cls}" title="{kpi_helps.get(lbl,"")}">'
            f'<div class="kpi-lbl">{lbl} </div>'
            f'<div class="kpi-val">{val}</div><div class="kpi-sub">{sub}</div></div>',
            unsafe_allow_html=True)

    # Nelson kuralları
    violations, v_pts_nelson = nelson_rules(data, m["mean"], m["sigma_w"])
    we_violations, v_pts_we = western_electric_rules(data, m["mean"], m["sigma_w"])
    v_pts = sorted(set(v_pts_nelson) | set(v_pts_we))

    # Nelson ve WE kural ihlalleri - kart görünümü
    if violations:
        total_viols = sum(len(v["pts"]) for v in violations)
        # özet banner
        high_cnt = sum(1 for v in violations if NELSON_RULES.get(v["rule"],{}).get("sev")=="high")
        st.markdown(
            f'''<div class="box-bad">
            🚨 <b>{len(violations)} Nelson kural ihlali tespit edildi - {total_viols} nokta etkilendi</b>
            {"&nbsp;|&nbsp; 🔴 " + str(high_cnt) + " yüksek öncelikli kural" if high_cnt > 0 else ""}
            <br><span style="font-size:.8rem">Aşağıdaki her kural kartında detaylı açıklama ve OCAP aksiyon planı bulunmaktadır.</span>
            </div>''', unsafe_allow_html=True)
        for v in violations:
            nelson_rule_card(v["rule"], v["pts"], len(data))
    elif len(data) >= 8:
        st.markdown('<div class="rule-ok">8 Nelson kuralı kontrol edildi - ihlal bulunamadı. Proses istatistiksel olarak kararlı görünüyor.</div>',
                    unsafe_allow_html=True)

    if we_violations:
        total_we = sum(len(v["pts"]) for v in we_violations)
        with st.expander(f"{len(we_violations)} Western Electric ihlali - {total_we} nokta",
                         expanded=False):
            for v in we_violations:
                st.markdown(
                    f'<div class="rule-bad">🟠 <b>{v["rule"]}: {v["title"]}</b> '
                    f'({len(v["pts"])} nokta)</div>',
                    unsafe_allow_html=True)
    elif len(data) >= 8:
        st.markdown('<div class="rule-ok">Western Electric kuralları: ihlal yok</div>',
                    unsafe_allow_html=True)

    # Deöiöim noktasö
    cp_idx, cp_p, cp_means = change_point(data)
    if cp_idx is not None and cp_p is not None and cp_p < 0.05:
        st.markdown(
            f'<div class="box-warn">⚡ <b>İstatistiksel Değişim Noktası</b> tespit edildi — '
            f'Ölçüm #{cp_idx} civarında (p={cp_p:.4f})<br>'
            f'Δ Ortalama: <b>{cp_means[0]:.4f} → {cp_means[1]:.4f}</b> '
            f'({cp_means[1]-cp_means[0]:+.4f})</div>', unsafe_allow_html=True)

    if has_value(m.get("mr_mean")) and m["mr_mean"] > 0:
        jump_thr = 3 * m["mr_mean"]
        jumps = data.diff().abs() > jump_thr
        jump_cnt = int(jumps.sum())
        if jump_cnt:
            st.markdown(
                f'<div class="box-warn"><b>Ani Sıçrama Tespiti:</b> {jump_cnt} nokta '
                f'|Δ| > 3×MR ({jump_thr:.4f}) eşiğini aştı.</div>',
                unsafe_allow_html=True)

    if has_value(m.get("norm_p")) and m["norm_p"] < 0.05:
        st.markdown(
            f'<div class="box-warn">⚠️ <b>Shapiro-Wilk Normallik Testi:</b> p={m["norm_p"]:.4f} '
            f'— Normal dağılım varsayımı reddedildi. Yorumları dikkatli yapın.</div>',
            unsafe_allow_html=True)

    # Grafikler
    st.markdown('<div class="sec">📈 Kontrol Grafikleri</div>', unsafe_allow_html=True)
        #  Otomatik yorum ve yoöunluk rozeti 
    interp_text = auto_chart_interpretation(m, sel_param, pcfg["unit"], violations)
    badge_html = density_badge(len(data))
    st.markdown(
        f'<div style="display:flex;align-items:flex-start;gap:.75rem;margin:.3rem 0 .7rem 0;">'
        f'<div>{badge_html}</div>'
        f'<div class="box-info" style="flex:1;margin:0;padding:.5rem .85rem">{interp_text}</div>'
        f'</div>', unsafe_allow_html=True)

    t1,t2,t3,t4 = st.tabs([
        "📉 I Kontrol Grafiği","📊 Moving Range",
        "🔢 CUSUM","〰️ EWMA"])

    with t1:
        _max_pts = st.session_state.get("flt_max_pts", 1000)
        _smeth   = st.session_state.get("flt_sample_method", "Düzenli")
        _fig_imr = fig_imr(data, x_ax, m, usl, lsl,
                           title=f"I Kontrol Grafiği — {sel_param} ({pcfg['unit']})",
                           viol_pts=v_pts,
                           cp_idx=cp_idx if (cp_p is not None and cp_p < 0.05) else None,
                           show_trend=show_trend,
                           max_pts=_max_pts, sample_method=_smeth)
        if len(data) > _max_pts:
            st.markdown(density_badge(len(data), min(len(data), _max_pts)), unsafe_allow_html=True)
        st.plotly_chart(_fig_imr, use_container_width=True)

    with t2:
        st.markdown('<div class="box-info">MR grafiği proses değişkenliğini izler. '
                    'UCL üzerindeki noktalar ani değişkenlik artışına işaret eder.</div>',
                    unsafe_allow_html=True)
        st.plotly_chart(fig_mr_chart(data, x_ax, m["mr_mean"], m["mr_ucl"]),
                        use_container_width=True)

    with t3:
        st.markdown(
            '<div class="box-info"><b>CUSUM (Kümülatif Toplam):</b> Küçük kademeli kaymaları '
            'I-MR grafiğinden çok daha erken yakalar. C+=yukarı kayma, C-=aşağı kayma.<br>'
            '<b>k:</b> Referans değeri (σ çarpanı)  |  '
            '<b>h:</b> Karar eşiği (σ çarpanı)</div>', unsafe_allow_html=True)
        cc1, cc2 = st.columns(2)
        kv = cc1.slider("k (× σ)", 0.25, 1.0, 0.5, 0.05,
                         help="Küçük k → hassas, büyük alarm; Büyük k → küçük kaymalar gözden kaçar")
        hv = cc2.slider("h (× σ)", 2.0, 8.0, 5.0, 0.5,
                         help="Küçük h → erken alarm; Büyük h → az yanlış alarm")
        cp2, cm2, H2, sp2, sm2 = compute_cusum(data, m["mean"], m["sigma_w"], kv, hv)
        ns = len(sp2) + len(sm2)
        if ns: st.markdown(f'<div class="box-bad">⚡ CUSUM toplam <b>{ns} sinyal</b> üretti '
                           f'(C+={len(sp2)}, C-={len(sm2)})</div>', unsafe_allow_html=True)
        else:  st.markdown('<div class="rule-ok">✅ CUSUM sinyal üretmedi — Proses kararlı</div>',
                           unsafe_allow_html=True)
        st.plotly_chart(fig_cusum_chart(data, x_ax, cp2, cm2, H2, sp2, sm2,
                                         f"CUSUM — {sel_param} (k={kv}, h={hv})"),
                        use_container_width=True)

    with t4:
        st.markdown(
            '<div class="box-info"><b>EWMA (Üstel Ağırlıklı Hareketli Ortalama):</b> '
            'Son ölçümlere daha fazla ağırlık vererek küçük kaymaları yakalar.<br>'
            '<b>λ (lambda):</b> Küçük → daha fazla düzleştirme, küçük kaymalara hassas<br>'
            '<b>L:</b> Kontrol limiti genişliği (sigma çarpanı)</div>', unsafe_allow_html=True)
        ec1, ec2 = st.columns(2)
        lv = ec1.slider("λ (lambda)", 0.05, 0.40, 0.20, 0.05,
                         help="0.05-0.10: küçük kayma, 0.20-0.40: orta/büyük kayma")
        Lv = ec2.slider("L (sigma çarpanı)", 2.0, 3.5, 3.0, 0.1)
        ev, ucl_e, lcl_e, es = compute_ewma(data, m["mean"], m["sigma_w"], lv, Lv)
        if es: st.markdown(f'<div class="box-bad">⚡ EWMA <b>{len(es)} sinyal</b> üretti</div>',
                           unsafe_allow_html=True)
        else:  st.markdown('<div class="rule-ok">✅ EWMA sinyal üretmedi — Proses kararlı</div>',
                           unsafe_allow_html=True)
        st.plotly_chart(fig_ewma_chart(data, x_ax, ev, ucl_e, lcl_e, m["mean"], es, lv,
                                        f"EWMA — {sel_param} (λ={lv}, L={Lv})"),
                        use_container_width=True)

# 
#  SAYFA 4 ö KLASöK KONTROL KARTLARI
# 
elif page == "🧭 Klasik Kontrol Kartları":
    st.markdown('<p class="pg-title">🧭 Klasik Kontrol Kartları</p>', unsafe_allow_html=True)
    st.markdown(
        '<div class="box-info"><b>Desteklenen kartlar:</b> X-R, X-S, P, NP, C, U. '
        'Alt grup boyutu ve gruplama seçimine göre UCL/LCL/CL otomatik hesaplanır.</div>',
        unsafe_allow_html=True)

    chart_mode = st.selectbox("Kart Tipi", ["X-R", "X-S", "P", "NP", "C", "U"], key="classic_mode")
    numeric_cols = [c for c in df.columns if pd.to_numeric(df[c], errors="coerce").notna().sum() >= 2]
    group_cols = [c for c in df.columns if 2 <= df[c].nunique(dropna=True) <= 250]

    if chart_mode in ["X-R", "X-S"]:
        if not numeric_cols:
            st.warning("Sayısal veri sütunu bulunamadı.")
            st.stop()

        cc1, cc2, cc3 = st.columns([1.2, 1.2, 1.0])
        val_col = cc1.selectbox("Ölçüm Sütunu", numeric_cols, key="classic_val_col")
        grp_opt = ["(Sıralı Alt Grup)"] + group_cols
        grp_sel = cc2.selectbox("Alt Grup Anahtarı", grp_opt, key="classic_grp_col")
        grp_size = cc3.slider("Alt Grup Boyutu", 2, 10, 5, 1, key="classic_grp_size")
        subgroup_col = None if grp_sel == "(Sıralı Alt Grup)" else grp_sel

        sub_df = prepare_variable_subgroups(df, val_col, subgroup_col=subgroup_col, subgroup_size=grp_size)
        if sub_df.empty:
            st.warning("Yeterli alt grup oluşturulamadı. Grup seçimini veya alt grup boyutunu değiştirin.")
            st.stop()

        if chart_mode == "X-R":
            result, err = compute_xbar_r_chart(sub_df)
            sub_label, sub_key = "R Kartı", "r"
            cl_key, ucl_key, lcl_key = "cl_r", "ucl_r", "lcl_r"
        else:
            result, err = compute_xbar_s_chart(sub_df)
            sub_label, sub_key = "S Kartı", "s"
            cl_key, ucl_key, lcl_key = "cl_s", "ucl_s", "lcl_s"

        if err:
            st.warning(err)
            st.stop()

        st.markdown(
            f'<div class="box-info"><b>Aktif alt grup:</b> {len(result["subgroup"])} adet | '
            f'<b>n:</b> {result["n"]}</div>',
            unsafe_allow_html=True)

        tx, ts = st.tabs(["X Kartı", sub_label])
        with tx:
            fig_x, out_x = fig_control_chart_series(
                result["subgroup"], result["xbar"], result["cl_x"], result["ucl_x"], result["lcl_x"],
                title=f"X Kartı — {val_col}", y_title=f"{val_col} Ortalama"
            )
            st.plotly_chart(fig_x, use_container_width=True)
        with ts:
            fig_s, out_s = fig_control_chart_series(
                result["subgroup"], result[sub_key], result[cl_key], result[ucl_key], result[lcl_key],
                title=f"{sub_label} — {val_col}",
                y_title="Aralık (R)" if sub_key == "r" else "Standart Sapma (S)"
            )
            st.plotly_chart(fig_s, use_container_width=True)

        if (out_x + out_s) > 0:
            st.markdown(
                f'<div class="box-bad"> Toplam <b>{out_x + out_s}</b> kontrol dışı nokta tespit edildi.</div>',
                unsafe_allow_html=True)
        else:
            st.markdown('<div class="rule-ok"> X ve alt kart kontrol altında.</div>', unsafe_allow_html=True)

    else:
        if not group_cols:
            st.warning("Attribute kartları için gruplama yapılacak uygun sütun bulunamadı.")
            st.stop()

        ac1, ac2, ac3 = st.columns([1.2, 1.2, 1.0])
        attr_group = ac1.selectbox("Gruplama", group_cols, key="attr_group")
        defect_sources = []
        if "Durum" in df.columns:
            defect_sources.append("Durum=Red (otomatik)")
        defect_sources += numeric_cols
        if not defect_sources:
            st.warning("Hata/defect kaynağı için sütun bulunamadı.")
            st.stop()
        defect_source = ac2.selectbox("Defect Kaynağı", defect_sources, key="attr_defect_src")
        min_group_n = ac3.slider("Min Grup n", 1, 30, 2, 1, key="attr_min_n")

        agg_rows = []
        for g, gdf in df.groupby(attr_group, sort=False):
            if len(gdf) < min_group_n:
                continue
            if defect_source == "Durum=Red (otomatik)":
                defect = int((gdf["Durum"].astype(str) == "Red").sum())
            else:
                defect = float(pd.to_numeric(gdf[defect_source], errors="coerce").fillna(0).sum())
            agg_rows.append({"grp": str(g), "defect": defect, "n": len(gdf)})

        agg_df = pd.DataFrame(agg_rows)
        if len(agg_df) < 2:
            st.warning("Yeterli grup oluşmadı. Gruplama veya minimum grup n değerini değiştirin.")
            st.stop()

        chart, err = compute_attribute_chart(
            agg_df["defect"],
            chart_type=chart_mode,
            sample_size_series=agg_df["n"] if chart_mode in ["P", "NP", "U"] else None,
            x_labels=agg_df["grp"],
        )
        if err:
            st.warning(err)
            st.stop()

        fig_attr, out_attr = fig_control_chart_series(
            chart["x"], chart["y"], chart["cl"], chart["ucl"], chart["lcl"],
            title=f'{chart["title"]} — {attr_group} bazlı',
            y_title=chart["ylabel"],
        )
        st.plotly_chart(fig_attr, use_container_width=True)
        st.dataframe(
            agg_df.rename(columns={"grp": "Grup", "defect": "Defect", "n": "örneklem n"}),
            use_container_width=True, height=260
        )
        if out_attr:
            st.markdown(
                f'<div class="box-bad">{chart["title"]} üzerinde <b>{out_attr}</b> kontrol dışı nokta var.</div>',
                unsafe_allow_html=True)
        else:
            st.markdown('<div class="rule-ok">Seçili attribute kart kontrol altında.</div>',
                        unsafe_allow_html=True)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 3 — PROSES YETERLİLİöİ
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
elif page == "⭐ Proses Yeterliliği":
    st.markdown('<p class="pg-title">⭐ Proses Yeterliliği — Cp / Cpk / Pp / Ppk</p>',
                unsafe_allow_html=True)
    page_guide(
        "⭐ Proses Yeterliliği (Cp/Cpk/Pp/Ppk)",
        "Seçilen parametrenin kısa vadeli (Cp/Cpk) ve uzun vadeli (Pp/Ppk) proses"
        " yeterliliğini hesaplar. Histogram, Q-Q grafik ve Cpk göstergesi ile görselleştirir.",
        methodology=(
            "**Cp:** (USL-LSL) / (6×σ_within) — tolerans/proses yayılımı oranı.\n\n"
            "**Cpk:** min(Cpu, Cpl) — merkezleme dikkate alınarak kısa vadeli yeterlilik.\n\n"
            "**Cpu:** (USL - X̄) / (3×σ) — Üst sınıra olan mesafe yeterliliği.\n\n"
            "**Cpl:** (X̄ - LSL) / (3×σ) — Alt sınıra olan mesafe yeterliliği.\n\n"
            "**Pp/Ppk:** Uzun vadeli Cp/Cpk eşdeğerleri (σ_overall kullanılır).\n\n"
            "**PPM Tahmini:** Z_usl ve Z_lsl kullanılarak normal dağılım altında hata oranı.\n\n"
            "**Cpk güven aralığı:** Bissell yaklaşımı ile %95 CI (n≥10 gerekir)."
        ),
        tips=(
            "💡 **CPK hesaplamak için USL ve LSL girmelisiniz** — Manuel, Tolerans Tablosu veya Prefix seçin.\n\n"
            "Cpk < 1.0 ise ürün spesifikasyonu dışına çıkma riski yüksektir → OCAP başlatın.\n\n"
            "Cpk ile Ppk arasındaki büyük fark proses kararsızlığına işaret eder.\n\n"
            "Q-Q grafiğinde noktalar çizgiden sapıyorsa normallik varsayımı bozulmuştur."
        ),
    )

    # ─── Parametre ve limit seçimi ─────────────────────────────────────
    render_scope_card(
        scope_info,
        title="Bu sayfada Cpk hesabına giren veri kapsamı",
    )

    ultra_simple = st.toggle(
        "🟢 Çok Sade Mod",
        value=True,
        key="cp_ultra_simple_mode",
        help="Sadece temel adımları gösterir: Parametre + Hedef + Limit + Hesapla.",
    )
    if ultra_simple:
        st.markdown(
            '<div class="box-info"><b>Hızlı kullanım:</b> 1) Parametre seçin, '
            '2) Hedef seçin, 3) USL/LSL girin, 4) Hızlı Hesapla.</div>',
            unsafe_allow_html=True,
        )
        s1, s2 = st.columns([1, 1])
        sp_s = s1.selectbox("1) Parametre", list(PARAMS.keys()), key="cp_sade_param")
        goal_map = {
            "Tek Cpk (tek grup)": "Tek Cpk (Makine+Rewinder birleşik)",
            "Makine karşılaştır": "Makine bazlı Cpk",
            "Rewinder karşılaştır": "Rewinder bazlı Cpk",
            "Makine x Rewinder karşılaştır": "Makine x Rewinder Cpk",
        }
        goal_s = s2.selectbox("2) Hedef", list(goal_map.keys()), key="cp_sade_goal")
        calc_mode_s = goal_map[goal_s]
        st.markdown(
            f'<div class="box-info"><b>Otomatik hesap modu:</b> {calc_mode_s}</div>',
            unsafe_allow_html=True,
        )

        pcfg_s, col_s = PARAMS[sp_s], PARAMS[sp_s]["col"]
        data_s = pd.to_numeric(df[col_s], errors="coerce").dropna() if col_s in df.columns else pd.Series([], dtype=float)
        if len(data_s) < 2:
            st.warning("Seçilen parametre için yeterli veri yok (en az 2 ölçüm).")
            st.stop()

        rew_col_s = rewinder_col(df)
        machine_groups_s = int(df["Makine"].nunique()) if "Makine" in df.columns else 0
        if rew_col_s:
            rew_groups_s = int(df[rew_col_s].astype(str).replace({"": "(Boş)", "nan": "(Boş)"}).nunique())
        else:
            rew_groups_s = 0
        if rew_col_s and "Makine" in df.columns:
            combo_groups_s = int(
                df.assign(_rw=df[rew_col_s].astype(str).replace({"": "(Boş)", "nan": "(Boş)"}))
                .groupby(["Makine", "_rw"], dropna=False)
                .ngroups
            )
        else:
            combo_groups_s = 0

        tol_u_s = tol_l_s = None
        if tol_row:
            tol_u_s, tol_l_s = tol_limits(tol_row, sp_s)

        l1, l2, l3 = st.columns([1, 1, 1])
        use_tol_s = has_value(tol_u_s) and has_value(tol_l_s) and l1.checkbox(
            "Toleransı kullan", value=True, key="cp_sade_use_tol"
        )
        if use_tol_s:
            u2_s, l2_s = float(tol_u_s), float(tol_l_s)
            l2.metric("USL", f"{u2_s:.4f}")
            l3.metric("LSL", f"{l2_s:.4f}")
        else:
            l1.caption("USL/LSL manuel girin")
            u2_s = l2.number_input(
                f"USL ({pcfg_s['unit']})",
                value=None,
                format="%.4f",
                key="cp_sade_usl",
            )
            l2_s = l3.number_input(
                f"LSL ({pcfg_s['unit']})",
                value=None,
                format="%.4f",
                key="cp_sade_lsl",
            )

        if calc_mode_s != "Tek Cpk (Makine+Rewinder birleşik)":
            min_n_s = st.select_slider(
                "Minimum grup örnek sayısı (n)",
                options=[5, 10, 15, 20, 25, 30, 40, 50],
                value=20,
                key="cp_sade_min_n",
            )
        else:
            min_n_s = 2

        sig_s = "|".join([
            str(sp_s), str(goal_s), str(u2_s), str(l2_s), str(min_n_s),
            str(len(df)), str(machine_groups_s), str(rew_groups_s), str(combo_groups_s),
            str(sel_rew), str(sel_pfx), str(sel_urun), str(sel_hafta), str(sel_ay),
            ",".join([str(v) for v in (sel_mak_list or [])]),
        ])
        if st.session_state.get("cp_sade_sig") != sig_s:
            st.session_state["cp_sade_ready"] = False
        if st.button("🧮 Hızlı Hesapla", key="cp_sade_run_btn", type="primary", use_container_width=True):
            st.session_state["cp_sade_ready"] = True
            st.session_state["cp_sade_sig"] = sig_s
        if not st.session_state.get("cp_sade_ready", False):
            st.info("Devam etmek için `🧮 Hızlı Hesapla` butonuna basın.")
            st.stop()

        if not (has_value(u2_s) and has_value(l2_s)):
            st.warning("Cpk hesaplamak için USL ve LSL gerekli.")
            st.stop()
        if float(u2_s) <= float(l2_s):
            st.warning("USL, LSL değerinden büyük olmalıdır.")
            st.stop()

        if calc_mode_s == "Makine bazlı Cpk" and machine_groups_s < 2:
            st.warning("Makine karşılaştırma için en az 2 farklı makine kalmalıdır.")
            st.stop()
        if calc_mode_s == "Rewinder bazlı Cpk":
            if not rew_col_s:
                st.warning("Bu veri setinde Rewinder kolonu yok.")
                st.stop()
            if rew_groups_s < 2:
                st.warning("Rewinder karşılaştırma için en az 2 farklı rewinder kalmalıdır.")
                st.stop()
        if calc_mode_s == "Makine x Rewinder Cpk":
            if not rew_col_s:
                st.warning("Makine x Rewinder karşılaştırması için Rewinder kolonu gerekir.")
                st.stop()
            if combo_groups_s < 2:
                st.warning("Karşılaştırma için en az 2 farklı Makine x Rewinder kombinasyonu kalmalıdır.")
                st.stop()

        m_s = spc_metrics(data_s, float(u2_s), float(l2_s))
        if m_s is None:
            st.warning("Hesaplama yapılamadı.")
            st.stop()

        iv_s, il_s, cls_s, _ = cpk_level(m_s.get("cpk"))
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Cpk", f"{m_s['cpk']:.3f}" if has_value(m_s.get("cpk")) else "—")
        k2.metric("Cp", f"{m_s['cp']:.3f}" if has_value(m_s.get("cp")) else "—")
        k3.metric("Örnek Sayısı", f"{m_s['n']:,}")
        k4.metric("Spec Dışı", f"{m_s['out_spec']}")
        st.markdown(
            f'<div class="box-{"ok" if cls_s=="ok" else "warn" if cls_s=="warn" else "bad"}">'
            f'<b>Sonuç:</b> {iv_s} {il_s}</div>',
            unsafe_allow_html=True,
        )

        if calc_mode_s != "Tek Cpk (Makine+Rewinder birleşik)":
            if calc_mode_s == "Makine bazlı Cpk":
                grp_cols_s = ["Makine"]
            elif calc_mode_s == "Rewinder bazlı Cpk":
                grp_cols_s = [rew_col_s] if rew_col_s else []
            else:
                grp_cols_s = ["Makine", rew_col_s] if rew_col_s else ["Makine"]

            grp_df_s, grp_err_s = capability_by_group(
                df_src=df,
                value_col=col_s,
                group_cols=[c for c in grp_cols_s if c],
                usl=float(u2_s),
                lsl=float(l2_s),
                min_n=int(min_n_s),
            )
            if grp_err_s:
                st.warning(grp_err_s)
                st.stop()
            if grp_df_s.empty:
                st.warning("Grup bazlı sonuç üretilemedi.")
                st.stop()

            show_cols_s = [c for c in ["Grup", "n", "Cpk", "Durum"] if c in grp_df_s.columns]
            st.markdown("**Grup Bazlı Özet**")
            st.dataframe(grp_df_s[show_cols_s], use_container_width=True, height=320)

            valid_s = grp_df_s.dropna(subset=["Cpk"])
            if len(valid_s):
                worst = valid_s.sort_values("Cpk").iloc[0]
                st.markdown(
                    f'<div class="box-warn"><b>En düşük Cpk grup:</b> {worst["Grup"]} '
                    f'| Cpk = {worst["Cpk"]:.3f}</div>',
                    unsafe_allow_html=True,
                )
        st.stop()

    cp_sel, cm_sel = st.columns([1, 1])
    sp = cp_sel.selectbox("📌 Parametre", list(PARAMS.keys()), key="cp_p")
    lm = cm_sel.selectbox("🎯 Limit Modu",
                           ["📐 Manuel Giriş","📋 Tolerans Tablosundan","🔄 Otomatik ±3σ"], key="cp_lm")

    wizard_mode = st.toggle(
        "🧭 Sihirbaz Modu (Önerilen)",
        value=True,
        key="cp_wizard_mode",
        help="Hedefinizi seçin; uygulama Cpk hesap modunu otomatik ayarlasın ve hesaplama adımlarını yönetsin.",
    )

    wizard_cfg = {
        "Tek grup Cpk (tek hat / tek ürün)": {
            "mode": "Tek Cpk (Makine+Rewinder birleşik)",
            "action": "Sol filtreden mümkünse 1 makine ve gerekirse 1 rewinder seçin.",
        },
        "Makineleri kıyasla (hangi makine daha iyi?)": {
            "mode": "Makine bazlı Cpk",
            "action": "Makine filtresini boş bırakın veya en az 2 makine seçili tutun.",
        },
        "Rewinder'ları kıyasla": {
            "mode": "Rewinder bazlı Cpk",
            "action": "Rewinder filtresini Tümü bırakın; karşılaştırma için en az 2 rewinder gerekli.",
        },
        "Makine x Rewinder kök neden analizi": {
            "mode": "Makine x Rewinder Cpk",
            "action": "Filtreyi mümkün olduğunca geniş bırakın; kombinasyon karşılaştırması için kullanın.",
        },
    }

    if wizard_mode:
        wiz_goal = st.radio(
            "1) Hesap hedefinizi seçin",
            list(wizard_cfg.keys()),
            key="cp_wizard_goal",
        )
        calc_mode = wizard_cfg[wiz_goal]["mode"]
        st.session_state["cp_calc_mode"] = calc_mode
        st.markdown(
            f'<div class="box-info"><b>2) Otomatik seçilen Cpk modu:</b> {calc_mode}<br>'
            f'<span style="font-size:.82rem"><b>3) Ne yapmalıyım?</b> {wizard_cfg[wiz_goal]["action"]}</span></div>',
            unsafe_allow_html=True,
        )
    else:
        calc_mode = st.radio(
            "🧮 Cpk Hesap Modu",
            [
                "Tek Cpk (Makine+Rewinder birleşik)",
                "Makine bazlı Cpk",
                "Rewinder bazlı Cpk",
                "Makine x Rewinder Cpk",
            ],
            horizontal=True,
            key="cp_calc_mode",
            help="Tek modda filtrelenmiş tüm veriden Cpk hesaplanır. Grup modlarında Cpk her grup için ayrı hesaplanır.",
        )

    if calc_mode != "Tek Cpk (Makine+Rewinder birleşik)":
        min_n_grp = st.slider(
            "Grup bazlı analiz için minimum n",
            min_value=2,
            max_value=200,
            value=25,
            step=1,
            key="cp_grp_min_n",
            help="Bu eşikten düşük örneklemli gruplar grup bazlı tabloda gösterilmez.",
        )
    else:
        min_n_grp = 2

    rew_col_active = rewinder_col(df)
    machine_groups = int(df["Makine"].nunique()) if "Makine" in df.columns else 0
    if rew_col_active:
        rew_groups = int(
            df[rew_col_active].astype(str).replace({"": "(Boş)", "nan": "(Boş)"}).nunique()
        )
    else:
        rew_groups = 0
    if rew_col_active and "Makine" in df.columns:
        combo_groups = int(
            df.assign(_rw=df[rew_col_active].astype(str).replace({"": "(Boş)", "nan": "(Boş)"}))
            .groupby(["Makine", "_rw"], dropna=False)
            .ngroups
        )
    else:
        combo_groups = 0

    mode_notes = {
        "Tek Cpk (Makine+Rewinder birleşik)": (
            "Filtrelenmiş verinin tamamı tek grup kabul edilir ve tek Cpk hesaplanır. "
            "Tek bir makine/rewinder performansı görmek istiyorsanız sol filtreden onu seçin."
        ),
        "Makine bazlı Cpk": (
            "Her makine için ayrı Cpk hesaplanır. Sağlıklı kıyas için en az 2 farklı makine verisi bırakın."
        ),
        "Rewinder bazlı Cpk": (
            "Her rewinder için ayrı Cpk hesaplanır. Sol panelde Rewinder filtresini Tümü bırakmanız önerilir."
        ),
        "Makine x Rewinder Cpk": (
            "Her Makine+Rewinder kombinasyonu ayrı grup kabul edilir. En detaylı karşılaştırma modudur."
        ),
    }
    st.markdown(
        f'<div class="box-info"><b>Seçili Cpk modu:</b> {calc_mode}<br>'
        f'<span style="font-size:.82rem">{mode_notes.get(calc_mode, "")}</span><br>'
        f'<span style="font-size:.80rem">Grupta kalan kategori sayısı: '
        f'Makine <b>{machine_groups}</b>, Rewinder <b>{rew_groups}</b>, '
        f'Makine x Rewinder <b>{combo_groups}</b>.</span></div>',
        unsafe_allow_html=True,
    )

    wizard_blockers = []
    if calc_mode == "Makine bazlı Cpk" and machine_groups < 2:
        msg = "Makine bazlı kıyas için filtre sonrası en az 2 farklı makine kalmalıdır."
        st.warning(msg)
        wizard_blockers.append(msg)
    if calc_mode == "Rewinder bazlı Cpk":
        if not rew_col_active:
            msg = "Veri setinde Rewinder kolonu bulunamadı. Bu mod için Rewinder alanı gereklidir."
            st.warning(msg)
            wizard_blockers.append(msg)
        elif rew_groups < 2:
            msg = "Rewinder bazlı kıyas için filtre sonrası en az 2 farklı rewinder kalmalıdır."
            st.warning(msg)
            wizard_blockers.append(msg)
    if calc_mode == "Makine x Rewinder Cpk":
        if not rew_col_active:
            msg = "Makine x Rewinder modu için veri setinde Rewinder kolonu gereklidir."
            st.warning(msg)
            wizard_blockers.append(msg)
        elif combo_groups < 2:
            msg = "Makine x Rewinder kıyası için filtre sonrası en az 2 farklı kombinasyon kalmalıdır."
            st.warning(msg)
            wizard_blockers.append(msg)
    if calc_mode == "Tek Cpk (Makine+Rewinder birleşik)" and machine_groups != 1:
        st.info("Tek grup Cpk için sol filtreden tek makine seçmeniz önerilir.")

    if wizard_mode:
        sig_parts = [
            str(sp), str(lm), str(calc_mode), str(min_n_grp),
            str(len(df)), str(machine_groups), str(rew_groups), str(combo_groups),
            str(sel_rew), str(sel_pfx), str(sel_urun), str(sel_hafta), str(sel_ay),
            ",".join([str(v) for v in (sel_mak_list or [])]),
        ]
        wiz_sig = "|".join(sig_parts)
        if st.session_state.get("cp_wizard_sig") != wiz_sig:
            st.session_state["cp_wizard_ready"] = False

        w1, w2 = st.columns([1, 2])
        if w1.button("🧮 Hesapla", key="cp_wizard_calc_btn", type="primary", use_container_width=True):
            st.session_state["cp_wizard_ready"] = True
            st.session_state["cp_wizard_sig"] = wiz_sig

        if wizard_blockers:
            w2.markdown(
                '<div class="box-bad"><b>Hesaplama durduruldu:</b> '
                'Sihirbaz hedefi için filtreleri düzeltin ve tekrar hesaplayın.</div>',
                unsafe_allow_html=True,
            )
            st.stop()
        if not st.session_state.get("cp_wizard_ready", False):
            w2.markdown(
                '<div class="box-info"><b>Hazır:</b> Hedef ve filtreleri seçtikten sonra '
                '<b>🧮 Hesapla</b> butonuna basın.</div>',
                unsafe_allow_html=True,
            )
            st.stop()

    pcfg2, col2 = PARAMS[sp], PARAMS[sp]["col"]
    data2 = pd.to_numeric(df[col2], errors="coerce").dropna() if col2 in df.columns else pd.Series([], dtype=float)
    if len(data2) < 2: st.warning("Yeterli veri yok."); st.stop()

    u2 = l2 = None
    if lm == "📐 Manuel Giriş":
        st.markdown("""
<div class="box-info">
<b>USL ve LSL</b> değerlerini girin. Bu değerler ürün standardından veya teknik çizimden alınmalıdır.<br>
<span style="font-size:.82rem">Örnek: Ort. İzolasyon için USL=0.40 mm, LSL=0.28 mm gibi.</span>
</div>""", unsafe_allow_html=True)
        ma, mb, mc, md = st.columns(4)
        u2 = ma.number_input(f"📈 USL — Üst Limit ({pcfg2['unit']})", value=None, format="%.4f",
                              key="u2", help="Üst Spesifikasyon Limiti: Bu değerin üzerindeki ölçümler ret sayılır")
        l2 = mb.number_input(f"📉 LSL — Alt Limit ({pcfg2['unit']})", value=None, format="%.4f",
                              key="l2", help="Alt Spesifikasyon Limiti: Bu değerin altındaki ölçümler ret sayılır")

        # Anlık özet hint
        if has_value(u2) and has_value(l2):
            d_mean = float(data2.mean())
            d_std  = float(data2.std(ddof=1))
            if u2 > l2:
                est_cp  = (u2 - l2) / (6 * d_std) if d_std > 0 else 0
                est_cpu = (u2 - d_mean) / (3 * d_std) if d_std > 0 else 0
                est_cpl = (d_mean - l2) / (3 * d_std) if d_std > 0 else 0
                est_cpk = min(est_cpu, est_cpl)
                cpk_icon = "🌟" if est_cpk >= 1.67 else ("✅" if est_cpk >= 1.33 else ("⚠️" if est_cpk >= 1.0 else "❌"))
                mc.metric("Anlık Cpk Tahmini", f"{est_cpk:.3f}", delta=None)
                md.metric("Anlık Cp Tahmini", f"{est_cp:.3f}", delta=None)
                st.markdown(f'<div class="box-{"ok" if est_cpk>=1.33 else "warn" if est_cpk>=1.0 else "bad"}">'
                            f'{cpk_icon} Tahmini Cpk = <b>{est_cpk:.3f}</b> | '
                            f'Tolerans Genişliği = <b>{u2-l2:.4f} {pcfg2["unit"]}</b> | '
                            f'Proses ±3σ = <b>{6*d_std:.4f} {pcfg2["unit"]}</b></div>',
                            unsafe_allow_html=True)
            else:
                st.error("❌ USL, LSL'den büyük olmalıdır!")
                u2 = l2 = None
    elif lm == "📋 Tolerans Tablosundan" and tol_row:
        u2, l2 = tol_limits(tol_row, sp)
        if has_value(u2) or has_value(l2):
            st.markdown(
                f'<div class="box-ok">✅ Tolerans tablosundan yüklendi: '
                f'USL = <b>{u2 if has_value(u2) else "—"}</b> | '
                f'LSL = <b>{l2 if has_value(l2) else "—"}</b></div>',
                unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="box-warn">⚠️ <b>{sel_pfx}</b> için tolerans tablosunda bu parametre bulunamadı. '
                        f'Tolerans Tablosu sayfasından ekleyin.</div>', unsafe_allow_html=True)
    elif lm == "📋 Tolerans Tablosundan" and not tol_row:
        st.markdown('<div class="box-warn">⚠️ Prefix seçilmedi. Sol panelden Ürün Prefix seçin veya '
                    'Manuel Giriş modunu kullanın.</div>', unsafe_allow_html=True)

    m2 = spc_metrics(data2, u2, l2) or spc_metrics(data2)
    if m2 is None:
        st.warning("⚠️ Yeterli veri yok (min. 2 ölçüm gerekli). Filtrelerinizi genişletin.")
        st.stop()

    if not has_value(u2) or not has_value(l2):
        st.markdown(
            '<div class="box-warn">⚠️ <b>Cp/Cpk hesabı için USL ve LSL gereklidir.</b> '
            'Yukarıdan limit modunu seçin ve değerleri girin. '
            'UCL/LCL (kontrol limitleri) ile karıştırmayın — bunlar prosesten otomatik hesaplanır, '
            'USL/LSL ise ürün standardından (tolerans) alınır.</div>', unsafe_allow_html=True)

    iv, il, cls2, color2 = cpk_level(m2["cpk"])

    g1, g2, g3 = st.columns([1.2, 1.4, 1.4])
    with g1:
        st.plotly_chart(fig_gauge(m2["cpk"], "Cpk"), use_container_width=True)
        # v6: Cpk açıklama tablosu
        cpk_explanation_box(m2)

    with g2:
        st.markdown('<div class="sec">Yeterlilik İndeksleri</div>', unsafe_allow_html=True)
        for lbl, val, help_txt in [
            ("Cp",  m2["cp"],  "Proses potansiyeli (merkezleme görmez)"),
            ("Cpk", m2["cpk"], "Gerçek yeterlilik (Within σ kullanır)"),
            ("Cpu", m2.get("cpu"), "Üst spece yakınlık"),
            ("Cpl", m2.get("cpl"), "Alt spece yakınlık"),
            ("Pp",  m2["pp"],  "Uzun vadeli potansiyel (Overall σ)"),
            ("Ppk", m2["ppk"], "Uzun vadeli yeterlilik (Overall σ)"),
        ]:
            iv2, il2, ic2, _ = cpk_level(val)
            v_str = f(val, 3) if has_value(val) else "—"
            st.markdown(
                f'<div class="kpi {ic2}" style="padding:.4rem .7rem;margin:.15rem 0;" '
                f'title="{help_txt}">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<span class="kpi-lbl" style="text-transform:none;font-size:.8rem;">{lbl}</span>'
                f'<span style="font-size:1.15rem;font-weight:800;">{v_str} {iv2}</span>'
                f'</div></div>', unsafe_allow_html=True)

        # Cpk güven aralığı
        if has_value(m2.get("cpk_lo")) and has_value(m2.get("cpk_hi")):
            st.markdown(
                f'<div class="box-info" style="font-size:.75rem;">95% CI Cpk: '
                f'[{m2["cpk_lo"]:.3f} — {m2["cpk_hi"]:.3f}]</div>',
                unsafe_allow_html=True)

    with g3:
        st.markdown('<div class="sec">İstatistikler</div>', unsafe_allow_html=True)
        stat_items = [
            ("Sigma Seviyesi", f"{m2['sigma_level']:.2f}σ" if has_value(m2["sigma_level"]) else "—"),
            ("PPM (tahmin)", f"{m2['ppm']:,.0f}" if has_value(m2["ppm"]) else "—"),
            ("Ortalama",      f(m2["mean"])),
            ("Medyan",        f(m2["median"])),
            ("σ (Within)",    f(m2["sigma_w"])),
            ("Std (Overall)", f(m2["std"])),
            ("Min / Max",     f"{f(m2['min'])} / {f(m2['max'])}"),
            ("Q1 / Q3",       f"{f(m2['q1'],3)} / {f(m2['q3'],3)}"),
            ("Çarpıklık",     f(m2["skew"], 3)),
            ("Basıklık",      f(m2["kurt"], 3)),
            ("Shapiro-Wilk p",f"{m2['norm_p']:.4f}" if has_value(m2["norm_p"]) else "—"),
            ("n",             str(m2["n"])),
        ]
        for lbl, val in stat_items:
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;'
                f'padding:.22rem .5rem;border-bottom:1px solid #e2e8f0;font-size:.82rem;">'
                f'<span style="color:#64748b">{lbl}</span><b>{val}</b></div>',
                unsafe_allow_html=True)

    # Grup bazlı Cpk modları
    if calc_mode != "Tek Cpk (Makine+Rewinder birleşik)":
        st.markdown('<div class="sec">🧮 Grup Bazlı Cpk Sonuçları</div>', unsafe_allow_html=True)
        rew_group_col = "_Rewinder" if "_Rewinder" in df.columns else ("Rewinder" if "Rewinder" in df.columns else None)
        if calc_mode == "Makine bazlı Cpk":
            grp_cols = ["Makine"]
            grp_title = "Makine Bazlı Cpk"
        elif calc_mode == "Rewinder bazlı Cpk":
            grp_cols = [rew_group_col] if rew_group_col else []
            grp_title = "Rewinder Bazlı Cpk"
        else:
            grp_cols = ["Makine", rew_group_col] if rew_group_col else ["Makine"]
            grp_title = "Makine x Rewinder Bazlı Cpk"

        grp_df, grp_err = capability_by_group(
            df_src=df,
            value_col=col2,
            group_cols=[c for c in grp_cols if c],
            usl=u2,
            lsl=l2,
            min_n=min_n_grp,
        )
        if grp_err:
            st.warning(grp_err)
        elif grp_df.empty:
            st.warning("Grup bazlı Cpk için yeterli veri bulunamadı.")
        else:
            if not (has_value(u2) and has_value(l2)):
                st.info("USL/LSL girilmediği için Cpk/Ppk sütunları boş olabilir. Limit girerseniz grup Cpk hesaplanır.")

            valid_grp = grp_df.dropna(subset=["Cpk"]) if "Cpk" in grp_df.columns else pd.DataFrame()
            gw1, gw2, gw3 = st.columns(3)
            gw1.metric("Grup Sayısı", len(grp_df))
            if len(valid_grp):
                gw2.metric("En Düşük Cpk", f"{valid_grp['Cpk'].min():.3f}")
                gw3.metric("En Yüksek Cpk", f"{valid_grp['Cpk'].max():.3f}")
            else:
                gw2.metric("En Düşük Cpk", "—")
                gw3.metric("En Yüksek Cpk", "—")

            st.dataframe(grp_df, use_container_width=True, height=320)

            if len(valid_grp):
                fig_grp = px.bar(
                    valid_grp.sort_values("Cpk"),
                    x="Grup",
                    y="Cpk",
                    color="Cpk",
                    color_continuous_scale=["#fee2e2", "#fef9c3", "#dcfce7", "#bbf7d0"],
                    title=f"{grp_title} — {sp}",
                    template="plotly_white",
                )
                fig_grp.add_hline(y=1.67, line_dash="dash", line_color=C["green"], annotation_text=" 1.67")
                fig_grp.add_hline(y=1.33, line_dash="dash", line_color="#22c55e", annotation_text=" 1.33")
                fig_grp.add_hline(y=1.00, line_dash="dash", line_color=C["amber"], annotation_text=" 1.00")
                fig_grp.update_layout(height=360, coloraxis_showscale=False, font=dict(size=12))
                st.plotly_chart(fig_grp, use_container_width=True)

    st.markdown('<div class="sec">📊 Dağılım Grafikleri</div>', unsafe_allow_html=True)
    th, tq, tp, tw = st.tabs(["📊 Histogram","🔵 Q-Q","📦 Prefix Bazlı Cpk","📅 Haftalık Cpk"])

    with th:
        st.plotly_chart(fig_histogram(data2, m2["mean"], m2["sigma_w"], u2, l2,
                                       f"Dağılım Histogramı — {sp}"), use_container_width=True)
    with tq:
        st.plotly_chart(fig_qq(data2, f"Normal Q-Q Grafiği — {sp}"), use_container_width=True)

    with tp:
        if "_Prefix" in df.columns and df["_Prefix"].nunique() > 1:
            p_rows = []
            for pfx, gdf in df.groupby("_Prefix"):
                d_p = pd.to_numeric(gdf[col2], errors="coerce").dropna()
                if len(d_p) < 2: continue
                tr2   = get_tol(pfx, st.session_state["tol_tbl"])
                up, lp = tol_limits(tr2, sp) if tr2 else (u2, l2)
                mt2   = spc_metrics(d_p, up, lp)
                if mt2 is None: continue
                iv3, il3, _, _ = cpk_level(mt2["cpk"])
                p_rows.append({"Prefix":pfx,"n":mt2["n"],
                               "Ort.":round(mt2["mean"],4),"σ":round(mt2["sigma_w"],4),
                               "Cpk":round(mt2["cpk"],3) if has_value(mt2["cpk"]) else None,
                               "Ctrl Dışı":mt2["out_ctrl"],
                               "Durum":f"{iv3} {il3}"})
            if p_rows:
                p_df = pd.DataFrame(p_rows)
                st.dataframe(p_df, use_container_width=True, height=280)
                valid_p = p_df.dropna(subset=["Cpk"])
                if len(valid_p):
                    fig_cb = px.bar(valid_p, x="Prefix", y="Cpk", color="Cpk",
                                    color_continuous_scale=["#fee2e2","#fef9c3","#dcfce7","#bbf7d0"],
                                    title=f"{sp} — Ürün Prefix Bazlı Cpk",
                                    template="plotly_white")
                    fig_cb.add_hline(y=1.67, line_dash="dash", line_color=C["green"],
                                      annotation_text=" Mükemmel 1.67", annotation_font_size=11)
                    fig_cb.add_hline(y=1.33, line_dash="dash", line_color="#22c55e",
                                      annotation_text=" İyi 1.33", annotation_font_size=11)
                    fig_cb.add_hline(y=1.00, line_dash="dash", line_color=C["amber"],
                                      annotation_text=" Min 1.00", annotation_font_size=11)
                    fig_cb.update_layout(height=370, coloraxis_showscale=False, font=dict(size=12))
                    st.plotly_chart(fig_cb, use_container_width=True)
        else:
            st.info("Birden fazla ürün prefix grubu seçilmelidir.")

    with tw:
        if "_Hafta" in df.columns and has_value(u2) and has_value(l2):
            hf_rows = []
            for hw, gdf in df.groupby("_Hafta"):
                d_h = pd.to_numeric(gdf[col2], errors="coerce").dropna()
                if len(d_h) < 2: continue
                mt_h = spc_metrics(d_h, u2, l2)
                if mt_h is None: continue
                iv_h, il_h, _, _ = cpk_level(mt_h["cpk"])
                hf_rows.append({"Hafta":f"Hafta {int(hw)}","n":mt_h["n"],
                                "Ort.":round(mt_h["mean"],4),
                                "Cpk":round(mt_h["cpk"],3) if has_value(mt_h["cpk"]) else None,
                                "Ctrl Dışı":mt_h["out_ctrl"],
                                "Durum":f"{iv_h} {il_h}"})
            if hf_rows:
                hf_df2 = pd.DataFrame(hf_rows)
                hc1, hc2 = st.columns([1, 2])
                with hc1:
                    st.dataframe(hf_df2, use_container_width=True, height=280)
                with hc2:
                    valid_hf = hf_df2.dropna(subset=["Cpk"])
                    if len(valid_hf):
                        fig_hfc = go.Figure()
                        fig_hfc.add_trace(go.Scatter(
                            x=valid_hf["Hafta"], y=valid_hf["Cpk"],
                            mode="lines+markers+text",
                            line=dict(color=C["blue"],width=2.5),
                            marker=dict(size=12),
                            text=[f"{v:.2f}" for v in valid_hf["Cpk"]],
                            textposition="top center",
                        ))
                        for y, col3, lbl3 in [
                            (1.67, C["green"],  "Mükemmel 1.67"),
                            (1.33, "#22c55e",   "İyi 1.33"),
                            (1.00, C["amber"],  "Min 1.00"),
                        ]:
                            fig_hfc.add_hline(y=y, line_color=col3, line_dash="dash",
                                              annotation_text=f" {lbl3}", annotation_font_size=11)
                        fig_hfc.add_hrect(y0=1.67,y1=3,   fillcolor="rgba(22,163,74,.08)",line_width=0)
                        fig_hfc.add_hrect(y0=1.33,y1=1.67,fillcolor="rgba(34,197,94,.08)",line_width=0)
                        fig_hfc.add_hrect(y0=1.00,y1=1.33,fillcolor="rgba(217,119,6,.08)",line_width=0)
                        fig_hfc.add_hrect(y0=0,  y1=1.00, fillcolor="rgba(220,38,38,.08)",line_width=0)
                        fig_hfc.update_layout(
                            title=f"Haftalık Cpk Trendi — {sp}", height=300,
                            template="plotly_white", font=dict(size=12),
                            yaxis=dict(range=[0, max(2.5, valid_hf["Cpk"].max()*1.2)]),
                        )
                        st.plotly_chart(fig_hfc, use_container_width=True)
        else:
            st.markdown('<div class="box-warn">⚠️ Haftalık Cpk için USL ve LSL gereklidir.</div>',
                        unsafe_allow_html=True)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 4 — RED / RET ANALİZİ
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
elif page == "🚨 Red / Ret Analizi":
    st.markdown('<p class="pg-title">🚨 Red / Ret Analizi</p>', unsafe_allow_html=True)

    if "Durum" not in df_raw.columns:
        st.info("Veri setinde 'Durum' sütunu bulunamadı."); st.stop()

    red_df  = df_raw[df_raw["Durum"]=="Red"].copy()
    kab_df  = df_raw[df_raw["Durum"]=="Kabul"].copy()
    bar_df  = df_raw[df_raw["Durum"]=="Barkodlandı"].copy()
    total   = len(df_raw)

    r1,r2,r3,r4,r5 = st.columns(5)
    for col_w, lbl, val, sub, cls in [
        (r1,"Toplam Bobin",    str(total),           "—",""),
        (r2,"Barkodlandı",     str(len(bar_df)),      f"{len(bar_df)/total*100:.1f}%","ok"),
        (r3,"Kabul",           str(len(kab_df)),      f"{len(kab_df)/total*100:.1f}%","warn"),
        (r4,"Red",             str(len(red_df)),      f"{len(red_df)/total*100:.2f}%","bad" if len(red_df)>0 else "ok"),
        (r5,"Red / (Red+Kab)", f"{len(red_df)/(len(red_df)+len(kab_df))*100:.2f}%"
                               if len(red_df)+len(kab_df)>0 else "—",
                               "oran","bad" if len(red_df)>0 else "ok"),
    ]:
        col_w.markdown(
            f'<div class="kpi {cls}"><div class="kpi-lbl">{lbl}</div>'
            f'<div class="kpi-val">{val}</div><div class="kpi-sub">{sub}</div></div>',
            unsafe_allow_html=True)

    if len(red_df) == 0:
        st.markdown('<div class="box-ok">✅ Seçili veri setinde red kayıt bulunmuyor.</div>',
                    unsafe_allow_html=True); st.stop()

    st.markdown('<div class="sec">📊 Red Dağılımı</div>', unsafe_allow_html=True)
    ra, rb, rc = st.columns(3)

    with ra:
        r_mak = red_df["Makine"].value_counts().reset_index()
        r_mak.columns = ["Makine","Red"]
        fig_rm = px.bar(r_mak, x="Makine", y="Red", color="Red",
                         title="Makine Bazlı Red Sayısı",
                         color_continuous_scale=["#fef9c3","#ef4444"],
                         template="plotly_white", text="Red")
        fig_rm.update_traces(textposition="outside")
        fig_rm.update_layout(height=320, coloraxis_showscale=False, showlegend=False, font=dict(size=12))
        st.plotly_chart(fig_rm, use_container_width=True)

    with rb:
        if "_Prefix" in red_df.columns:
            r_pfx = red_df["_Prefix"].value_counts().head(8).reset_index()
            r_pfx.columns = ["Prefix","Red"]
            fig_rp = px.bar(r_pfx, x="Prefix", y="Red", color="Red",
                             title="Top-8 Prefix — Red Sayısı",
                             color_continuous_scale=["#fef9c3","#ef4444"],
                             template="plotly_white", text="Red")
            fig_rp.update_traces(textposition="outside")
            fig_rp.update_layout(height=320, coloraxis_showscale=False, showlegend=False, font=dict(size=12))
            st.plotly_chart(fig_rp, use_container_width=True)

    with rc:
        if "_HaftaLbl" in red_df.columns:
            r_hf  = red_df["_HaftaLbl"].value_counts().reset_index()
            r_hf.columns = ["Hafta","Red"]
            tot_hf = df_raw.groupby("_HaftaLbl").size().reset_index(name="Toplam")
            tot_hf.columns = ["Hafta", "Toplam"]
            r_hf   = r_hf.merge(tot_hf, on="Hafta", how="left")
            r_hf["Toplam"] = pd.to_numeric(r_hf["Toplam"], errors="coerce")
            r_hf["Red%"] = (r_hf["Red"] / r_hf["Toplam"].replace(0, np.nan) * 100).round(2).fillna(0)
            fig_rhf = go.Figure(go.Bar(
                x=r_hf["Hafta"], y=r_hf["Red%"],
                marker_color=C["red"],
                text=[f"{v:.2f}%" for v in r_hf["Red%"]],
                textposition="outside",
            ))
            fig_rhf.update_layout(title="Haftalık Red Oranı (%)", height=320,
                                   template="plotly_white", yaxis_title="%", font=dict(size=12))
            st.plotly_chart(fig_rhf, use_container_width=True)

    # Red vs Normal box
    st.markdown('<div class="sec">🔬 Red vs Normal — Parametre Karşılaştırması</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="box-info">Red bobinlerin kalite parametrelerini Barkodlandı/Kabul grubuyla '
        'karşılaştırır. Belirgin sapma olan parametre ret nedenine işaret eder.</div>',
        unsafe_allow_html=True)

    normal_df = df_raw[df_raw["Durum"].isin(["Barkodlandı","Kabul"])].copy()
    cmp_cols  = st.multiselect("Karşılaştırılacak Parametreler",
                                list(PARAMS.keys()), default=list(PARAMS.keys())[:4],
                                key="cmp_cols")
    if cmp_cols:
        n_box = len(cmp_cols)
        cols_box = st.columns(min(n_box, 2))
        for i, pname in enumerate(cmp_cols):
            col_n = PARAMS[pname]["col"]
            if col_n not in df_raw.columns: continue
            cmp_data = pd.concat([red_df[["Durum",col_n]],
                                   normal_df[["Durum",col_n]]], ignore_index=True)
            cmp_data[col_n] = pd.to_numeric(cmp_data[col_n], errors="coerce")
            fig_cmp = px.box(cmp_data.dropna(subset=[col_n]),
                              x="Durum", y=col_n, color="Durum",
                              color_discrete_map={"Barkodlandı":C["blue"],
                                                   "Kabul":C["green"],"Red":C["red"]},
                              title=f"{pname} — Red vs Normal",
                              template="plotly_white", points="outliers")
            fig_cmp.update_layout(height=340, showlegend=False, font=dict(size=12))
            cols_box[i%2].plotly_chart(fig_cmp, use_container_width=True)

    # Red kayıt tablosu
    st.markdown('<div class="sec">📋 Red Kayıt Detayları</div>', unsafe_allow_html=True)
    show_cols = [c for c in ["Barkod","Üretim Tarihi","Ürün Kodu","Makine",
                              "Uzunluk(m)","_Rewinder","_Hafta"] if c in red_df.columns]
    num_params = [pcfg["col"] for pcfg in PARAMS.values() if pcfg["col"] in red_df.columns]
    st.dataframe(
        red_df[show_cols+num_params].rename(columns={"_Rewinder":"Rewinder","_Hafta":"Hafta"}),
        use_container_width=True, height=380)
    red_csv = red_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button("📥 Red Kayıtları İndir (CSV)", data=red_csv,
                       file_name="red_kayitlar.csv", mime="text/csv")

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 5 — GELİöMİö ANALİZ
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
elif page == "📊 Gelişmiş Analiz":
    st.markdown('<p class="pg-title">📊 Gelişmiş Analiz</p>', unsafe_allow_html=True)
    t_par,t_grp,t_corr,t_all,t_mak = st.tabs([
        "📉 Pareto","📦 Grup Karşılaştırma",
        "🔗 Korelasyon","📋 Tüm Parametreler","🏭 Makine SPC Özeti",
    ])

    with t_par:
        st.markdown(
            '<div class="box-info"><b>Pareto Analizi:</b> Hangi grup (makine/prefix/rewinder) '
            'en fazla kontrol dışı nokta üretiyor? %80 sorunu bul ve oraya odaklan (80/20 kuralı).</div>',
            unsafe_allow_html=True)
        p_p = st.selectbox("Parametre", list(PARAMS.keys()), key="par_p2")
        p_g = st.selectbox("Gruplama", ["Makine","_Rewinder","_Prefix"], key="par_g2",
                            format_func=lambda x: x.replace("_",""))
        c_p = PARAMS[p_p]["col"]
        if c_p in df.columns and p_g in df.columns:
            d_all = pd.to_numeric(df[c_p], errors="coerce").dropna()
            if len(d_all) >= 2:
                m_all = spc_metrics(d_all)
                if m_all is None: continue
                fp = fig_pareto(df, c_p, p_g, m_all["ucl"], m_all["lcl"],
                                 title=f"Pareto — {p_p} ({p_g.replace('_','')} bazlı)")
                if fp: st.plotly_chart(fp, use_container_width=True)

    with t_grp:
        st.markdown(
            '<div class="box-info"><b>Grup Karşılaştırma:</b> Farklı makineler/prefixler arasında '
            'parametre dağılımını karşılaştırır. İstatistiksel tablo aşağıda gösterilir.</div>',
            unsafe_allow_html=True)
        g_p  = st.selectbox("Parametre", list(PARAMS.keys()), key="grp_p2")
        g_by = st.selectbox("Gruplama", ["Makine","_Rewinder","_Prefix","_HaftaLbl"],
                             key="grp_by2",
                             format_func=lambda x: x.replace("_",""))
        gc1, gc2 = st.columns(2)
        g_usl = gc1.number_input("USL (opsiyonel)", value=None, format="%.4f", key="g_usl")
        g_lsl = gc2.number_input("LSL (opsiyonel)", value=None, format="%.4f", key="g_lsl")
        c_g   = PARAMS[g_p]["col"]
        if c_g in df.columns and g_by in df.columns:
            fig_bg = px.box(df.dropna(subset=[c_g]), x=g_by, y=c_g, color=g_by,
                             points="outliers", template="plotly_white",
                             color_discrete_sequence=px.colors.qualitative.Set2,
                             title=f"{g_p} — {g_by.replace('_','')} Karşılaştırması")
            if has_value(g_usl):
                fig_bg.add_hline(y=g_usl, line_color=C["amber"], line_dash="dash",
                                  annotation_text=f" USL={g_usl}", annotation_font_size=11)
            if has_value(g_lsl):
                fig_bg.add_hline(y=g_lsl, line_color=C["amber"], line_dash="dash",
                                  annotation_text=f" LSL={g_lsl}", annotation_font_size=11)
            fig_bg.update_layout(height=430, showlegend=False, font=dict(size=12))
            st.plotly_chart(fig_bg, use_container_width=True)
            gs = (df.dropna(subset=[c_g]).groupby(g_by)[c_g]
                  .agg(["count","mean","std","min","max"]).round(4)
                  .rename(columns={"count":"n","mean":"Ort.","std":"Std","min":"Min","max":"Max"}))
            st.dataframe(gs, use_container_width=True)

            # ANOVA testi
            groups = [grp[c_g].dropna().values for _, grp in df.groupby(g_by) if len(grp[c_g].dropna()) >= 2]
            if len(groups) >= 2:
                try:
                    f_stat, anova_p = stats.f_oneway(*groups)
                    if not has_value(anova_p):
                        st.markdown(
                            '<div class="box-warn">⚠️ <b>Tek Yönlü ANOVA:</b> p değeri hesaplanamadı '
                            '(gruplardan biri sabit olabilir).</div>',
                            unsafe_allow_html=True)
                    elif anova_p < 0.001:
                        st.markdown(
                            f'<div class="box-bad">⚡ <b>Tek Yönlü ANOVA:</b> F={f_stat:.2f}, '
                            f'p={anova_p:.4f} — Gruplar arasında istatistiksel olarak '
                            f'<b>anlamlı fark var</b> (α=0.05)</div>', unsafe_allow_html=True)
                    elif anova_p < 0.05:
                        st.markdown(
                            f'<div class="box-warn">⚠️ <b>Tek Yönlü ANOVA:</b> F={f_stat:.2f}, '
                            f'p={anova_p:.4f} — Gruplar arasında anlamlı fark var (α=0.05)</div>',
                            unsafe_allow_html=True)
                    else:
                        st.markdown(
                            f'<div class="box-ok">✅ <b>Tek Yönlü ANOVA:</b> F={f_stat:.2f}, '
                            f'p={anova_p:.4f} — Gruplar arasında anlamlı fark yok (α=0.05)</div>',
                            unsafe_allow_html=True)
                except: pass

    with t_corr:
        num_cols2 = [p["col"] for p in PARAMS.values() if p["col"] in df.columns]
        corr_df   = df[num_cols2].apply(pd.to_numeric, errors="coerce").corr().round(3)
        short2    = {p["col"]:n for n,p in PARAMS.items()}
        corr_df.index   = [short2.get(c,c) for c in corr_df.index]
        corr_df.columns = corr_df.index
        fig_cor = px.imshow(corr_df, text_auto=".2f",
                             color_continuous_scale="RdBu_r",
                             zmin=-1, zmax=1,
                             title="Kalite Parametreleri Korelasyon Matrisi",
                             template="plotly_white")
        fig_cor.update_layout(height=540, font=dict(size=13))
        fig_cor.update_traces(textfont_size=13)
        st.plotly_chart(fig_cor, use_container_width=True)
        st.markdown(
            '<div class="box-info">|r| > 0.7: Güçlü ilişki &nbsp;|&nbsp; '
            '|r| 0.4-0.7: Orta ilişki &nbsp;|&nbsp; '
            '|r| < 0.4: Zayıf ilişki<br>'
            'Kırmızı: Pozitif korelasyon &nbsp;|&nbsp; Mavi: Negatif korelasyon</div>',
            unsafe_allow_html=True)

    with t_all:
        s_rows = []
        for pn, pc in PARAMS.items():
            c = pc["col"]
            if c not in df.columns: continue
            d = pd.to_numeric(df[c], errors="coerce").dropna()
            if len(d) < 2: continue
            mt = spc_metrics(d)
            if mt is None: continue
            viols, _ = nelson_rules(d, mt["mean"], mt["sigma_w"])
            n_viols = sum(len(v["pts"]) for v in viols)
            s_rows.append({
                "Parametre":f'{pc["icon"]} {pn}', "Birim":pc["unit"], "n":mt["n"],
                "Ortalama":round(mt["mean"],4),"σ(W)":round(mt["sigma_w"],4),
                "UCL":round(mt["ucl"],4),"LCL":round(mt["lcl"],4),
                "Min":round(mt["min"],4),"Max":round(mt["max"],4),
                "Ctrl Dışı":mt["out_ctrl"],"Nelson İhlali":n_viols,
                "Çarpıklık":round(mt["skew"],3),
            })
        if s_rows:
            sdf = pd.DataFrame(s_rows).set_index("Parametre")
            def highlight_bad(val):
                if isinstance(val,(int,float,np.integer)) and val > 0:
                    return "background-color:#fee2e2;color:#991b1b;font-weight:bold"
                return ""
            styled = sdf.style.applymap(highlight_bad, subset=["Ctrl Dışı","Nelson İhlali"])
            st.dataframe(styled, use_container_width=True, height=400)

    with t_mak:
        st.markdown('<div class="box-info">Her makine için tüm parametrelerin SPC özeti. '
                    'Kırmızı: Kontrol dışı var | Yeşil: Tümü kontrol içi</div>',
                    unsafe_allow_html=True)
        if "Makine" not in df.columns:
            st.info("Makine sütunu bulunamadı."); st.stop()
        mak_spc_rows = []
        for mak, mdf in df.groupby("Makine"):
            row = {"Makine": mak, "n": len(mdf)}
            for pn, pc in PARAMS.items():
                c = pc["col"]
                if c not in mdf.columns: continue
                d = pd.to_numeric(mdf[c], errors="coerce").dropna()
                if len(d) < 2:
                    row[f"{pn} Ctrl Dışı"] = "—"
                    continue
                mt = spc_metrics(d)
                row[f"{pn} Ctrl Dışı"] = mt["out_ctrl"] if mt else "—"
            mak_spc_rows.append(row)
        if mak_spc_rows:
            mak_spc_df = pd.DataFrame(mak_spc_rows).set_index("Makine")
            def highlight_mak(val):
                if isinstance(val, (int, np.integer)) and val > 0:
                    return "background-color:#fee2e2;color:#991b1b;font-weight:bold"
                if isinstance(val, (int, np.integer)) and val == 0:
                    return "background-color:#f0fdf4;color:#166534;"
                return ""
            styled_mak = mak_spc_df.style.applymap(
                highlight_mak,
                subset=[c for c in mak_spc_df.columns if "Ctrl Dışı" in c]
            )
            st.dataframe(styled_mak, use_container_width=True, height=420)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 6 — PHASE I → II
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# 
#  SAYFA 8 — MSA
# 
elif page == "🧪 MSA (Gage R&R)":
    st.markdown('<p class="pg-title">🧪 MSA — Gage R&R, Bias, Linearity, Stability</p>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="box-info"><b>Beklenen minimum kolonlar:</b> Parça, Operatör, ölçüm. '
        'İsteğe bağlı olarak Referans (linearity/bias) ve Zaman (stability) kolonları seçebilirsiniz.</div>',
        unsafe_allow_html=True)

    msa_file = st.file_uploader("MSA Veri Dosyası (.xlsx/.xls/.csv)", type=["xlsx", "xls", "csv"], key="msa_file")
    if msa_file:
        try:
            if msa_file.name.lower().endswith(".csv"):
                msa_df = pd.read_csv(msa_file)
            else:
                try:
                    msa_df = pd.read_excel(msa_file, engine="openpyxl")
                except Exception:
                    msa_df = pd.read_excel(msa_file, engine="xlrd")
        except Exception as e:
            st.error(f"MSA dosyası okunamadı: {e}")
            st.stop()
    else:
        msa_df = df.copy()
        st.info("Ayrı MSA dosyası yüklenmedi. Filtrelenmiş ana veri seti kullanılacak.")

    if len(msa_df) < 6:
        st.warning("MSA analizi için veri yetersiz.")
        st.stop()

    all_cols = list(dict.fromkeys(msa_df.columns.tolist()))
    num_cols, cat_cols = [], []
    for c in all_cols:
        s = _msa_get_series(msa_df, c)
        if pd.to_numeric(s, errors="coerce").notna().sum() >= 2:
            num_cols.append(c)
        if s.nunique(dropna=True) >= 2:
            cat_cols.append(c)
    if not num_cols or len(cat_cols) < 2:
        st.warning("MSA için en az 2 kategorik (Parça/Operatör) ve 1 sayısal (ölçüm) kolon gerekli.")
        st.stop()

    m1, m2, m3 = st.columns(3)
    part_col = m1.selectbox("Parça Kolonu", cat_cols, key="msa_part")
    op_col = m2.selectbox("Operatör Kolonu", [c for c in cat_cols if c != part_col] or cat_cols, key="msa_op")
    val_opts = [c for c in num_cols if c not in {part_col, op_col}]
    val_col = m3.selectbox("Ölçüm Kolonu", val_opts or num_cols, key="msa_val")
    if val_col in {part_col, op_col}:
        st.warning("Ölçüm kolonu, Parça ve Operatör kolonlarından farklı olmalıdır.")
        st.stop()

    res, err = compute_gage_rr_anova(msa_df, part_col, op_col, val_col)
    if err:
        st.warning(err)
    else:
        msg, cls = grr_comment(res["pct_grr"])
        st.markdown(f'<div class="box-{"ok" if cls=="ok" else "warn" if cls=="warn" else "bad"}>{msg}</div>',
                    unsafe_allow_html=True)

        k1, k2, k3, k4, k5 = st.columns(5)
        kpis = [
            ("GRR%", f"{res['pct_grr']:.2f}", "bad" if res["pct_grr"] > 30 else "warn" if res["pct_grr"] > 10 else "ok"),
            ("EV%", f"{res['pct_ev']:.2f}", ""),
            ("AV%", f"{res['pct_av']:.2f}", ""),
            ("PV%", f"{res['pct_pv']:.2f}", ""),
            ("ndc", f"{res['ndc']:.2f}" if np.isfinite(res["ndc"]) else "", "ok" if res["ndc"] >= 5 else "warn"),
        ]
        for col_w, lbl, val, cls2 in kpis:
            col_w.markdown(
                f'<div class="kpi {cls2}"><div class="kpi-lbl">{lbl}</div><div class="kpi-val">{val}</div></div>',
                unsafe_allow_html=True
            )

        comp_df = pd.DataFrame({
            "Bileşen": ["Tekrarlanabilirlik (EV)", "Yeniden öretilebilirlik (AV)", "Part-to-Part (PV)", "Toplam"],
            "Varyans": [res["var_repeat"], res["var_op"] + res["var_po"], res["var_part"], res["sd_total"] ** 2],
            "StdSapma": [res["sd_repeat"], res["sd_repro"], res["sd_part"], res["sd_total"]],
            "%Katkı": [res["pct_ev"], res["pct_av"], res["pct_pv"], 100.0],
        })
        st.dataframe(comp_df, use_container_width=True, height=230)

    st.markdown('<div class="sec">Bias & Linearity</div>', unsafe_allow_html=True)
    b1, b2 = st.columns([1, 1])
    ref_val = b1.number_input("Referans Değer (Bias testi için)", value=None, format="%.4f", key="msa_ref")
    ref_opts = ["(Yok)"] + num_cols
    ref_col = b2.selectbox("Referans Kolonu (Linearity)", ref_opts, key="msa_ref_col")

    val_series = pd.to_numeric(_msa_get_series(msa_df, val_col), errors="coerce")
    if has_value(ref_val):
        bias = val_series - float(ref_val)
        bias = bias.dropna()
        if len(bias) >= 2:
            t_stat, p_val = stats.ttest_1samp(bias, popmean=0.0)
            st.markdown(
                f'<div class="box-info"><b>Bias:</b> {bias.mean():+.4f} | '
                f't={t_stat:.3f}, p={p_val:.4f}</div>',
                unsafe_allow_html=True
            )

    if ref_col != "(Yok)":
        lin_df = pd.DataFrame({
            val_col: pd.to_numeric(_msa_get_series(msa_df, val_col), errors="coerce"),
            ref_col: pd.to_numeric(_msa_get_series(msa_df, ref_col), errors="coerce"),
        }).dropna()
        if len(lin_df) >= 3:
            bias_v = lin_df[val_col] - lin_df[ref_col]
            slope, intercept, r, p, _ = stats.linregress(lin_df[ref_col], bias_v)
            st.markdown(
                f'<div class="box-info"><b>Linearity:</b> slope={slope:+.5f}, R²={r**2:.3f}, p={p:.4f}</div>',
                unsafe_allow_html=True
            )
            fig_lin = go.Figure()
            fig_lin.add_trace(go.Scatter(
                x=lin_df[ref_col], y=bias_v, mode="markers", name="Bias",
                marker=dict(color=C["blue"], size=7),
                hovertemplate="Ref=%{x:.4f}<br>Bias=%{y:.4f}<extra></extra>"
            ))
            fig_lin.add_trace(go.Scatter(
                x=lin_df[ref_col],
                y=intercept + slope * lin_df[ref_col],
                mode="lines",
                name="Linearity Fit",
                line=dict(color=C["red"], width=2),
            ))
            style_dist_chart(fig_lin, x_title="Referans", y_title="Bias", height=330)
            st.plotly_chart(fig_lin, use_container_width=True)

    st.markdown('<div class="sec">Stability</div>', unsafe_allow_html=True)
    time_candidates = [c for c in all_cols if c != val_col]
    t_col = st.selectbox("Zaman Kolonu (opsiyonel)", ["(Yok)"] + time_candidates, key="msa_time")
    if t_col != "(Yok)":
        fig_stab = fig_stability_chart(msa_df, val_col, t_col)
        if fig_stab:
            st.plotly_chart(fig_stab, use_container_width=True)
        else:
            st.info("Stability grafiği için uygun zaman/ölçüm verisi bulunamadı.")
elif page == "🔒 Phase I → II":
    st.markdown('<p class="pg-title">🔒 Phase I → II — Dondurulmuş Limitler</p>',
                unsafe_allow_html=True)
    st.markdown("""
    <div class="box-info">
    <b>Phase I:</b> Geçmiş veriden UCL/LCL/X̄ hesaplanır ve <em>dondurulur</em>.<br>
    <b>Phase II:</b> Yeni veriler bu <em>sabit</em> referans limitlere karşı izlenir.<br>
    Proses kayması ve kontrol dışı durumlar gerçek zamanlı görünür hale gelir.
    </div>""", unsafe_allow_html=True)

    ph_p   = st.selectbox("Parametre", list(PARAMS.keys()), key="ph_p2")
    col_ph = PARAMS[ph_p]["col"]
    if col_ph not in df.columns: st.error("Sütun bulunamadı."); st.stop()
    data_ph = pd.to_numeric(df[col_ph], errors="coerce").dropna()
    x_ph    = x_full.loc[data_ph.index] if hasattr(x_full, "loc") else x_full
    if len(data_ph) < 10: st.warning("En az 10 ölçüm gerekli."); st.stop()

    ph1_pct = st.slider("Phase I — veri yüzdesi (%)", 20, 80, 50, 5,
                         help="Seçilen yüzde Phase I'i oluşturur, kalan Phase II'dir")
    ph1_end = max(5, int(len(data_ph) * ph1_pct / 100))
    st.info(f"📌 Phase I: **{ph1_end}** ölçüm  |  Phase II: **{len(data_ph)-ph1_end}** ölçüm")

    pc1, pc2 = st.columns(2)
    ph_usl = pc1.number_input("USL (opsiyonel)", value=None, format="%.4f", key="ph_u2")
    ph_lsl = pc2.number_input("LSL (opsiyonel)", value=None, format="%.4f", key="ph_l2")

    m_ph1 = spc_metrics(data_ph.iloc[:ph1_end], ph_usl, ph_lsl)
    if m_ph1 is None: st.warning("Phase I verisi yetersiz."); st.stop()

    cb1, cb2 = st.columns([1, 3])
    with cb1:
        if st.button("🔒 Limitleri Dondur", type="primary"):
            st.session_state["frozen"][ph_p] = {
                "mean":m_ph1["mean"],"ucl":m_ph1["ucl"],
                "lcl":m_ph1["lcl"],"sigma_w":m_ph1["sigma_w"],
                "usl":ph_usl,"lsl":ph_lsl,"ph1_end":ph1_end,
            }
            st.success(f"✅ {ph_p} Phase I limitleri donduruldu!")
            st.rerun()

    fz = st.session_state["frozen"].get(ph_p)
    with cb2:
        if fz:
            st.markdown(
                f'<span class="ph1">PHASE I</span> &nbsp;'
                f'X̄={fz["mean"]:.4f} &nbsp;UCL={fz["ucl"]:.4f} &nbsp;LCL={fz["lcl"]:.4f}'
                f'&nbsp;&nbsp;<span class="ph2">⚡ PHASE II AKTİF</span>',
                unsafe_allow_html=True)
        else:
            st.markdown('<span class="ph1">PHASE I</span> &nbsp; Henüz dondurulmadı.',
                        unsafe_allow_html=True)

    # Phase I KPI satırı
    k1p,k2p,k3p,k4p,k5p = st.columns(5)
    for col_w, lbl, val in [
        (k1p,"Ort.(Ph1)", f(m_ph1["mean"])),
        (k2p,"UCL(Ph1)",  f(m_ph1["ucl"])),
        (k3p,"LCL(Ph1)",  f(m_ph1["lcl"])),
        (k4p,"σ(Ph1)",    f(m_ph1["sigma_w"])),
        (k5p,"Cpk(Ph1)",  f(m_ph1["cpk"],3) if has_value(m_ph1["cpk"]) else "—"),
    ]:
        col_w.markdown(
            f'<div class="kpi"><div class="kpi-lbl">{lbl}</div>'
            f'<div class="kpi-val">{val}</div></div>', unsafe_allow_html=True)

    if fz:
        st.plotly_chart(fig_phase2(data_ph, x_ph, ph1_end, fz, ph_usl, ph_lsl,
                                    f"Phase I → II — {ph_p}"), use_container_width=True)
        d_ph2 = data_ph.iloc[ph1_end:]
        if len(d_ph2) >= 2:
            m_ph2 = spc_metrics(d_ph2, ph_usl, ph_lsl)
            if m_ph2:
                delta = m_ph2["mean"] - fz["mean"]
                out2  = int(((d_ph2 > fz["ucl"]) | (d_ph2 < fz["lcl"])).sum())
                # Welch t-test
                try:
                    _, ph2_p = stats.ttest_ind(data_ph.iloc[:ph1_end], d_ph2, equal_var=False)
                    if has_value(ph2_p):
                        ph2_p = float(ph2_p)
                        shift_sig = ph2_p < 0.05
                    else:
                        ph2_p, shift_sig = None, False
                except:
                    ph2_p, shift_sig = None, False

                st.markdown('<div class="sec">📊 Phase II Özeti</div>', unsafe_allow_html=True)
                p1,p2,p3,p4,p5,p6 = st.columns(6)
                for col_w, lbl, val, cls in [
                    (p1,"Ort.(Ph2)",  f(m_ph2["mean"]),  ""),
                    (p2,"Δ Ortalama", f"{delta:+.4f}",   "bad" if abs(delta)>fz["sigma_w"] else "ok"),
                    (p3,"Ctrl Dışı",  str(out2),          "bad" if out2 else "ok"),
                    (p4,"σ(Ph2)",     f(m_ph2["sigma_w"]),""),
                    (p5,"Cpk(Ph2)",   f(m_ph2["cpk"],3) if has_value(m_ph2["cpk"]) else "—",""),
                    (p6,"Welch p",    f"{ph2_p:.4f}" if has_value(ph2_p) else "—",
                     "bad" if shift_sig else "ok"),
                ]:
                    col_w.markdown(
                        f'<div class="kpi {cls}"><div class="kpi-lbl">{lbl}</div>'
                        f'<div class="kpi-val">{val}</div></div>', unsafe_allow_html=True)

                if abs(delta) > fz["sigma_w"]:
                    st.markdown(
                        f'<div class="box-bad">⚡ <b>Ortalama Kayması Tespit Edildi:</b> '
                        f'Ph1={fz["mean"]:.4f} → Ph2={m_ph2["mean"]:.4f} '
                        f'(Δ={delta:+.4f} = {delta/fz["sigma_w"]:+.2f}σ)</div>',
                        unsafe_allow_html=True)
                if shift_sig:
                    st.markdown(
                        f'<div class="box-bad">📊 <b>Welch t-testi:</b> p={ph2_p:.4f} — '
                        f'Phase I ve II ortalamaları istatistiksel olarak anlamlı farklı (α=0.05)</div>',
                        unsafe_allow_html=True)
                elif has_value(ph2_p):
                    st.markdown(
                        f'<div class="box-ok">✅ <b>Welch t-testi:</b> p={ph2_p:.4f} — '
                        f'Phase I ve II ortalamaları arasında anlamlı fark yok</div>',
                        unsafe_allow_html=True)

    if st.session_state["frozen"]:
        with st.expander("🗃️ Dondurulmuş Tüm Limitler", expanded=False):
            rows_fz = [{"Parametre":k,"X̄":round(v["mean"],4),"UCL":round(v["ucl"],4),
                         "LCL":round(v["lcl"],4),"σ":round(v["sigma_w"],4)}
                       for k,v in st.session_state["frozen"].items()]
            st.dataframe(pd.DataFrame(rows_fz).set_index("Parametre"), use_container_width=True)
            if st.button("🗑️ Tüm Frozen Limitleri Temizle"):
                st.session_state["frozen"] = {}; st.rerun()

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 7 — TOLERANS TABLOSU
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
elif page == "📋 Tolerans Tablosu":
    st.markdown('<p class="pg-title">📋 Ürün Prefix Bazlı Tolerans Tablosu</p>',
                unsafe_allow_html=True)
    st.markdown("""<div class="box-info">
    17 ürün prefix grubu için USL/LSL değerlerini içerir. Sol panelden
    <b>Ürün Prefix</b> seçtiğinizde ve limit modu <i>"Tolerans Tablosundan"</i>
    olduğunda limitler otomatik uygulanır.
    Tabloyu aşağıda düzenleyebilir, kaydedebilir veya indirebilirsiniz.
    </div>""", unsafe_allow_html=True)

    edited = st.data_editor(
        st.session_state["tol_tbl"], use_container_width=True, num_rows="dynamic",
        column_config={
            "Prefix":         st.column_config.TextColumn("Prefix", help="örn: MK-00.50"),
            "İzo_USL":        st.column_config.NumberColumn("İzo USL (mm)",    format="%.4f"),
            "İzo_LSL":        st.column_config.NumberColumn("İzo LSL (mm)",    format="%.4f"),
            "Minİzo_USL":     st.column_config.NumberColumn("MinİzoUSL (mm)",  format="%.4f"),
            "Minİzo_LSL":     st.column_config.NumberColumn("MinİzoLSL (mm)",  format="%.4f"),
            "Kopma_LSL":      st.column_config.NumberColumn("Kopma LSL",       format="%.2f"),
            "Uzama_LSL":      st.column_config.NumberColumn("Uzama LSL",       format="%.1f"),
            "Direnç_USL":     st.column_config.NumberColumn("Direnç USL",      format="%.3f"),
            "DışÇap_USL":     st.column_config.NumberColumn("DışÇapUSL (mm)",  format="%.4f"),
            "DışÇap_LSL":     st.column_config.NumberColumn("DışÇapLSL (mm)",  format="%.4f"),
            "TelÇapı_USL":    st.column_config.NumberColumn("TelÇapıUSL (mm)", format="%.4f"),
            "TelÇapı_LSL":    st.column_config.NumberColumn("TelÇapıLSL (mm)", format="%.4f"),
        }, key="tol_ed2")

    sa, sb, sc = st.columns(3)
    if sa.button("💾 Kaydet", type="primary"):
        st.session_state["tol_tbl"] = edited; st.success("✅ Kaydedildi!")
    if sb.button("🔄 Varsayılana Sıfırla"):
        st.session_state["tol_tbl"] = pd.DataFrame(DEFAULT_TOL, columns=TOL_COLS)
        st.success("🔄 Varsayılan değerlere döndürüldü."); st.rerun()

    tol_buf = BytesIO()
    st.session_state["tol_tbl"].to_excel(tol_buf, index=False, engine="openpyxl"); tol_buf.seek(0)
    sc.download_button("📥 İndir (.xlsx)", data=tol_buf,
                       file_name="tolerans_tablosu.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    if tol_row:
        st.markdown(f'<div class="box-ok">✅ <b>{sel_pfx}</b> için tolerans satırı aktif ve uygulandı.</div>',
                    unsafe_allow_html=True)
    elif sel_pfx != "Tümü":
        st.markdown(f'<div class="box-warn">⚠️ <b>{sel_pfx}</b> için tolerans bulunamadı. '
                    f'Tabloyu düzenleyerek ekleyin.</div>', unsafe_allow_html=True)

# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
# ▌ SAYFA 8 — RAPOR & EXPORT
# öööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööööö
elif page == "📄 Rapor & Export":
    st.markdown('<p class="pg-title">📄 Rapor & Export</p>', unsafe_allow_html=True)
    st.markdown(
        '<div class="box-info">Filtrelenmiş verinin tüm SPC istatistiklerini, Cp/Cpk/Pp/Ppk, '
        'Nelson kural ihlallerini, makine karşılaştırmasını ve red kayıtlarını içeren kapsamlı '
        'Excel raporu oluşturur.<br>'
        '<b>Sayfalar:</b> Ham Veri · SPC Özet · Makine Bazlı · Red Kayıtlar · Nelson İhlalleri'
        '</div>', unsafe_allow_html=True)

    all_m = {}
    nelson_results = {}
    for pn, pc in PARAMS.items():
        c = pc["col"]
        if c not in df.columns: continue
        d = pd.to_numeric(df[c], errors="coerce").dropna()
        if len(d) < 2: continue
        u = l = None
        if tol_row: u, l = tol_limits(tol_row, pn)
        mt = spc_metrics(d, u, l)
        all_m[pn] = mt
        if mt and len(d) >= 8:
            viols, _ = nelson_rules(d, mt["mean"], mt["sigma_w"])
            if viols: nelson_results[pn] = viols

    # Özet tablo
    s_rows2 = []
    for pn, m in all_m.items():
        if m is None: continue
        iv, il, _, _ = cpk_level(m.get("cpk"))
        viols = nelson_results.get(pn, [])
        n_viols = sum(len(v["pts"]) for v in viols)
        s_rows2.append({
            "Parametre":f'{PARAMS[pn]["icon"]} {pn}',
            "n":m["n"],"Ort.":round(m["mean"],4),"σ(W)":round(m["sigma_w"],4),
            "UCL":round(m["ucl"],4),"LCL":round(m["lcl"],4),
            "Ctrl Dışı":m["out_ctrl"],"Spec Dışı":m["out_spec"],
            "Cpk":round(m["cpk"],3) if has_value(m["cpk"]) else None,
            "Ppk":round(m["ppk"],3) if has_value(m["ppk"]) else None,
            "PPM":round(m["ppm"],0) if has_value(m["ppm"]) else None,
            "Nelson İhlali":n_viols,
            "Durum":f"{iv} {il}",
        })
    if s_rows2:
        st.dataframe(pd.DataFrame(s_rows2).set_index("Parametre"),
                     use_container_width=True, height=320)

    st.markdown("---")
    ts  = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    c1, c2, c3 = st.columns(3)

    xl_buf = build_excel(df, all_m, nelson_results)
    c1.download_button(
        "📥 Tam Excel Raporu (.xlsx)", data=xl_buf,
        file_name=f"SPC_Rapor_v7_{ts}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
    )

    csv_buf = df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    c2.download_button(
        "📥 Ham Veri (.csv)", data=csv_buf,
        file_name=f"ham_veri_{ts}.csv", mime="text/csv",
    )

    if st.session_state["frozen"]:
        fz_rows = [{"Parametre":k,"X̄":round(v["mean"],4),"UCL":round(v["ucl"],4),
                    "LCL":round(v["lcl"],4),"σ":round(v["sigma_w"],4)}
                   for k,v in st.session_state["frozen"].items()]
        fz_buf = BytesIO()
        pd.DataFrame(fz_rows).to_excel(fz_buf, index=False, engine="openpyxl"); fz_buf.seek(0)
        c3.download_button(
            "🔒 Phase II Limitleri (.xlsx)", data=fz_buf,
            file_name=f"phase2_limitler_{ts}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    st.markdown("---")
    st.caption(
        f"SPC Pro v7.0 | Kablo Kalite İzleme Sistemi | "
        f"Oluşturuldu: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}")

# ══════════════════════════════════════════════════════════════════════
# ▌ SAYFA 12 — KULLANIM REHBERİ
# ══════════════════════════════════════════════════════════════════════
elif page == "❓ Kullanım Rehberi":
    st.markdown('<p class="pg-title">❓ Kullanım Rehberi & Metodoloji</p>', unsafe_allow_html=True)

    st.markdown("""
<div class="box-info">
Bu rehber SPC Pro v7'nin tüm özelliklerini ve nasıl kullanılacağını açıklamaktadır.
Her bölüm için açıklamaları genişletmek üzere başlığa tıklayın.
</div>
""", unsafe_allow_html=True)

    with st.expander("🚀 Hızlı Başlangıç — 6 Adımda Kullanım", expanded=True):
        st.markdown("""
**1. Veri Yükle:** Sol panelin üstündeki *Veri Dosyası* alanından Excel/CSV yükleyin.
Gerekli sütunlar: Makine, Ürün Kodu, Barkod, Üretim Tarihi, Durum, Uzunluk(m), Rewinder,
Ort. İzolasyon, Min. İzolasyon, Kopma, Uzama, İç Çap, Dış Çap, Direnç, Tel Çapı.

**2. Tolerans Girin:** *📋 Tolerans Tablosu* sayfasına gidip ürün prefix'iniz için USL/LSL değerlerini girin.

**3. Filtrele:** Sol panelden makine, ürün, tarih veya barkod bazında filtreleme yapın.

**4. Analiz Et:** *⭐ Proses Yeterliliği* sayfasında **🧭 Sihirbaz Modu** ile hedefi seçin ve **🧮 Hesapla** butonuna basın.

**5. SPC Kontrolü:** *📉 SPC Analiz* sayfasında parametre seçin, kontrol grafiğini ve Nelson ihlallerini inceleyin.

**6. Raporla:** *📄 Rapor & Export* sayfasından tam Excel raporu indirin.
""")

    with st.expander("🔍 Filtreler — Detaylı Açıklama"):
        st.markdown("""
| Filtre | Açıklama | İpucu |
|--------|----------|-------|
| **🏭 Makine(ler)** | Birden fazla makine seçilebilir | Boş = tümü |
| **🔄 Rewinder** | Rewinder cihazına göre filtrele | Direkt = rewinder yok |
| **📌 Durum(lar)** | Kabul/Red/Barkodlandı çoklu seçim | Red kayıtlarını ayrı inceleyin |
| **📦 Ürün Prefix** | MK-00.50 gibi 9 karakterlik grup | Tolerans otomatik yüklenir |
| **🏷️ Ürün Kodu** | Prefix seçince daraltılmış liste gelir | — |
| **🔎 Barkod Ara** | Kısmi eşleşme ile arama | İzlenebilirlik için |
| **📆 Tarih Aralığı** | Üretim tarihi başlangıç-bitiş | Haftalık/aylık karşılaştırma |
| **📅 Hafta** | ISO hafta numarası | Mevsimsel analiz |
| **🗓️ Ay** | Ocak-Aralık | Aylık trend |
| **📏 Uzunluk(m)** | Bobin uzunluk aralığı slider | Kısa/uzun bobin analizi |
| **🔗 Tel Sayısı** | Belirli tel sayısına göre | Ürün tipi karşılaştırma |
| **📊 Sayısal Aralık** | İzolasyon/Kopma değer aralığı | Aykırı değer filtreleme |

**Grafik Ayarları:**
- *Maksimum Gösterilecek Nokta*: Yüksek veri yoğunluğunda grafik performansını artırır
- *Örnekleme Yöntemi*: Düzenli = eşit aralıklı, Rastgele = istatistiksel örneklem
- **Not:** İhlal noktaları örneklemeden bağımsız olarak daima gösterilir
""")

    with st.expander("🧭 Makine / Rewinder Seçimi — Hangi durumda ne yapmalıyım?"):
        st.markdown("""
| Kullanım amacı | Sol panel filtresi | Cpk hesap modu | Sonuç yorumu |
|---|---|---|---|
| Tek ürün, tek hat kontrolü | 1 makine + gerekirse 1 rewinder seç | **Tek Cpk** | Tek bir üretim grubunun yeterliliği |
| Makineler arası kıyas | Makine filtresini boş bırak veya çoklu makine seç | **Makine bazlı Cpk** | Hangi makine daha stabil/yeterli |
| Rewinder etkisi kıyas | Rewinder filtresini **Tümü** bırak | **Rewinder bazlı Cpk** | Sarım sonrası farklılık etkisi |
| En detaylı kök neden analizi | Filtreyi geniş bırak (çok makine + çok rewinder) | **Makine x Rewinder Cpk** | Hangi kombinasyon problemli |

**Kritik notlar:**
- Sol panel filtreleri tüm sayfalara aynen uygulanır.
- SPC Analiz sayfası tek seri üretir; grup kıyası için Proses Yeterliliği sayfasını kullanın.
- Grup bazlı modlarda karşılaştırma için en az 2 grup kalmalıdır.
""")

    with st.expander("📉 SPC Analiz — İstatistiksel Kavramlar"):
        st.markdown("""
**Temel İstatistikler:**
- **X̄ (Xbar):** Proses ortalaması
- **σ (Sigma):** Moving Range yöntemiyle hesaplanan proses içi standat sapma
- **UCL/LCL:** Üst/Alt Kontrol Limiti = X̄ ± 3σ (proses veriden otomatik)
- **USL/LSL:** Üst/Alt Spesifikasyon Limiti (Tolerans Tablosundan)

**Proses Yeterliliği:**
| Gösterge | Formül | Yorum |
|----------|--------|-------|
| **Cp** | (USL-LSL)/(6σ_w) | Potansiyel yeterlilik (merkezleme yok) |
| **Cpk** | min(Cpu, Cpl) | Gerçek kısa vadeli yeterlilik |
| **Pp** | (USL-LSL)/(6σ_s) | Uzun vadeli potansiyel |
| **Ppk** | min(Ppu, Ppl) | Uzun vadeli gerçek yeterlilik |

**Cpk Referans:**
- 🌟 Cpk ≥ 1.67 → Mükemmel (< 1 PPM)
- ✅ Cpk ≥ 1.33 → İyi (~63 PPM)
- ⚠️ Cpk ≥ 1.00 → Sınırda (~2,700 PPM)
- ❌ Cpk < 1.00 → Yetersiz (yüksek hata oranı)
""")

    with st.expander("🚨 Nelson Kuralları — 8 Kural Açıklaması"):
        for rnum, rinfo in NELSON_RULES.items():
            sev_icon = "🔴" if rinfo["sev"] == "high" else ("🟡" if rinfo["sev"] == "medium" else "🔵")
            st.markdown(f"""
**Kural {rnum} {sev_icon} — {rinfo['title']}**
- 📌 Açıklama: {rinfo['desc']}
- 🔬 Olası Neden: {rinfo['cause']}
---""")

    with st.expander("🧪 MSA (Gage R&R) — Ölçüm Sistemi Analizi"):
        st.markdown("""
**MSA Nedir?**
Ölçüm sisteminin ne kadar güvenilir olduğunu test eder. Gözlenen toplam değişkenlik:
Proses değişkenliği + Ölçüm sistemi değişkenliği

**Gage R&R Bileşenleri:**
- **EV (Tekrarlanabilirlik):** Aynı operatör, aynı parça, farklı zaman → ölçüm farkı
- **AV (Üretkenlik):** Farklı operatörler aynı parçayı ölçtüğünde fark
- **GRR:** Toplam ölçüm sistemi hatası (EV + AV)

**Kabul Kriterleri:**
- ✅ %GRR < 10% → Ölçüm sistemi kabul edilebilir
- ⚠️ 10% ≤ %GRR ≤ 30% → Koşullu kabul (iyileştirme önerilir)
- ❌ %GRR > 30% → Ölçüm sistemi yetersiz, kalibre edin

**NDC (Number of Distinct Categories):** 5+ olmalı. Az olursa ölçüm sistemi parçaları ayırt edemiyor.
""")

    with st.expander("🔒 Phase I → II — Proses Karşılaştırma"):
        st.markdown("""
**Phase I:** Geçmiş veriden stabil proses parametrelerini (X̄, UCL, LCL) belirler ve 'dondurur'.

**Phase II:** Yeni üretim verisi dondurulmuş limitlere karşı değerlendirilir.

**Ne Zaman Kullanılır?**
- Makine ayar değişikliği sonrası
- Hammadde lot değişikliği sonrası
- Bakım/onarım sonrası
- Vardiya karşılaştırması

**İstatistiksel Test:** Welch t-testi ile Phase I ve II ortalamaları karşılaştırılır.
p < 0.05 → anlamlı kayma var demektir.
""")

    with st.expander("📄 Excel Raporu — İçerik Açıklaması"):
        st.markdown("""
Rapor sayfasından indirilen Excel dosyası şu sekmeleri içerir:

| Sekme | İçerik |
|-------|--------|
| **Ham Veri** | Filtrelenmiş tüm kayıtlar |
| **SPC Özet** | Her parametre için X̄, σ, UCL, LCL, Cpk, Ppk, PPM |
| **Makine Bazlı** | Her makinenin SPC performansı |
| **Red Kayıtlar** | Red durumundaki tüm bobinler |
| **Nelson İhlalleri** | Tespit edilen tüm kural ihlalleri |

**İpucu:** Rapor oluştururken aktif filtreler geçerlidir. Sadece filtrelenmiş verinin raporu alınır.
""")

    st.markdown("---")
    st.caption("SPC Pro v7.0 | Kablo Kalite İzleme Sistemi | © 2026")
