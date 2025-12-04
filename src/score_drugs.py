import pandas as pd
from collections import Counter

def score_drugs_from_abstracts(abstracts, drug_list):
    drug_counter = Counter()
    for _, abstract in abstracts:
        for drug in drug_list:
            if drug.lower() in abstract.lower():
                drug_counter[drug] += 1
    ranked = drug_counter.most_common()
    return pd.DataFrame(ranked, columns=["Drug", "Score"])
