# from fastembed import TextEmbedding

# # Load the embedding model
# model = TextEmbedding(
#     model_name="sentence-transformers/all-MiniLM-L6-v2"
# )

# def generate_embeddings(text_chunks: list[str]):
#     embeddings = list(model.embed(text_chunks))
#     return embeddings


# # - TextEmbedding — loads an embedding model.
# # - model.embed() — converts text into numerical vectors.
# # - list() — collects all generated vectors into a list.


from fastembed import TextEmbedding

# Load the BGE embedding model
model = TextEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)

def generate_embeddings(text_chunks: list[str]):
    embeddings = list(model.embed(text_chunks))
    return embeddings