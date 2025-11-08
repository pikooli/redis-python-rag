import json
import time

import numpy as np
import pandas as pd
import requests
import redis
from redis.commands.search.field import (
    NumericField,
    TagField,
    TextField,
    VectorField,
)
from redis.commands.search.index_definition import IndexDefinition, IndexType
from redis.commands.search.query import Query
from sentence_transformers import SentenceTransformer


client = redis.Redis(host="localhost", port=6379, decode_responses=True)

embedder = SentenceTransformer('msmarco-distilbert-base-v4')

def seed():
    URL = ("https://raw.githubusercontent.com/bsbodden/redis_vss_getting_started"
       "/main/data/bikes.json"
       )
    response = requests.get(URL, timeout=10)
    bikes = response.json()
    pipeline = client.pipeline()
    for i, bike in enumerate(bikes, start=1):
        redis_key = f"bikes:{i:03}"
        pipeline.json().set(redis_key, "$", bike)
    res = pipeline.execute()
    print(res)

def retrieve(query: str):
    res = client.json().get("bikes:010", "$.model")
    print(res)

def embedding():
    keys = sorted(client.keys("bikes:*"))
    descriptions = client.json().mget(keys, "$.description")
    descriptions = [item for sublist in descriptions for item in sublist]
    embeddings = embedder.encode(descriptions).astype(np.float32).tolist()
    pipeline = client.pipeline()
    for key, embedding in zip(keys, embeddings):
        pipeline.json().set(key, "$.description_embeddings", embedding)
    pipeline.execute()

def create_query_table(query, queries, encoded_queries, extra_params=None):
    """
    Creates a query table.
    """
    results_list = []
    for i, encoded_query in enumerate(encoded_queries):
        result_docs = (
            client.ft("idx:bikes_vss")
            .search(
                query,
                {"query_vector": np.array(encoded_query, dtype=np.float32).tobytes()}
                | (extra_params if extra_params else {}),
            )
            .docs
        )
        print(result_docs)
        for doc in result_docs:
            vector_score = round(1 - float(doc.vector_score), 2)
            results_list.append(
                {
                    "query": queries[i],
                    "score": vector_score,
                    "id": doc.id,
                    "brand": doc.brand,
                    "model": doc.model,
                    "description": doc.description,
                }
            )

    # Optional: convert the table to Markdown using Pandas
    queries_table = pd.DataFrame(results_list)
    queries_table.sort_values(
        by=["query", "score"], ascending=[True, False], inplace=True
    )
    queries_table["query"] = queries_table.groupby("query")["query"].transform(
        lambda x: [x.iloc[0]] + [""] * (len(x) - 1)
    )
    queries_table["description"] = queries_table["description"].apply(
        lambda x: (x[:497] + "...") if len(x) > 500 else x
    )
    return queries_table.to_markdown(index=False)


def retrieveQuery():
    queries = [
        "Bike for small kids",
        "Best Mountain bikes for kids",
        "Cheap Mountain bike for kids",
        "Female specific mountain bike",
        "Road bike for beginners",
        "Commuter bike for people over 60",
        "Comfortable commuter bike",
        "Good bike for college students",
        "Mountain bike for beginners",
        "Vintage bike",
        "Comfortable city bike",
    ]
    encoded_queries = embedder.encode(queries)
    query = (
    Query('(*)=>[KNN 3 @vector $query_vector AS vector_score]')
     .sort_by('vector_score')
     .return_fields('vector_score', 'id', 'brand', 'model', 'description')
     .dialect(2)
    )
    table = create_query_table(query, queries, encoded_queries)
    print(table)

def main():
    # seed()
    # embedding()
    # retrieveQuery()
    retrieve("Bike for small kids")


if __name__ == "__main__":
    main()
