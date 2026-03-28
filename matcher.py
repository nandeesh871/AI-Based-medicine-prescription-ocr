import re
from rapidfuzz import process, fuzz
from data_loader import normalize, allopathy_df, allo_name_map

# Words to strip from matching string to improve accuracy
NOISE_PREFIXES = r"^(TAB|CAP|INJ|SYP|SYRINGE|TAB\.|CAP\.|INJ\.|SYP\.)\s*"

def match_medicines(extracted_names):
    """
    Match AI-extracted medicine names against the allopathy dataset.
    Returns (matched_list, potential_matches, unmatched_list).
    """
    matched_medicines = []
    potential_matches = []
    unmatched_names = []
    allo_names_list = list(allo_name_map.keys())

    for name in extracted_names:
        # Normalize the name first
        name_normalized = normalize(name)
        
        # Strip prefixes like "TAB ", "INJ "
        clean_name = re.sub(NOISE_PREFIXES, '', name_normalized, flags=re.IGNORECASE).strip()
        
        if not clean_name or len(clean_name) < 2:
            continue

        best_match = None
        best_score = 0

        # Get first word (Brand)
        first_word = clean_name.split()[0]
        
        # Step 1: Exact Match check
        if clean_name in allo_name_map:
            best_match = (clean_name, 100, None)
            best_score = 100
        else:
            # Step 2: Prefix Matching (Brand-focused)
            # Find all database entries that START with the brand name
            candidates = [n for n in allo_names_list if n.startswith(first_word)]
            
            if candidates:
                res = process.extractOne(
                    clean_name, candidates,
                    scorer=fuzz.partial_ratio
                )
                if res:
                    best_match = res
                    best_score = res[1]

        # FALLBACK: Only if brand matching failed and NO matches were found
        # We make this stricter to avoid false positives for supplies (like syrinages)
        if not best_match:
            # For short names, we need a very high threshold to avoid collisions
            threshold = 85 if len(first_word) < 6 else 70
            res = process.extractOne(
                clean_name, allo_names_list,
                scorer=fuzz.partial_ratio,
                score_cutoff=threshold
            )
            if res:
                best_match = res
                best_score = res[1]

        if best_match:
            matched_name_normalized, score, _ = best_match
            original_name = allo_name_map[matched_name_normalized]
            matched_rows = allopathy_df[allopathy_df["name"] == original_name]
            
            if not matched_rows.empty:
                row = matched_rows.iloc[0]
                match_data = {
                    "name": row["name"],
                    "price": row["price"],
                    "confidence": round(score),
                    "ocr_text": name
                }
                
                if score >= 80:
                    matched_medicines.append(match_data)
                else:
                    unmatched_names.append(match_data)
            else:
                unmatched_names.append({"ocr_text": name, "confidence": 0, "name": "No match"})
        else:
            unmatched_names.append({"ocr_text": name, "confidence": 0, "name": "No match"})

    # Deduplicate matched — keep highest confidence per medicine
    def deduplicate(results):
        unique = {}
        for m in results:
            # For unmatched, we use ocr_text as key to show everything found
            key = m.get("name") if m.get("confidence", 0) >= 80 else m.get("ocr_text")
            if key not in unique or m["confidence"] > unique[key]["confidence"]:
                unique[key] = m
        return sorted(unique.values(), key=lambda x: x["confidence"], reverse=True)

    final_matched = deduplicate(matched_medicines)
    final_rejected = deduplicate(unmatched_names)
    
    # Ensure a medicine marked as matched isn't also in rejected
    matched_ocr_texts = {m["ocr_text"] for m in final_matched}
    final_rejected = [r for r in final_rejected if r["ocr_text"] not in matched_ocr_texts]

    return final_matched, [], final_rejected
