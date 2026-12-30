# ============================================================
# INTERNET PROGRAM
# This file allows JARVIS to retrieve information from the
# internet using the Tavily search API.
#
# This file is responsible for:
# 1. Retrieving the Tavily API key.
# 2. Preparing the internet search request.
# 3. Sending the request to Tavily.
# 4. Checking for HTTP errors.
# 5. Retrieving and returning search results to brain.py.
#
# During normal JARVIS startup, execution enters internet.py
# when brain.py reaches RUN 1.5.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Import the libraries needed to communicate with Tavily
# and retrieve the API key from the computer's environment
# variables.
# ============================================================

import requests   # RUN 1.5.1 — IMPORT — Import requests so web_search() can send HTTP requests to Tavily using requests.post().
import os # RUN 1.5.2 — IMPORT — Import os so web_search() can retrieve the Tavily API key from the computer's environment variables.

# ============================================================
# PREPARE THE INTERNET SEARCH
# Retrieve the Tavily API key and prepare a dictionary
# containing the search words supplied by the AI.
#
# When think() in brain.py calls web_search() at RUN 14.23,
# the search words stored in search_words are passed into
# the search_term parameter.
#
# Execution then begins at RUN 14.23.1.
# ============================================================

def web_search(search_term): # RUN 1.5.3 — DEFINE — Define the function responsible for searching the internet using Tavily. Skip its body during startup, return to brain.py at RUN 1.5 and continue to RUN 1.6.
    url =  "https://api.tavily.com/search" # RUN 14.23.1 — ASSIGN — Store Tavily's API address so requests.post() knows where to send the internet search request.
    api_key = os.environ['TAVILY_API_KEY']  # RUN 14.23.2 — RETRIEVE — Retrieve the Tavily API key from the computer's environment variables. If found, continue to RUN 14.23.3. Otherwise, raise a KeyError.
    search_request = {"query": search_term,   # RUN 14.23.3 — ASSIGN — Create a dictionary containing the search words received from think() in brain.py.
                      "max_results": 3} # Request a maximum of three search results from Tavily.
    headers={"authorization": "Bearer " + api_key} # RUN 14.23.4 — ASSIGN — Create a dictionary containing the API key so Tavily can verify that JARVIS has permission to use its search service.

    # ========================================================
    # SEND THE INTERNET SEARCH REQUEST
    # Send the search words and authentication information
    # to Tavily, wait for its response and check whether
    # an HTTP error occurred.
    # ========================================================

    search_response = requests.post(url, json=search_request, headers=headers)   # RUN 14.23.5 — CALL — Send the search request as JSON along with the authentication headers to Tavily, wait for its response and store it in search_response.
    search_response.raise_for_status() # RUN 14.23.6 — CHECK — Determine whether Tavily returned an HTTP client or server error. If an error occurred, raise an exception. Otherwise, continue to RUN 14.23.7.

    # ========================================================
    # RETRIEVE AND RETURN THE SEARCH RESULTS
    # Tavily returns additional information alongside its
    # search results. Convert the response into a Python
    # dictionary and retrieve only the search results.
    # ========================================================

    search_response_data = search_response.json() # RUN 14.23.7 — CONVERT — Convert Tavily's JSON response into a Python dictionary so JARVIS can retrieve the individual search results.

    return search_response_data["results"] # RUN 14.23.8 — RETURN — Retrieve the list of search results and return it to think() in brain.py at RUN 14.23, where it is stored in search_results. Continue to RUN 14.24.

# ============================================================
# RETURN TO THE BRAIN PROGRAM
#
# During startup:
# Return to brain.py at RUN 1.5 and continue to RUN 1.6.
#
# During an internet search:
# Return to think() in brain.py at RUN 14.23 and continue
# to RUN 14.24, where JARVIS begins preparing the search
# results to send back to the AI.
# ============================================================
