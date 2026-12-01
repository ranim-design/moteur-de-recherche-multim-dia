import os
from whoosh import index
from whoosh.fields import Schema, TEXT, ID
from whoosh.qparser import QueryParser

DATA_DIR = "Data"
INDEX_DIR = "index_dir"

#construction de l'index whoosh
def build_whoosh_index():
    schema = Schema(filename=ID(stored=True), content=TEXT(stored=True))
    if not os.path.exists(INDEX_DIR):
        os.mkdir(INDEX_DIR)
        ix = index.create_in(INDEX_DIR, schema)
        writer = ix.writer()
        for i in range(1, 11):
            with open(os.path.join(DATA_DIR, f"doc{i}.txt"), "r", encoding="utf-8") as f:
                content = f.read()
                writer.add_document(filename=f"doc{i}.txt", content=content)
        writer.commit()
    else:
        ix = index.open_dir(INDEX_DIR)
    return ix
whoosh_ix = build_whoosh_index()

def whoosh_search(query):
    results = []
    with whoosh_ix.searcher() as searcher:
        q = QueryParser("content", whoosh_ix.schema).parse(query)
        hits = searcher.search(q)
        for hit in hits:
            results.append((hit['filename'], "match"))
    return results
