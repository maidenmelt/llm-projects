from pymilvus import Collection, CollectionSchema, FieldSchema, DataType, connections, utility

class MilvusClient:
    def __init__(self, collection_name: str, dim: int, uri: str = "./milvus_movies.db"):
        connections.connect("default", uri=uri)
        self.collection_name = collection_name
        self.dim = dim
        
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=500),
            FieldSchema(name="description", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim)
        ]
        schema = CollectionSchema(fields, description="Movie descriptions")
        
        if not utility.has_collection(collection_name):
            self.collection = Collection(collection_name, schema)
        else:
            self.collection = Collection(collection_name)
            # Если коллекция уже есть и загружена в память - не пересоздаём индекс
            try:
                self.collection.load()
                return
            except:
                pass
        
        # Создаём индекс для быстрого поиска
        index_params = {
            "index_type": "IVF_FLAT",
            "metric_type": "COSINE",
            "params": {"nlist": 128}
        }
        self.collection.create_index(field_name="embedding", index_params=index_params)
        self.collection.load()
    
    def insert(self, titles: list[str], descriptions: list[str], vectors: list[list[float]]):
        entities = [titles, descriptions, vectors]
        self.collection.insert(entities)
        self.collection.flush()
    
    def search(self, query_vector: list[float], top_k: int = 5) -> list:
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 10}}
        results = self.collection.search(
            data=[query_vector],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["title", "description"]
        )
        return [
            {
                "title": hit.entity.get('title'),
                "description": hit.entity.get('description'),
                "score": hit.distance
            }
            for hit in results[0]
        ]