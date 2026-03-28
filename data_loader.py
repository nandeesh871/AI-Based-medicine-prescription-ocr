import re, os
import pandas as pd
from config import ALLO_PATH, ALLO_EXT_PATH, AYUR_PATH


# ---------- TEXT NORMALIZATION ----------
def normalize(txt):
    """Lowercase, remove special chars, collapse whitespace."""
    txt = txt.lower()
    txt = re.sub(r"[^a-z0-9\s]", " ", txt)
    txt = re.sub(r"\s+", " ", txt)
    return txt.strip()


# ---------- LOAD ALLOPATHY DATASET ----------
def load_allopathy(paths):
    """Load and merge multiple allopathy CSVs, dropping duplicates."""
    all_dfs = []
    for path in paths:
        if not os.path.exists(path):
            print(f"⚠️ Warning: File not found: {path}")
            continue
            
        df = pd.read_csv(path)
        cols = list(df.columns)

        # Name column
        name_col = next((c for c in cols if c.lower() == "name"), None)
        price_col = next((c for c in cols if "price" in c.lower()), None)
        
        if not name_col or not price_col:
            continue

        # Brand / Manufacturer
        brand_col = next((c for c in cols if "manufacturer" in c.lower() or c.lower() == "brand"), None)
        
        # Composition
        comp_col = None
        for key in ["short_composition1", "composition", "short_composition2"]:
            comp_col = next((c for c in cols if key in c.lower()), None)
            if comp_col: break
            
        usage_col = next((c for c in cols if "usage" in c.lower() or "indication" in c.lower()), None)

        def parse_price(x):
            try:
                s = str(x)
                for ch in ["₹", ",", " "]: s = s.replace(ch, "")
                return float(s)
            except: return None

        out = pd.DataFrame()
        out["name"] = df[name_col].astype(str)
        out["brand"] = df[brand_col].astype(str) if brand_col else ""
        out["composition"] = df[comp_col].astype(str) if comp_col else ""
        out["price"] = df[price_col].apply(parse_price)
        if usage_col: out["usage"] = df[usage_col].astype(str)
        else: out["usage"] = out["composition"].fillna("") + " " + out["name"].fillna("")
        
        all_dfs.append(out.dropna(subset=["price"]))

    if not all_dfs:
        raise ValueError("No valid allopathy data loaded")
        
    final_df = pd.concat(all_dfs).drop_duplicates(subset=["name"], keep="first")
    return final_df


# ---------- LOAD AYURVEDA DATASET ----------
def load_ayurveda():
    """Load and normalize the Ayurveda CSV with auto-detected columns."""
    df = pd.read_csv(AYUR_PATH)
    cols = list(df.columns)

    disease_col = next((c for c in cols if "disease" in c.lower()), None)
    herbs_col = next((c for c in cols if "herb" in c.lower()), None)
    form_col = next((c for c in cols if "formulation" in c.lower()), None)
    diet_col = next((c for c in cols if "lifestyle" in c.lower()), None)
    yoga_col = next((c for c in cols if "physical" in c.lower()), None)

    out = pd.DataFrame()
    out["disease"] = df[disease_col].astype(str) if disease_col else ""
    out["herbs"] = df[herbs_col].astype(str) if herbs_col else ""
    out["formulation"] = df[form_col].astype(str) if form_col else ""
    out["Diet and Lifestyle Recommendations"] = df[diet_col].astype(str) if diet_col else ""
    out["Yoga & Physical Therapy"] = df[yoga_col].astype(str) if yoga_col else ""

    return out


# ---------- LOAD DATA AT IMPORT TIME ----------
print("Loading datasets...")
allopathy_df = load_allopathy([ALLO_PATH, ALLO_EXT_PATH])
ayurveda_df = load_ayurveda()

# Pre-compute normalized name lookups for fast matching
allo_name_map = {}  # normalized_name -> original_name
for name in allopathy_df["name"].astype(str):
    allo_name_map[normalize(name)] = name

print(f"Loaded {len(allopathy_df)} allopathy + {len(ayurveda_df)} ayurveda records.")
