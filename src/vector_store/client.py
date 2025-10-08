import os
from openai import OpenAI

# ---------------------------------------------------------------------
# 1. Setup
# ---------------------------------------------------------------------
client = OpenAI()

# Replace with your actual vector store ID
VECTOR_STORE_ID = "your_vector_store_id_here"

def create_vector_store(name: str):
    """
    Create a new vector store with the given name.
    """
    response = client.vector_stores.create(
        name=name,
        description="Vector store for Chinook music database"
    )
    return response

def upload_data_to_vector_store(data: list):
    """
    Upload data to the vector store.
    """
    response = client.vector_stores.upload(
        vector_store_id=VECTOR_STORE_ID,
        data=data
    )
    return response

def get_vector_store_info():
    """
    Retrieve information about the vector store.
    """
    response = client.vector_stores.retrieve(VECTOR_STORE_ID)
    return response