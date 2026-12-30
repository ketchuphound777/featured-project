# ============================================================
# EMBEDDING PROGRAM
# This file converts text into lists of numbers representing
# the meaning of the supplied text.
#
# This file is responsible for:
# 1. Generating embeddings using OpenAI.
# 2. Generating embeddings locally using Ollama.
# 3. Selecting the configured embedding provider.
# 4. Automatically switching to Ollama when OpenAI fails
#    during automatic embedding selection.
# 5. Returning embeddings to memory.py.
#
# During normal JARVIS startup, execution enters embedding.py
# when memory.py reaches RUN 1.6.4.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Import the settings and libraries needed to communicate
# with OpenAI and Ollama and retrieve the OpenAI API key.
# ============================================================

from config import openai_embedding_url, openai_embedding_model, embedding_provider, ollama_embedding_model, ollama_embedding_url  # RUN 1.6.4.1 — IMPORT — Retrieve both embedding model names, their API addresses and the selected embedding provider from the already-loaded config.py.
import requests # RUN 1.6.4.2 — IMPORT — Import requests so openai_embedding() and ollama_embedding() can send text to their respective embedding providers using requests.post().
import os # RUN 1.6.4.3 — IMPORT — Import os so openai_embedding() can retrieve the OpenAI API key from the computer's environment variables.

# ============================================================
# GENERATE AN OPENAI EMBEDDING
# This function sends text to OpenAI and retrieves a list
# of numbers representing the meaning of that text.
#
# This function is called by:
#
# index_memory() in memory.py
# Generates embeddings for information JARVIS has learned.
#
# embedding_choice() in embedding.py
# Generates an embedding for the user's current message
# so JARVIS can search for related memories.
#
# Whenever this function is called, execution begins
# at RUN 14.1.1.2.1.
# ============================================================

def openai_embedding(text): # RUN 1.6.4.4 — DEFINE — Define the function responsible for converting text into an OpenAI embedding. Skip its body during startup and continue to RUN 1.6.4.5.
    openai_api_key = os.environ.get("OPENAI_API_KEY")# RUN 14.1.1.2.1 — RETRIEVE — Retrieve the OpenAI API key from the computer's environment variables and store it in openai_api_key. If the key does not exist, store None.
    if openai_api_key == None:  # RUN 14.1.1.2.2 — CHECK — Determine whether the OpenAI API key is missing. If True, continue to RUN 14.1.1.2.3. Otherwise, skip to RUN 14.1.1.2.4.
        return None # RUN 14.1.1.2.3 — RETURN — Stop embedding generation and return None to the calling function because JARVIS does not have an API key to access OpenAI.

    # ========================================================
    # PREPARE THE OPENAI EMBEDDING REQUEST
    # Tell OpenAI which embedding model to use and provide
    # the text JARVIS wants converted into numbers.
    # ========================================================

    openai_embedding_request = {"model": openai_embedding_model,  # RUN 14.1.1.2.4 — ASSIGN — Create a dictionary containing the OpenAI embedding model selected in config.py.
                                "input": text}   # Store the supplied text so OpenAI can convert it into an embedding.
    embedding_header ={"authorization": "Bearer " + openai_api_key}    # RUN 14.1.1.2.5 — ASSIGN — Create a dictionary containing the API key so OpenAI can verify that JARVIS has permission to use its embedding service.

    # ========================================================
    # SEND THE EMBEDDING REQUEST TO OPENAI
    # Send the prepared text, model name and authentication
    # information to OpenAI and wait for its response.
    # ========================================================

    openai_embedding_http_response = requests.post(openai_embedding_url, json=openai_embedding_request, headers=embedding_header, timeout=20)  # RUN 14.1.1.2.6 — CALL — Send the embedding request and API key to OpenAI and store its HTTP response in openai_embedding_http_response. Apply a 20-second connection and read timeout.
    openai_embedding_http_response.raise_for_status()  # RUN 14.1.1.2.7 — CHECK — Determine whether OpenAI returned an HTTP client or server error. If an error occurred, raise an exception. Otherwise, continue to RUN 14.1.1.2.8.

    # ========================================================
    # RETRIEVE THE GENERATED OPENAI EMBEDDING
    # OpenAI returns additional information alongside the
    # embedding. Retrieve only the list of numerical values
    # JARVIS needs for memory storage and comparison.
    # ========================================================

    openai_embedding_response_data = openai_embedding_http_response.json()   # RUN 14.1.1.2.8 — CONVERT — Convert OpenAI's JSON response into a Python dictionary so JARVIS can retrieve the generated embedding.
    return openai_embedding_response_data["data"][0]["embedding"] # RUN 14.1.1.2.9 — RETURN — Access the data list, retrieve its first dictionary at index 0 and return the list of numbers stored under the embedding key.

 # ========================================================
    # RETURN TO THE CALLING FUNCTION
    #
    # If called by index_memory() in memory.py:
    # Return to RUN 1.6.39.11.8 and store the returned
    # embedding or None in openai_embedding_result.
    # Continue to RUN 1.6.39.11.12.
    #
    # If called by embedding_choice() in OpenAI mode:
    # Return to RUN 14.1.1.2, which returns the embedding,
    # model name and provider name to rank_memories().
    #
    # If called by embedding_choice() in automatic mode:
    # Return to RUN 14.1.1.7 and store the returned
    # embedding or None in embedding_result.
    # Continue to RUN 14.1.1.11.
    #
    # If a RequestException occurs during generation:
    # index_memory() handles it at RUN 1.6.39.11.9.
    # Automatic embedding selection handles it at RUN 14.1.1.8.
    # OpenAI-only selection allows the exception to travel
    # back to the calling function.
    # ========================================================


# ============================================================
# GENERATE A LOCAL OLLAMA EMBEDDING
# This function sends text to the Ollama service running
# on the user's computer and retrieves a list of numbers
# representing the meaning of that text.
#
# Unlike the OpenAI request, this local request does not
# supply an OpenAI API key or require internet access
# when the local Ollama service and model are available.
#
# This function is called by index_memory() in memory.py
# and embedding_choice() in embedding.py.
#
# Whenever this function is called, execution begins
# at RUN 14.1.1.4.1.
# ============================================================


def ollama_embedding(text): # RUN 1.6.4.5 — DEFINE — Define the function responsible for converting text into an embedding using Ollama. Skip its body during startup and continue to RUN 1.6.4.6.
    ollama_embedding_request = {"model": ollama_embedding_model, # RUN 14.1.1.4.1 — ASSIGN — Create a dictionary containing the local Ollama embedding model selected in config.py.
                                "input": text}  # Store the supplied text so Ollama can convert it into an embedding.

    # ========================================================
    # SEND THE EMBEDDING REQUEST TO OLLAMA
    # Send the prepared text and model name to the local
    # Ollama service and wait for its response.
    # ========================================================

    ollama_embedding_http_response = requests.post(ollama_embedding_url, json=ollama_embedding_request, timeout=150) # RUN 14.1.1.4.2 — CALL — Send the embedding request to Ollama's local API and store its HTTP response in ollama_embedding_http_response. Apply a 150-second connection and read timeout.
    ollama_embedding_http_response.raise_for_status()  # RUN 14.1.1.4.3 — CHECK — Determine whether Ollama returned an HTTP client or server error. If an error occurred, raise an exception. Otherwise, continue to RUN 14.1.1.4.4.

    # ========================================================
    # RETRIEVE THE GENERATED OLLAMA EMBEDDING
    # Ollama returns its embeddings inside a list.
    # Retrieve the first embedding because JARVIS supplied
    # one piece of text to convert.
    # ========================================================

    ollama_embedding_response_data = ollama_embedding_http_response.json() # RUN 14.1.1.4.4 — CONVERT — Convert Ollama's JSON response into a Python dictionary so JARVIS can retrieve the generated embedding.
    return ollama_embedding_response_data["embeddings"][0] # RUN 14.1.1.4.5 — RETURN — Access the embeddings list and return the first list of numerical values located at index 0.

 # ========================================================
    # RETURN TO THE CALLING FUNCTION
    #
    # If called by index_memory() in memory.py:
    # Return to RUN 1.6.39.11.22 and store the returned
    # embedding in ollama_embedding_result.
    # Continue to RUN 1.6.39.11.26.
    #
    # If called by embedding_choice() in Ollama mode:
    # Return to RUN 14.1.1.4, which returns the embedding,
    # model name and provider name to rank_memories().
    #
    # If called by embedding_choice() in automatic mode:
    # Return to RUN 14.1.1.12, which returns the embedding,
    # model name and provider name to rank_memories().
    #
    # If a RequestException occurs during generation:
    # index_memory() handles it at RUN 1.6.39.11.23.
    # embedding_choice() does not catch Ollama exceptions.
    # ========================================================


# ============================================================
# SELECT THE EMBEDDING PROVIDER
# This function determines which embedding provider JARVIS
# uses to convert the user's current message into numbers
# before searching his stored memories.
#
# The embedding_provider setting in config.py determines
# which of the following options JARVIS uses:
#
# "openai" — Generate the embedding using OpenAI.
# "ollama" — Generate the embedding locally using Ollama.
# "auto"   — Attempt OpenAI first and switch to Ollama
#            if OpenAI returns None or a request error occurs.
#
# This function returns three pieces of information:
#
# 1. The generated embedding or None.
# 2. The name of the embedding model.
# 3. The name of the embedding provider.
#
# rank_memories() needs the model and provider names so it
# can retrieve compatible embeddings from SQLite.
#
# When rank_memories() in memory.py calls embedding_choice()
# at RUN 14.1.1, execution begins at RUN 14.1.1.1.
# ============================================================



def embedding_choice(text):  # RUN 1.6.4.6 — DEFINE — Define the function responsible for selecting an embedding provider. Skip its body during startup, finish loading embedding.py, return to memory.py at RUN 1.6.4 and continue to RUN 1.6.5.
    if embedding_provider == "openai": # RUN 14.1.1.1 — CHECK — Determine whether OpenAI is selected as the embedding provider. If True, continue to RUN 14.1.1.2. Otherwise, skip to RUN 14.1.1.3.
        return openai_embedding(text), openai_embedding_model, "openai"  # RUN 14.1.1.2 — CALL AND RETURN — Pass the user's message into openai_embedding() at RUN 14.1.1.2.1. Return the resulting embedding or None, OpenAI model name and provider name to rank_memories() in memory.py at RUN 14.1.1. Continue to RUN 14.1.2.

    elif embedding_provider == "ollama": # RUN 14.1.1.3 — CHECK — Determine whether Ollama is selected as the embedding provider. If True, continue to RUN 14.1.1.4. Otherwise, skip to RUN 14.1.1.5.
        return ollama_embedding(text), ollama_embedding_model, "ollama" # RUN 14.1.1.4 — CALL AND RETURN — Pass the user's message into ollama_embedding() at RUN 14.1.1.4.1. Return the generated embedding, Ollama model name and provider name to rank_memories() in memory.py at RUN 14.1.1. Continue to RUN 14.1.2.

    # ========================================================
    # AUTOMATIC EMBEDDING PROVIDER SELECTION
    # Attempt to generate the user's embedding using OpenAI.
    # If OpenAI is unavailable, attempt to generate the
    # embedding locally using Ollama.
    #
    # This allows JARVIS to continue searching his stored
    # memories when an internet connection is unavailable,
    # provided Ollama and its local embeddings are available.
    # ========================================================

    elif embedding_provider == "auto": # RUN 14.1.1.5 — CHECK — Determine whether automatic embedding selection is enabled. If True, continue to RUN 14.1.1.6. Otherwise, finish the function and automatically return None.

        # ====================================================
        # ATTEMPT TO GENERATE AN OPENAI EMBEDDING
        # Handle communication failures so JARVIS can attempt
        # to use the local embedding provider instead.
        # ====================================================
        try: # RUN 14.1.1.6 — TRY — Attempt to generate an OpenAI embedding at RUN 14.1.1.7. If a RequestException occurs, skip to RUN 14.1.1.8. Otherwise, skip the exception block and continue to RUN 14.1.1.11.
            embedding_result = openai_embedding(text) # RUN 14.1.1.7 — CALL — Pass the user's message into openai_embedding() at RUN 14.1.1.2.1 and store the returned embedding or None in embedding_result. Continue to RUN 14.1.1.11 if the call finishes normally.
        except requests.exceptions.RequestException as err: # RUN 14.1.1.8 — EXCEPTION — Catch a communication error involving OpenAI and store the exception details in err. Continue to RUN 14.1.1.9.
            embedding_result = None   # RUN 14.1.1.9 — ASSIGN — Store None to indicate that OpenAI failed to generate an embedding so JARVIS knows to attempt Ollama.
            print("Error occurred while fetching embedding") # RUN 14.1.1.10 — DISPLAY — Display an error message informing the user that OpenAI embedding generation encountered a communication problem.

            # ====================================================
            # DETERMINE WHETHER OLLAMA IS NEEDED
            # OpenAI may return None because the API key is missing
            # or embedding_result may have been assigned None
            # because a communication error occurred.
            #
            # In either situation, attempt to generate the
            # embedding locally using Ollama.
            # ====================================================

        if embedding_result == None:   # RUN 14.1.1.11 — CHECK — Determine whether OpenAI failed to provide an embedding. If True, continue to RUN 14.1.1.12. Otherwise, skip to RUN 14.1.1.13.
            return ollama_embedding(text), ollama_embedding_model, "ollama"  # RUN 14.1.1.12 — CALL AND RETURN — Pass the user's message into ollama_embedding() at RUN 14.1.1.4.1. Return the local embedding, Ollama model name and provider name to rank_memories() in memory.py at RUN 14.1.1. Continue to RUN 14.1.2.
        return embedding_result, openai_embedding_model, "openai" # RUN 14.1.1.13 — RETURN — Return the previously generated OpenAI embedding, model name and provider name to rank_memories() in memory.py at RUN 14.1.1 without generating another embedding. Continue to RUN 14.1.2.


# ============================================================
# RETURN TO THE MEMORY PROGRAM
#
# DURING STARTUP
# After defining embedding_choice() at RUN 1.6.4.6,
# finish loading embedding.py, return to memory.py
# at RUN 1.6.4 and continue to RUN 1.6.5.
#
# DURING MEMORY INDEXING
# openai_embedding() and ollama_embedding() return their
# generated embeddings directly to index_memory() so
# JARVIS can verify and save them in SQLite.
#
# DURING MEMORY RETRIEVAL
# embedding_choice() returns three values to rank_memories()
# in memory.py at RUN 14.1.1.
#
# user_message_embedding — The generated embedding.
# model                  — The selected embedding model.
# provider               — The selected embedding provider.
#
# Continue to RUN 14.1.2 to determine whether an embedding
# was successfully generated.
# ============================================================
