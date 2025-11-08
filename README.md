# Vector Similarity Search with Redis and Python

This project shows how to use Python and Redis to vectorize and store data, enabling lightning-fast similarity search using vector embeddings.

## Requirements

- Python 3.7 or higher
- A locally running Redis server (`localhost:6379`)
- Required Python packages (see `requirements.txt` or `main.py` for imports)

## Features

- Downloads and seeds sample bike data into Redis
- Generates vector embeddings for text descriptions using Sentence Transformers
- Stores embeddings and metadata for each item
- Enables efficient semantic search over stored data via Redis vector similarity capabilities

## Getting Started

1. **Start Redis**  
   Make sure a Redis server is running locally.

2. **Install Dependencies**  
   ```
   pip install -r requirements.txt
   ```

3. **Run the Demo Script**  
   ```
   python main.py
   ```

Check `main.py` for details and example usage.

---

## Enabling Vector Retrieval in Redis

Before retrieving similar items, you must create an appropriate index in Redis.  
Use the following Redis command to create the vector search index:

```
FT.CREATE idx:bikes_vss ON JSON
  PREFIX 1 bikes: SCORE 1.0
  SCHEMA
    $.model AS model TEXT WEIGHT 1.0 NOSTEM
    $.brand AS brand TEXT WEIGHT 1.0 NOSTEM
    $.price AS price NUMERIC
    $.type TAG SEPARATOR ","
    $.description AS description TEXT WEIGHT 1.0
    $.description_embeddings AS vector VECTOR FLAT 6 TYPE FLOAT32 DIM 768 DISTANCE_METRIC COSINE
```

After creating the index and running the Python script, you can explore fast, semantic vector-based search!
