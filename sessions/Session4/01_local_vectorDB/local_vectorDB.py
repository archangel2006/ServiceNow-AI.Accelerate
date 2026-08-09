import chromadb
from chromadb.utils import embedding_functions
import anthropic


# --- Two separate clients — don't mix them up ---
chroma_client = chromadb.Client()             # retrieval (vector DB)
anthropic_client = anthropic.Anthropic()      # generation (reads ANTHROPIC_API_KEY from your env)

ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)


# get_or_create avoids "collection already exists" if you re-run this cell.
# all-MiniLM is cosine-tuned, so set the space to cosine (Chroma defaults to L2).
collection = chroma_client.get_or_create_collection(
    "pto_policy",
    embedding_function=ef,
    metadata={"hnsw:space": "cosine"}
)

# --- Chunk the document ---
# Loading the whole policy as ONE chunk breaks retrieval: query() can only ever
# return that single blob, so it can't tell US from IN from DE. Worse, all-MiniLM
# truncates at ~256 tokens, so the later regions (DE, UK) would be silently dropped
# before they're ever embedded. Split into one chunk per section instead.

policy_text = """Annual Leave Policy
Global: Full-time employees accrue paid annual leave monthly. Baseline accrual is 1.25 days per month (15 days per year). Leave must be requested at least 2 weeks in advance. Carryover is capped at 5 days; excess is forfeited on January 31.

US: US employees receive 15 days of PTO per year. PTO covers both vacation and personal days — there is no separate personal-day allotment. Carryover is capped at 5 days.

IN: India employees receive 20 days of Earned Leave (EL) per year, credited at 1.67 days per month. EL may be carried over up to 30 days in total accrual; excess is encashable at year end. Employees additionally receive 12 days of Casual/Sick Leave (CL/SL) credited on January 1, which does not carry over.

DE:German employees receive 30 days of paid annual leave per year, above the statutory minimum of 20 days. Leave is credited on January 1. Unused leave carries over only until March 31 of the following year, after which it is forfeited unless carryover was denied for operational reasons.

UK: UK employees receive 28 days of paid annual leave per year, which includes the 8 UK bank holidays. This matches the statutory minimum under the Working Time Regulations. Carryover is capped at 5 days."""


# Split on blank lines -> one chunk per section (Global / US / IN / DE / UK).
chunks = [c.strip() for c in policy_text.split("\n\n") if c.strip()]
ids = [f"chunk_{i+1}" for i in range(len(chunks))]


# upsert (not add) so re-running the cell doesn't error on duplicate ids.
collection.upsert(documents=chunks, ids=ids)



# --- Quick retrieval sanity check ---
results = collection.query(
    query_texts=["How many PTO days do I get per year?"],
    n_results=3
)
print(results["documents"])


# SAVE OUTPUT

results = collection.query(
    query_texts=["How many PTO days do I get per year?"],
    n_results=3
)

with open("output1.txt", "w", encoding="utf-8") as f:
    for i, doc in enumerate(results["documents"][0], start=1):
        f.write(f"Result {i}\n")
        f.write("-" * 50 + "\n")
        f.write(doc)
        f.write("\n\n")