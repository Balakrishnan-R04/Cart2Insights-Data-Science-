from pathlib import Path
import re
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parent
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
OUTPUTS = BASE / "outputs"

def safe_name(filename):
    return re.sub(r"[^a-z0-9]+", "_", Path(filename).stem.lower()).strip("_")

def load_files():
    tables = {}
    for path in sorted(list(RAW.glob("*.csv")) + list(RAW.glob("*.xlsx"))):
        try:
            df = pd.read_csv(path, low_memory=False) if path.suffix.lower()==".csv" else pd.read_excel(path)
            tables[safe_name(path.name)] = df
        except Exception as exc:
            print(f"Could not read {path.name}: {exc}")
    return tables

def clean_table(df):
    df = df.copy()
    df.columns = [re.sub(r"_+", "_", re.sub(r"[^a-zA-Z0-9]+","_",str(c).strip().lower())).strip("_") for c in df.columns]
    df = df.drop_duplicates()
    for c in df.columns:
        if any(k in c for k in ("date","time","timestamp")):
            parsed = pd.to_datetime(df[c], errors="coerce")
            if parsed.notna().mean() >= .5:
                df[c] = parsed
    for c in df.select_dtypes(include="object").columns:
        df[c] = df[c].astype("string").str.strip().replace({"":pd.NA,"nan":pd.NA,"None":pd.NA})
    return df

def load_clean_save():
    PROCESSED.mkdir(parents=True,exist_ok=True)
    tables = load_files()
    cleaned = {}
    for name,df in tables.items():
        cleaned[name] = clean_table(df)
        cleaned[name].to_csv(PROCESSED/f"{name}_cleaned.csv",index=False)
    return cleaned

def build_order_analysis(t):
    orders=t["orders"].copy()
    items=t["order_items"].copy()
    payments=t["payments"].copy()
    reviews=t["reviews"].copy()
    products=t["products"].copy()
    customers=t["customers"].copy()
    sellers=t["sellers"].copy()

    item_summary=items.groupby("order_id",as_index=False).agg(
        order_value=("item_total","sum"), item_count=("product_id","count"),
        total_quantity=("quantity","sum"), shipping_fee=("shipping_fee","sum"))
    data=orders.merge(item_summary,on="order_id",how="left")
    data=data.merge(payments[["order_id","payment_method","payment_status"]],on="order_id",how="left")
    data=data.merge(reviews[["order_id","review_score"]],on="order_id",how="left")
    data=data.merge(customers[["customer_id","customer_city"]],on="customer_id",how="left",suffixes=("","_customer"))

    data["delivery_days"]=(pd.to_datetime(data["actual_delivery_date"],errors="coerce")-pd.to_datetime(data["order_date"],errors="coerce")).dt.days
    actual = pd.to_datetime(data["actual_delivery_date"], errors="coerce")
    estimated = pd.to_datetime(data["estimated_delivery_date"], errors="coerce")
    delivered = actual.notna()
    data["is_delayed"] = pd.Series(pd.NA, index=data.index, dtype="boolean")
    data.loc[delivered, "is_delayed"] = actual[delivered] > estimated[delivered]
    data["delivery_status"] = np.select(
        [delivered & data["is_delayed"].fillna(False), delivered & ~data["is_delayed"].fillna(False)],
        ["Delayed", "On-time"], default="Not delivered"
    )
    data.to_csv(PROCESSED/"order_analysis.csv",index=False)

    # Seller/category enriched item table for seller and category analysis.
    item_detail=items.merge(products[["product_id","product_name","category"]],on="product_id",how="left")
    item_detail=item_detail.merge(sellers[["seller_id","seller_city","seller_rating"]],on="seller_id",how="left")
    item_detail.to_csv(PROCESSED/"item_analysis.csv",index=False)
    return data,item_detail

def create_profile(tables):
    rows=[]
    for name,df in tables.items():
        for col in df.columns:
            rows.append({"table":name,"column":col,"dtype":str(df[col].dtype),
                         "rows":len(df),"missing":int(df[col].isna().sum()),
                         "missing_pct":round(df[col].isna().mean()*100,2),
                         "unique":int(df[col].nunique(dropna=True))})
    OUTPUTS.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUTPUTS/"data_profile.csv",index=False)
