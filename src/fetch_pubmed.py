from Bio import Entrez
import time

# Set your email (required by NCBI)
Entrez.email = "anukoluabhiram@gmail.com"

def fetch_pubmed_abstracts(query, max_results=100):
    handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
    record = Entrez.read(handle)
    id_list = record["IdList"]

    abstracts = []
    for pmid in id_list:
        try:
            handle = Entrez.efetch(db="pubmed", id=pmid, rettype="abstract", retmode="text")
            abstract = handle.read()
            abstracts.append((pmid, abstract))
            time.sleep(0.34)  # To avoid hitting NCBI rate limits
        except Exception as e:
            print(f"Error fetching {pmid}: {e}")
    return abstracts
