"""
╔══════════════════════════════════════════════════════════════════════╗
║          TOSHKENT UY IJARASI — TO'LIQ DATA PIPELINE                 ║
║                                                                      ║
║   BOSQICH 1: Data Collection  → raw_data_ijara.csv/.xlsx            ║
║   BOSQICH 2: Data Cleaning    → cleaned_data_ijara.csv/.xlsx        ║
║   BOSQICH 3: Data Transform   → transformed_data_ijara.csv/.xlsx    ║
║   BOSQICH 4: Final Dataset    → final_dataset_ijara.csv/.xlsx       ║
╚══════════════════════════════════════════════════════════════════════╝

Ishlatish:
    pip install requests beautifulsoup4 pandas openpyxl lxml scikit-learn
    python pipeline.py

Eslatma:
    - Agar OLX.uz dan real scraping qilmoqchi bo'lsangiz:
        CONFIG["use_mock_data"] = False
    - Demo (mock) data bilan ishlamoqchi bo'lsangiz:
        CONFIG["use_mock_data"] = True  ← (default)
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import time, random, re, logging
from datetime import datetime, timedelta
from sklearn.preprocessing import MinMaxScaler, StandardScaler, LabelEncoder
from openpyxl.styles import Font, PatternFill, Alignment
import warnings
warnings.filterwarnings("ignore")

# ══════════════════════════════════════════════════════════════════════
# ⚙️  SOZLAMALAR
# ══════════════════════════════════════════════════════════════════════
CONFIG = {
    "use_mock_data": True,          # False → OLX.uz dan haqiqiy scraping
    "target":        5000,          # Nechta elon yig'amiz
    "base_url":      "https://www.olx.uz/oz/nedvizhimost/kvartiry/arenda-dolgosrochnaya/tashkent/",
    "delay_min":     2.0,
    "delay_max":     4.5,
    "timeout":       15,
    "max_retries":   3,

    # Fayl nomlari
    "raw_csv":         "raw_data_ijara.csv",
    "raw_xlsx":        "raw_data_ijara.xlsx",
    "cleaned_csv":     "cleaned_data_ijara.csv",
    "cleaned_xlsx":    "cleaned_data_ijara.xlsx",
    "transformed_csv": "transformed_data_ijara.csv",
    "transformed_xlsx":"transformed_data_ijara.xlsx",
    "final_csv":       "final_dataset_ijara.csv",
    "final_xlsx":      "final_dataset_ijara.xlsx",
}

# ══════════════════════════════════════════════════════════════════════
# 📋 LOGGING
# ══════════════════════════════════════════════════════════════════════
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("pipeline.log", encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)

HEADERS_LIST = [
    {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36",
     "Accept-Language": "uz-UZ,uz;q=0.9,ru;q=0.8", "Referer": "https://www.olx.uz/"},
    {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/121.0.0.0 Safari/537.36",
     "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8", "Referer": "https://www.google.com/"},
]

# ══════════════════════════════════════════════════════════════════════
# ██████████████████  BOSQICH 1: DATA COLLECTION  ███████████████████
# ══════════════════════════════════════════════════════════════════════
def step1_collection() -> pd.DataFrame:
    log.info("\n" + "█"*60)
    log.info("█  BOSQICH 1: DATA COLLECTION")
    log.info("█"*60)

    if CONFIG["use_mock_data"]:
        return _generate_mock_data(CONFIG["target"])
    else:
        return _scrape_olx(CONFIG["target"])


# ─── Mock data (demo uchun) ───────────────────────────────────────────
def _generate_mock_data(total: int) -> pd.DataFrame:
    log.info(f"  📊 Mock data generatsiya qilinmoqda: {total} ta qator...")
    random.seed(42);  np.random.seed(42)

    DISTRICTS = ["Chilonzor","Yunusobod","Mirzo Ulugbek","Shaykhantakhur",
                 "Yakkasaray","Almazar","Sergeli","Uchtepa","Bektemir",
                 "Olmazor","Yashnobod","Mirobod"]
    D_COEF    = {"Yunusobod":1.35,"Yakkasaray":1.25,"Mirobod":1.20,
                 "Shaykhantakhur":1.10,"Mirzo Ulugbek":1.15,"Chilonzor":1.05,
                 "Almazar":0.95,"Olmazor":0.93,"Yashnobod":0.90,
                 "Uchtepa":0.88,"Sergeli":0.85,"Bektemir":0.80}
    Y_INDEX   = {2020:0.72,2021:0.80,2022:0.88,2023:0.95,2024:1.00,2025:1.08,2026:1.15}
    ROOMS_W   = [1]*30 + [2]*40 + [3]*20 + [4]*10

    data = []
    for i in range(total):
        d  = random.choice(DISTRICTS)
        r  = random.choice(ROOMS_W)
        yr = random.choice(list(range(2020,2027)))
        mo = random.randint(1,12)
        dy = random.randint(1,28)
        tf = random.choice([5,9,9,12,12,16,16,20])
        fl = random.randint(1,tf)
        ar = int(np.clip(np.random.normal(20+r*18,10),18,140))

        base = {1:220,2:370,3:520,4:750}
        price = int(base[r]*D_COEF[d]*Y_INDEX[yr]*(1+(ar-40)*0.003)*random.uniform(0.88,1.12))

        # Ataylab xatolar (Cleaning uchun)
        if random.random() < 0.02:  price = random.choice([0, None])
        if random.random() < 0.015: d     = None
        if random.random() < 0.02:  ar    = None
        if random.random() < 0.01:  r     = None

        data.append({
            "id":           i+1001,
            "year":         yr, "month": mo,
            "date":         f"{yr}-{mo:02d}-{dy:02d}",
            "district":     d,
            "rooms":        r,
            "area_m2":      ar,
            "floor":        fl, "floor_total": tf,
            "condition":    random.choices(["Euro","Average","No repair"],weights=[40,40,20])[0],
            "furniture":    random.choices(["Full","Partial","None"],   weights=[45,30,25])[0],
            "internet":     random.choices(["Yes","No"],                weights=[70,30])[0],
            "parking":      random.choices(["Yes","No"],                weights=[35,65])[0],
            "elevator":     "Yes" if tf>=9 else random.choices(["Yes","No"],weights=[20,80])[0],
            "price_usd":    price,
            "utility_usd":  random.randint(20,80),
            "source":       "OLX.uz",
            "link":         f"https://www.olx.uz/ad/apartment-{i+1001}",
        })

    df = pd.DataFrame(data)
    log.info(f"  ✅ {len(df):,} ta qator yaratildi")
    return df


# ─── Haqiqiy OLX.uz scraper ──────────────────────────────────────────
def _fetch_page(url, page=1):
    params  = {"page": page} if page > 1 else {}
    headers = random.choice(HEADERS_LIST)
    for attempt in range(1, CONFIG["max_retries"]+1):
        try:
            r = requests.get(url, headers=headers, params=params, timeout=CONFIG["timeout"])
            r.raise_for_status()
            log.info(f"    ✅ Sahifa {page} yuklandi | {len(r.content):,} bytes")
            return BeautifulSoup(r.content, "lxml")
        except requests.exceptions.HTTPError as e:
            code = e.response.status_code
            log.warning(f"    ⚠️  HTTP {code} — urinish {attempt}/{CONFIG['max_retries']}")
            if code == 404: return None
            if code == 403: time.sleep(random.uniform(15,30))
        except Exception as e:
            log.warning(f"    ⚠️  Xato: {e} — urinish {attempt}")
        time.sleep(random.uniform(3,6))
    return None

def _parse_price(text):
    if not text: return None
    if any(s in text for s in ["$","USD","у.е"]): cur = "USD"
    elif any(s in text.lower() for s in ["сум","sum","uzs"]): cur = "UZS"
    else: cur = "USD"
    nums = re.findall(r"\d+", re.sub(r"\s","",text))
    if not nums: return None
    price = int("".join(nums))
    if cur == "UZS": price = round(price/12700)
    return price if 50 <= price <= 15000 else None

def _parse_card(card):
    try:
        now = datetime.now()
        title_tag = next((card.select_one(s) for s in
            ["[data-cy='ad-card-title'] a","h6 a",".css-16v5mdi a"] if card.select_one(s)), None)
        price_tag = next((card.select_one(s) for s in
            ["[data-testid='ad-price']",".price-label strong","[data-cy='ad-price']"] if card.select_one(s)), None)
        loc_tag   = next((card.select_one(s) for s in
            ["[data-testid='location-date']",".css-1x0atss p"] if card.select_one(s)), None)
        link_tag  = next((card.select_one(s) for s in
            ["a[href*='/obyavlenie/']","a[href*='/ad/']"] if card.select_one(s)), None)

        title      = title_tag.get_text(strip=True) if title_tag else ""
        price_text = price_tag.get_text(strip=True) if price_tag else ""
        price_usd  = _parse_price(price_text)
        loc_text   = loc_tag.get_text(strip=True) if loc_tag else ""
        district   = loc_text.split(",")[0].strip() if loc_text else ""
        href       = link_tag["href"] if link_tag and link_tag.get("href") else ""
        link       = href if href.startswith("http") else "https://www.olx.uz"+href

        rooms_m = re.search(r"(\d)\s*(?:комн|xona|хона)", title, re.I)
        area_m  = re.search(r"(\d{2,3})\s*(?:м²|кв)", title, re.I)
        floor_m = re.search(r"(\d+)/(\d+)\s*(?:эт|qavat)", title, re.I)

        return {
            "id":          None,
            "year": now.year, "month": now.month,
            "date":        now.strftime("%Y-%m-%d"),
            "district":    district or None,
            "rooms":       int(rooms_m.group(1)) if rooms_m else None,
            "area_m2":     int(area_m.group(1))  if area_m  else None,
            "floor":       int(floor_m.group(1)) if floor_m else None,
            "floor_total": int(floor_m.group(2)) if floor_m else None,
            "condition":   None, "furniture": None,
            "internet":    None, "parking":   None, "elevator": None,
            "price_usd":   price_usd,
            "utility_usd": random.randint(20,80),
            "source":      "OLX.uz",
            "link":        link,
        }
    except Exception: return None

def _scrape_olx(target: int) -> pd.DataFrame:
    log.info(f"  🌐 OLX.uz scraping boshlandi | Maqsad: {target}")
    data=[]; page=1; empty=0
    while len(data) < target:
        soup = _fetch_page(CONFIG["base_url"], page)
        if not soup:
            empty += 1
            if empty >= 3: break
            continue
        cards=[]
        for sel in ["[data-cy='l-card']","article.css-1sw7q4x","div[data-cy='ad-card']"]:
            cards = soup.select(sel)
            if cards: break
        if not cards:
            empty += 1
            if empty >= 3: break
        else:
            empty = 0
            for c in cards:
                if len(data) >= target: break
                p = _parse_card(c)
                if p and p.get("price_usd"):
                    p["id"] = 1001 + len(data)
                    data.append(p)
        log.info(f"  📊 Yig'ildi: {len(data)}/{target}")
        time.sleep(random.uniform(CONFIG["delay_min"], CONFIG["delay_max"]))
        page += 1
    df = pd.DataFrame(data)
    log.info(f"  ✅ Scraping tugadi: {len(df):,} ta elon")
    return df


# ─── Saqlash: Raw ─────────────────────────────────────────────────────
def _save_raw(df: pd.DataFrame):
    df.to_csv(CONFIG["raw_csv"], index=False, encoding="utf-8-sig")
    _excel_save(df, CONFIG["raw_xlsx"], [
        ("Raw Data",  df, "1B3A5C"),
    ])
    log.info(f"  💾 Raw: {CONFIG['raw_csv']} | {CONFIG['raw_xlsx']}")


# ══════════════════════════════════════════════════════════════════════
# ██████████████████  BOSQICH 2: DATA CLEANING  ██████████████████████
# ══════════════════════════════════════════════════════════════════════
def step2_cleaning(df: pd.DataFrame) -> pd.DataFrame:
    log.info("\n" + "█"*60)
    log.info("█  BOSQICH 2: DATA CLEANING")
    log.info("█"*60)

    original = len(df)

    # 1. Dublikatlar
    df = df.drop_duplicates().reset_index(drop=True)
    if "link" in df.columns:
        df = df.drop_duplicates(subset=["link"], keep="first").reset_index(drop=True)
    log.info(f"  ✅ Dublikatlar tozalandi")

    # 2. Dtype to'g'irlash
    for col in ["price_usd","area_m2","rooms","floor","floor_total","utility_usd"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["district","condition","furniture","internet","parking","elevator"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace({"nan":np.nan,"None":np.nan,"":np.nan})
    log.info(f"  ✅ Ma'lumot turlari to'g'irlandi")

    # 3. Narx tozalash
    df.loc[(df["price_usd"] <= 0) | (df["price_usd"] < 50) | (df["price_usd"] > 5000), "price_usd"] = np.nan
    medians = df.groupby(["district","rooms"])["price_usd"].median()
    for idx in df[df["price_usd"].isnull()].index:
        try:
            df.at[idx,"price_usd"] = medians.loc[df.at[idx,"district"], df.at[idx,"rooms"]]
        except: pass
    df["price_usd"] = df["price_usd"].fillna(df["price_usd"].median()).round(0).astype(int)
    log.info(f"  ✅ Narxlar tozalandi")

    # 4. District
    df["district"] = df["district"].fillna("Unknown")

    # 5. Rooms
    def est_rooms(a):
        if pd.isna(a): return 2
        return 1 if a<35 else 2 if a<60 else 3 if a<90 else 4
    null_r = df["rooms"].isnull()
    df.loc[null_r,"rooms"] = df.loc[null_r,"area_m2"].apply(est_rooms)
    df["rooms"] = pd.to_numeric(df["rooms"], errors="coerce").fillna(2).astype(int)
    log.info(f"  ✅ Rooms to'ldirildi")

    # 6. Area
    df.loc[(df["area_m2"]<15)|(df["area_m2"]>300),"area_m2"] = np.nan
    rm_med = df.groupby("rooms")["area_m2"].median()
    for idx in df[df["area_m2"].isnull()].index:
        try: df.at[idx,"area_m2"] = rm_med[df.at[idx,"rooms"]]
        except: df.at[idx,"area_m2"] = 55
    df["area_m2"] = df["area_m2"].astype(int)
    log.info(f"  ✅ Area to'ldirildi")

    # 7. Standartlashtirish
    cond_map = {"euro":"Euro","average":"Average","no repair":"No repair",
                "o'rta":"Average","yangi":"Euro","yo'q":"No repair"}
    df["condition"] = df["condition"].str.lower().map(
        lambda x: next((v for k,v in cond_map.items() if isinstance(x,str) and k in x), "Average")
    ).fillna("Average")
    df["furniture"] = df["furniture"].fillna("None")
    for col in ["internet","parking","elevator"]:
        if col in df.columns:
            df[col] = df[col].map(
                lambda x: "Yes" if str(x).lower() in ["yes","ha","bor","да","1","true"]
                else "No"
            )

    # 8. Qavat mantiqi
    if "floor" in df.columns and "floor_total" in df.columns:
        df["floor"]       = pd.to_numeric(df["floor"],       errors="coerce").fillna(1).astype(int)
        df["floor_total"] = pd.to_numeric(df["floor_total"], errors="coerce").fillna(9).astype(int)
        df.loc[df["floor"]<=0, "floor"] = 1
        df.loc[df["floor"]>df["floor_total"], "floor"] = df["floor_total"]
    log.info(f"  ✅ Qavat mantiqi tuzatildi")

    # 9. Outlier (IQR 3x)
    for col in ["price_usd","area_m2"]:
        Q1,Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        IQR   = Q3-Q1
        df    = df[(df[col]>=Q1-3*IQR)&(df[col]<=Q3+3*IQR)]
    df = df.reset_index(drop=True)
    log.info(f"  ✅ Outlier tozalandi | {original-len(df)} ta olib tashlandi")

    # Sana string ga qaytarish
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    log.info(f"  📊 Cleaning: {original:,} → {len(df):,} qator | Bo'sh: {df.isnull().sum().sum()} ta")
    _save_cleaned(df)
    return df


def _save_cleaned(df: pd.DataFrame):
    df.to_csv(CONFIG["cleaned_csv"], index=False, encoding="utf-8-sig")

    dist = df.groupby("district")["price_usd"].agg(
        Listings="count", Avg="mean", Min="min", Max="max"
    ).round(1).reset_index()
    yr = df.groupby("year")["price_usd"].agg(
        Listings="count", Avg="mean"
    ).round(1).reset_index()

    _excel_save(df, CONFIG["cleaned_xlsx"], [
        ("Cleaned Data",  df,   "1E8449"),
        ("By District",   dist, "1A5276"),
        ("By Year",       yr,   "784212"),
    ])
    log.info(f"  💾 Cleaned: {CONFIG['cleaned_csv']} | {CONFIG['cleaned_xlsx']}")


# ══════════════════════════════════════════════════════════════════════
# ████████████████  BOSQICH 3: DATA TRANSFORMATION  ██████████████████
# ══════════════════════════════════════════════════════════════════════
def step3_transformation(df: pd.DataFrame) -> pd.DataFrame:
    log.info("\n" + "█"*60)
    log.info("█  BOSQICH 3: DATA TRANSFORMATION")
    log.info("█"*60)

    df = df.copy()

    # 1. Label Encoding
    le = LabelEncoder()
    df["district_encoded"] = le.fit_transform(df["district"].astype(str))
    df["condition_encoded"] = df["condition"].map({"No repair":0,"Average":1,"Euro":2}).fillna(1).astype(int)
    df["furniture_encoded"] = df["furniture"].map({"None":0,"Partial":1,"Full":2}).fillna(0).astype(int)
    for col in ["internet","parking","elevator"]:
        df[f"{col}_enc"] = (df[col]=="Yes").astype(int)
    log.info(f"  ✅ Label Encoding")

    # 2. One-Hot Encoding
    dummies = pd.get_dummies(df["district"], prefix="district").astype(int)
    df = pd.concat([df, dummies], axis=1)
    log.info(f"  ✅ One-Hot Encoding: {len(dummies.columns)} ustun")

    # 3. Narx kategoriyasi
    df["price_category"] = pd.cut(
        df["price_usd"],
        bins=[0,200,350,550,800,float("inf")],
        labels=["Juda arzon","Arzon","O'rta","Qimmat","Juda qimmat"]
    )
    df["price_category_enc"] = pd.cut(
        df["price_usd"],
        bins=[0,200,350,550,800,float("inf")],
        labels=[0,1,2,3,4]
    ).astype(int)
    log.info(f"  ✅ price_category")

    # 4. Floor kategoriyasi
    def floor_cat(row):
        f,ft = row["floor"], row["floor_total"]
        if f==1: return "Ground"
        if f==ft: return "Top"
        if f<=ft*0.33: return "Low"
        if f<=ft*0.66: return "Mid"
        return "High"
    df["floor_category"] = df.apply(floor_cat, axis=1)
    log.info(f"  ✅ floor_category")

    # 5. Maydon kategoriyasi
    df["size_category"] = pd.cut(
        df["area_m2"],
        bins=[0,35,55,80,110,float("inf")],
        labels=["Studio","Small","Medium","Large","Extra Large"]
    )
    log.info(f"  ✅ size_category")

    # 6. Vaqt xususiyatlari
    def season(m):
        return "Winter" if m in [12,1,2] else "Spring" if m in [3,4,5] else "Summer" if m in [6,7,8] else "Autumn"
    df["season"]          = df["month"].apply(season)
    df["quarter"]         = df["month"].apply(lambda m: f"Q{(m-1)//3+1}")
    df["year_normalized"] = ((df["year"]-2020)/(2026-2020)).round(4)
    log.info(f"  ✅ season, quarter, year_normalized")

    # 7. Narx per m²
    df["price_per_m2"] = (df["price_usd"]/df["area_m2"]).round(2)
    log.info(f"  ✅ price_per_m2")

    # 8. Tuman o'rtacha narxi
    df["district_avg_price"] = df["district"].map(
        df.groupby("district")["price_usd"].mean().round(1)
    )
    log.info(f"  ✅ district_avg_price")

    # 9. Normalizatsiya
    mm = MinMaxScaler();  zs = StandardScaler()
    for col in ["price_usd","area_m2","price_per_m2","utility_usd"]:
        df[f"{col}_minmax"] = mm.fit_transform(df[[col]]).round(4)
        df[f"{col}_zscore"] = zs.fit_transform(df[[col]]).round(4)
    log.info(f"  ✅ Min-Max va Z-score normalizatsiya")

    # 10. Amenity score
    df["amenity_score"] = (
        df["internet_enc"] +
        df["parking_enc"]  * 2 +
        df["elevator_enc"] +
        df["furniture_encoded"] +
        df["condition_encoded"]
    )
    log.info(f"  ✅ amenity_score (0–8)")

    log.info(f"  📊 Transformation: 18 ustun → {len(df.columns)} ustun")
    _save_transformed(df)
    return df


def _save_transformed(df: pd.DataFrame):
    df.to_csv(CONFIG["transformed_csv"], index=False, encoding="utf-8-sig")

    main_cols = [c for c in df.columns
                 if "_minmax" not in c and "_zscore" not in c
                 and not (c.startswith("district_") and c not in
                          ["district","district_encoded","district_avg_price"])]
    enc_cols  = ["id","district","district_encoded","condition","condition_encoded",
                 "furniture","furniture_encoded","internet","internet_enc",
                 "parking","parking_enc","elevator","elevator_enc",
                 "price_usd","price_category","price_category_enc"]
    norm_cols = ["id","price_usd","area_m2","price_per_m2","utility_usd"] + \
                [c for c in df.columns if "_minmax" in c or "_zscore" in c]

    _excel_save(df, CONFIG["transformed_xlsx"], [
        ("Transformed Data", df[[c for c in main_cols if c in df.columns]], "1A3A5C"),
        ("Encoded",          df[[c for c in enc_cols  if c in df.columns]], "4A235A"),
        ("Normalized",       df[[c for c in norm_cols if c in df.columns]], "1A5276"),
    ])
    log.info(f"  💾 Transformed: {CONFIG['transformed_csv']} | {CONFIG['transformed_xlsx']}")


# ══════════════════════════════════════════════════════════════════════
# █████████████████  BOSQICH 4: FINAL DATASET  ████████████████████████
# ══════════════════════════════════════════════════════════════════════
def step4_final_dataset(df: pd.DataFrame) -> pd.DataFrame:
    log.info("\n" + "█"*60)
    log.info("█  BOSQICH 4: FINAL DATASET")
    log.info("█"*60)

    # ── ML uchun tayyor (asosiy dataset) ──
    ml_cols = [
        "id","year","month","quarter","season",
        "district","rooms","area_m2","floor","floor_total",
        "condition","furniture","internet","parking","elevator",
        "price_usd","utility_usd","price_per_m2",
        "price_category","size_category","floor_category",
        "district_avg_price","amenity_score","year_normalized",
        "district_encoded","condition_encoded","furniture_encoded",
        "internet_enc","parking_enc","elevator_enc","price_category_enc",
        "price_usd_minmax","price_usd_zscore",
        "area_m2_minmax","area_m2_zscore",
        "price_per_m2_minmax","price_per_m2_zscore",
    ]
    ml_cols  = [c for c in ml_cols if c in df.columns]
    df_final = df[ml_cols].copy()

    # ── Statistika ──
    stats = pd.DataFrame({
        "Metric": [
            "Jami qatorlar","Ustunlar soni","Yillar oralig'i",
            "Tumanlar soni","O'rtacha narx (USD)","Min narx (USD)","Max narx (USD)",
            "O'rtacha maydon (m²)","O'rtacha narx/m²","Bo'sh qiymatlar",
        ],
        "Value": [
            len(df_final), len(df_final.columns),
            f"{df_final['year'].min()} – {df_final['year'].max()}",
            df_final["district"].nunique(),
            f"${df_final['price_usd'].mean():.1f}",
            f"${df_final['price_usd'].min()}",
            f"${df_final['price_usd'].max()}",
            f"{df_final['area_m2'].mean():.1f} m²",
            f"${df_final['price_per_m2'].mean():.2f}/m²",
            df_final.isnull().sum().sum(),
        ]
    })

    # ── Tuman tahlili ──
    dist_stat = df_final.groupby("district").agg(
        Listings       = ("price_usd","count"),
        Avg_Price      = ("price_usd","mean"),
        Min_Price      = ("price_usd","min"),
        Max_Price      = ("price_usd","max"),
        Avg_Area       = ("area_m2","mean"),
        Avg_PricePerM2 = ("price_per_m2","mean"),
        Avg_Score      = ("amenity_score","mean"),
    ).round(1).sort_values("Avg_Price", ascending=False).reset_index()

    # ── Yillik dinamika ──
    yr_stat = df_final.groupby("year").agg(
        Listings  = ("price_usd","count"),
        Avg_Price = ("price_usd","mean"),
        Min_Price = ("price_usd","min"),
        Max_Price = ("price_usd","max"),
    ).round(1).reset_index()
    yr_stat["Price_Growth_%"] = yr_stat["Avg_Price"].pct_change().mul(100).round(1)

    # ── Xona bo'yicha tahlil ──
    rm_stat = df_final.groupby("rooms").agg(
        Listings  = ("price_usd","count"),
        Avg_Price = ("price_usd","mean"),
        Avg_Area  = ("area_m2","mean"),
        Avg_Score = ("amenity_score","mean"),
    ).round(1).reset_index()

    # ── Narx kategoriyasi taqsimoti ──
    cat_stat = df_final["price_category"].value_counts().reset_index()
    cat_stat.columns = ["Category","Count"]
    cat_stat["Percentage"] = (cat_stat["Count"]/len(df_final)*100).round(1)

    # Saqlash
    df_final.to_csv(CONFIG["final_csv"], index=False, encoding="utf-8-sig")

    GOLD   = "B7950B"
    SHEETS = [
        ("Final Dataset",      df_final,  "B7950B"),
        ("Summary",            stats,     "1A5276"),
        ("District Analysis",  dist_stat, "145A32"),
        ("Year Dynamics",      yr_stat,   "784212"),
        ("Room Analysis",      rm_stat,   "4A235A"),
        ("Price Distribution", cat_stat,  "1B4F72"),
    ]
    _excel_save(df_final, CONFIG["final_xlsx"], SHEETS, extra_sheets=SHEETS[1:])

    log.info(f"  💾 Final: {CONFIG['final_csv']} | {CONFIG['final_xlsx']}")
    log.info(f"  📊 Final Dataset: {len(df_final):,} qator | {len(df_final.columns)} ustun")
    return df_final


# ══════════════════════════════════════════════════════════════════════
# 🛠️  YORDAMCHI: EXCEL SAQLASH
# ══════════════════════════════════════════════════════════════════════
def _excel_save(df_main: pd.DataFrame, path: str, sheets: list, extra_sheets: list = None):
    """Bir nechta sheetli Excel fayl yaratadi."""
    LIGHT = "EBF5FB"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Birinchi sheet — asosiy data
        name, data, color = sheets[0]
        data.to_excel(writer, sheet_name=name, index=False)

        # Qo'shimcha sheetlar
        if extra_sheets:
            for sname, sdata, scolor in extra_sheets:
                sdata.to_excel(writer, sheet_name=sname, index=False)

        # Formatlash
        all_sheets = [(s[0], s[2]) for s in sheets] if extra_sheets else [(sheets[0][0], sheets[0][2])]
        for sname, hdr_color in all_sheets:
            if sname not in writer.sheets:
                continue
            ws = writer.sheets[sname]
            for cell in ws[1]:
                cell.font      = Font(bold=True, color="FFFFFF", name="Arial", size=11)
                cell.fill      = PatternFill("solid", start_color=hdr_color)
                cell.alignment = Alignment(horizontal="center", vertical="center")
            ws.row_dimensions[1].height = 28
            ws.freeze_panes = "A2"
            for r, row in enumerate(ws.iter_rows(min_row=2), 2):
                for cell in row:
                    if r % 2 == 0:
                        cell.fill = PatternFill("solid", start_color=LIGHT)
                    cell.font      = Font(name="Arial", size=10)
                    cell.alignment = Alignment(vertical="center")
            for col in ws.columns:
                w = max((len(str(c.value or "")) for c in col), default=10)
                ws.column_dimensions[col[0].column_letter].width = min(w + 4, 36)


# ══════════════════════════════════════════════════════════════════════
# 🚀  ASOSIY PIPELINE — ISHGA TUSHIRISH
# ══════════════════════════════════════════════════════════════════════
def run_pipeline():
    start = datetime.now()

    log.info("╔" + "═"*58 + "╗")
    log.info("║   TOSHKENT UY IJARASI — TO'LIQ DATA PIPELINE             ║")
    log.info("║   Boshlandi: " + start.strftime("%Y-%m-%d %H:%M:%S") + " "*28 + "║")
    log.info("╚" + "═"*58 + "╝")

    # BOSQICH 1
    df_raw = step1_collection()
    _save_raw(df_raw)

    # BOSQICH 2
    df_clean = step2_cleaning(df_raw)

    # BOSQICH 3
    df_transformed = step3_transformation(df_clean)

    # BOSQICH 4
    df_final = step4_final_dataset(df_transformed)

    elapsed = (datetime.now() - start).seconds

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║              ✅ PIPELINE MUVAFFAQIYATLI TUGADI               ║
╠══════════════════════════════════════════════════════════════╣
║  Ish vaqti: {elapsed} soniya
╠══════════════════════════════════════════════════════════════╣
║  BOSQICH 1 → DATA COLLECTION
║    📄 {CONFIG['raw_csv']}
║    📊 {CONFIG['raw_xlsx']}
║
║  BOSQICH 2 → DATA CLEANING
║    📄 {CONFIG['cleaned_csv']}
║    📊 {CONFIG['cleaned_xlsx']}  (3 sheet)
║
║  BOSQICH 3 → DATA TRANSFORMATION
║    📄 {CONFIG['transformed_csv']}
║    📊 {CONFIG['transformed_xlsx']}  (3 sheet)
║
║  BOSQICH 4 → FINAL DATASET
║    📄 {CONFIG['final_csv']}
║    📊 {CONFIG['final_xlsx']}  (6 sheet)
║       ├─ Final Dataset      — ML uchun tayyor
║       ├─ Summary            — Umumiy statistika
║       ├─ District Analysis  — Tuman tahlili
║       ├─ Year Dynamics      — Yillik o'sish
║       ├─ Room Analysis      — Xona soni tahlili
║       └─ Price Distribution — Narx taqsimoti
╠══════════════════════════════════════════════════════════════╣
║  Jami qatorlar  : {len(df_final):,}
║  Jami ustunlar  : {len(df_final.columns)}
║  Bo'sh qiymat   : {df_final.isnull().sum().sum()} ta ✅
╚══════════════════════════════════════════════════════════════╝
    """)
    return df_final


if __name__ == "__main__":
    df = run_pipeline()
    