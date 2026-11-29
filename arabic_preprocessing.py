
import re
import unicodedata
import pandas as pd
import nltk

nltk.download("stopwords", quiet=True)

from pathlib import Path
from nltk.corpus import stopwords
from nltk.stem.isri import ISRIStemmer

BASE_DIR = Path(__file__).resolve().parent

# Load the same dataset
df = pd.read_csv(
    BASE_DIR / "saudi_historical_places_processed (1).csv"
)

# Step 1: Arabic normalization
def normalize_arabic(text):
    text = unicodedata.normalize("NFKC", str(text))
    text = re.sub(r'[\u064B-\u065F\u0670]', '', text)
    text = text.replace("ـ", "")
    text = re.sub(r'[أإآٱ]', 'ا', text)
    text = text.replace("ى", "ي")
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'_', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# Preserve important historical-place terms
metadata_columns = [
    "الاسم",
    "المنطقة",
    "النوع",
    "المدينة/المحافظة",
    "التاريخ الهجري",
    "التاريخ الميلادي",
    "الجهة المسؤولة",
    "القبيلة/الأسرة المرتبطة",
    "طبيعة الموقع"
]

protected_terms = set()

for col in metadata_columns:
    for value in df[col].fillna("").astype(str):
        normalized_value = normalize_arabic(value)
        protected_terms.update(normalized_value.split())


# Step 2: Remove Arabic stopwords
arabic_stopwords = set(stopwords.words("arabic"))

def remove_stopwords(text):
    tokens = text.split()

    filtered_tokens = [
        word for word in tokens
        if word not in arabic_stopwords
    ]

    return " ".join(filtered_tokens)


# Step 3: Arabic stemming
stemmer = ISRIStemmer()

def apply_stemming(text):
    tokens = text.split()
    stemmed_tokens = []

    for word in tokens:
        if word in protected_terms:
            stemmed_tokens.append(word)

        elif re.search(r'[\u0600-\u06FF]', word):
            stemmed_tokens.append(stemmer.stem(word))

        else:
            stemmed_tokens.append(word)

    return " ".join(stemmed_tokens)


# Complete preprocessing pipeline
def preprocess_text(text):
    text = normalize_arabic(text)
    text = remove_stopwords(text)
    text = apply_stemming(text)
    return text
