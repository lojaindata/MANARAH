
import pandas as pd
import pyterrier as pt
from pathlib import Path
from arabic_preprocessing import preprocess_text

# Project folder
BASE_DIR = Path(__file__).resolve().parent

# Load dataset
df = pd.read_csv(
    BASE_DIR / "saudi_historical_places_processed (1).csv"
)

df["docno"] = df["docno"].astype(str)

# Load existing inverted index
index_path = BASE_DIR / "saudi_places_index_new"
index = pt.IndexFactory.of(str(index_path / "data.properties"))

# Create retrieval models
bm25 = pt.terrier.Retriever(
    index,
    wmodel="BM25",
    num_results=len(df)
)

tfidf = pt.terrier.Retriever(
    index,
    wmodel="TF_IDF",
    num_results=len(df)
)

# Field weights
field_weights = {
    "الاسم": 5,
    "النوع": 4,
    "المدينة/المحافظة": 4,
    "المنطقة": 4,
    "الوصف": 1
}

# Prepare fields for matching
prepared_fields = {}

for _, row in df.iterrows():
    prepared_fields[row["docno"]] = {
        field: set(preprocess_text(str(row[field])).split())
        if pd.notna(row[field]) else set()
        for field in field_weights
    }


# Calculate matching score
def matching_score(docno, query_terms):
    fields = prepared_fields.get(str(docno), {})

    score = 0
    matched_terms = set()

    for term in query_terms:
        best_weight = 0

        for field, weight in field_weights.items():
            if term in fields.get(field, set()):
                best_weight = max(best_weight, weight)
                matched_terms.add(term)

        score += best_weight

    coverage = len(matched_terms) / len(query_terms)
    weighted_score = score / (5 * len(query_terms))

    return 0.6 * coverage + 0.4 * weighted_score


# Search for historical places
def search_places(query, model="BM25"):

    if not query.strip():
        return pd.DataFrame()

    processed_query = preprocess_text(query)

    if not processed_query:
        return pd.DataFrame()

    query_terms = set(processed_query.split())

    retriever = bm25 if model == "BM25" else tfidf

    # Retrieve candidate documents
    results = retriever.search(processed_query).copy()

    if results.empty:
        return results

    # Preserve original retrieval scores
    results["original_score"] = results["score"]

    # Normalize retrieval scores
    min_score = results["score"].min()
    max_score = results["score"].max()

    if max_score > min_score:
        results["normalized_score"] = (
            (results["score"] - min_score)
            / (max_score - min_score)
        )
    else:
        results["normalized_score"] = 1.0

    # Calculate query matching scores
    results["matching_score"] = results["docno"].apply(
        lambda docno: matching_score(docno, query_terms)
    )

    # Combine retrieval and matching scores
    results["score"] = (
        0.4 * results["normalized_score"]
        + 0.6 * results["matching_score"]
    )

    # Re-rank and return top 10 results
    results = results.sort_values(
        "score", ascending=False
    ).head(10).reset_index(drop=True)

    results["rank"] = range(len(results))

    return results


print("Search engine loaded successfully")
print("BM25 and TF-IDF with re-ranking are ready")


# Test search engine
if __name__ == "__main__":
    results = search_places("الرياض", "BM25")
    print(results[["docno", "rank", "score"]])

    