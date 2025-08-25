import json, os, hashlib, re
import pandas as pd

def slugify(text, max_len=60):
    text = re.sub(r"[^\w\s-]", "", text or "", flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text.strip(), flags=re.UNICODE)
    text = re.sub(r"-{2,}", "-", text)
    return text[:max_len].strip("-").lower() or "untitled"

def row_digest(row: pd.Series):
    basis = f"{row.get('title','')}|{row.get('description','')}|{row.get('category','')}|{row.get('date','')}|{row.get('url','')}"
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]
