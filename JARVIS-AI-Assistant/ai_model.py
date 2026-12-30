# ============================================================
# AI MODEL PROGRAM
# This file controls how JARVIS communicates with the selected
# AI provider.
#
# This file is responsible for:
# 1. Selecting the appropriate AI provider.
# 2. Preparing requests for Ollama and OpenAI.
# 3. Retrieving the OpenAI API key.
# 4. Converting messages and tool requests between formats.
# 5. Managing OpenAI conversation continuity.
# 6. Sending requests and receiving AI responses.
# 7. Returning responses in a format JARVIS understands.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Execution enters ai_model.py when brain.py reaches RUN 1.3.
# ============================================================

import requests  # RUN 1.3.1 — IMPORT — Import requests so JARVIS can send HTTP requests to OpenAI and Ollama using requests.post().
import os  # RUN 1.3.2 — IMPORT — Import os so JARVIS can retrieve the OpenAI API key using os.environ.get().
import json # RUN 1.3.3 — IMPORT — Import json so JARVIS can convert tool arguments between Python values and JSON text.
from config import ollama_url, ai_provider, ollama_model, openai_model, openai_api_url, openai_responses_api_url, search_provider, openai_conversation_enabled # RUN 1.3.4 — IMPORT — Enter config.py at RUN 1.3.4.1 and retrieve the selected providers, models, API addresses and conversation settings. Return to ai_model.py and continue to RUN 1.3.5.
import copy # RUN 1.3.5 — IMPORT — Import copy so communicate_with_openai() can create independent copies of conversation messages using copy.deepcopy().




# ============================================================
# COMMUNICATE WITH OLLAMA
# Send the prepared request to the locally running Ollama
# service and retrieve its response.
#
# Called by communicate_with_ai() at RUN 14.18.2.
# ============================================================

def communicate_with_ollama(jarvis_data): # RUN 1.3.6 — DEFINE — Define communicate_with_ollama() without executing its body. Continue to RUN 1.3.7.
        jarvis_data["model"]=ollama_model # RUN 14.18.2.1 — ASSIGN — Add the Ollama model name selected in config.py to the request dictionary.
        ai_response = requests.post(ollama_url, json=jarvis_data, timeout=160)  # RUN 14.18.2.2 — CALL — Use requests.post() to send jarvis_data to Ollama's local address and store its HTTP response in ai_response.
        json_ai_response = ai_response.json()  # RUN 14.18.2.3 — ASSIGN — Use .json() to convert Ollama's JSON response into a Python dictionary.
        return json_ai_response  # RUN 14.18.2.4 — RETURN — Return the response dictionary to communicate_with_ai() at RUN 14.18.2, which returns it to the original calling function.

# ============================================================
# COMMUNICATE WITH OPENAI — CHAT COMPLETIONS API
# Convert JARVIS's request into the format required by
# OpenAI's Chat Completions API.
#
# Called by communicate_with_ai() at RUN 14.18.6.
# ============================================================

def communicate_with_openai(jarvis_data): # RUN 1.3.7 — DEFINE — Define communicate_with_openai() without executing its body. Continue to RUN 1.3.8.
    openai_api_key = os.environ.get("OPENAI_API_KEY")    # RUN 14.18.6.1 — ASSIGN — Use os.environ.get() to retrieve the OpenAI API key from the computer's environment variables.
    if not openai_api_key:  # RUN 14.18.6.2 — CHECK — Check whether the API key is missing or empty. If True, continue to RUN 14.18.6.3. If False, skip to RUN 14.18.6.4.
        raise ValueError("OpenAI API key not set")  # RUN 14.18.6.3 — RAISE — Stop the current request and report that the required OpenAI API key is unavailable.

    # ========================================================
    # PREPARE THE OPENAI REQUEST
    # Create an independent copy of the original messages
    # so converting them does not modify JARVIS's original
    # conversation information.
    # ========================================================

    openai_request_data = {"model": openai_model, # RUN 14.18.6.4 — ASSIGN — Create a request dictionary containing the OpenAI model selected in config.py.
                           "messages": copy.deepcopy(jarvis_data["messages"])}   # Use copy.deepcopy() to independently copy the messages and their nested dictionaries and lists.
    tool_call_id = None # RUN 14.18.6.5 — ASSIGN — Store None until a tool request ID is found in the conversation messages.

    # ========================================================
    # CONVERT TOOL CALLS FOR OPENAI
    # A tool call is a request from the AI asking JARVIS
    # to perform a task, such as searching the internet.
    #
    # JARVIS stores tool arguments as Python dictionaries,
    # while OpenAI expects them as JSON-formatted strings.
    # This section converts existing tool calls without
    # actually executing the requested tools.
    # ========================================================

    for message in openai_request_data["messages"]:  # RUN 14.18.6.6 — LOOP — Retrieve each message from the copied conversation history. Continue to RUN 14.18.6.7 for each message. Once finished, continue to RUN 14.18.6.16.
        if "tool_calls" in message and message["tool_calls"]: # RUN 14.18.6.7 — CHECK — Determine whether the message contains at least one requested function. If True, continue to RUN 14.18.6.8. Otherwise, skip to RUN 14.18.6.12.
            tool_call_id = message["tool_calls"][0]["id"]  # RUN 14.18.6.8 — ASSIGN — Retrieve the first tool request's unique ID so its results can be matched to the original request.
            for tool_call in message["tool_calls"]:    # RUN 14.18.6.9 — LOOP — Retrieve each requested function from the message's tool_calls list. Continue to RUN 14.18.6.10 for each function. Once finished, continue to RUN 14.18.6.12.
                tool_arguments = tool_call["function"]["arguments"]  # RUN 14.18.6.10 — RETRIEVE — Retrieve the arguments supplied by the AI for the requested function, such as the search words for an internet search.
                tool_call["function"]["arguments"] = json.dumps(tool_arguments) # RUN 14.18.6.11 — CONVERT — Convert the arguments from a Python dictionary into JSON text so OpenAI can read them.

                # Return to RUN 14.18.6.9 to process the next requested function.
                # Once all requested functions have been processed,
                # continue to RUN 14.18.6.12.

                # ========================================================
                # CONNECT THE TOOL RESULTS TO THE ORIGINAL REQUEST
                # When JARVIS finishes an internet search, OpenAI needs
                # to know which search request the results belong to.
                # ========================================================

        if message["role"] == "tool" and tool_call_id: # RUN 14.18.6.12 — CHECK — Determine whether the message contains function results and an original request ID is available. If True, continue to RUN 14.18.6.13. Otherwise, return to RUN 14.18.6.6.
            message["tool_call_id"] = tool_call_id  # RUN 14.18.6.13 — ASSIGN — Attach the original request ID to the results so OpenAI knows which request they belong to.
            message.pop("tool_name", None) # RUN 14.18.6.14 — REMOVE — Remove the tool's name because OpenAI identifies the request using its ID.
            openai_request_data["tool_choice"] = "none" # RUN 14.18.6.15 — ASSIGN — Prevent OpenAI from requesting another tool so it can answer using the results already provided.

            # Return to RUN 14.18.6.6 to process the next message.
            # Once all messages have been processed, continue to RUN 14.18.6.16.

            # ============================================================
            # CONFIGURE THE RESPONSE FORMAT
            # When JARVIS is identifying information worth remembering,
            # he needs OpenAI to return information in JSON format.
            # ============================================================

    if "format" in jarvis_data and jarvis_data["format"] == "json": # RUN 14.18.6.16 — CHECK — Determine whether the original request specifies JSON output. If True, continue to RUN 14.18.6.17. Otherwise, skip to RUN 14.18.6.18.
        openai_request_data["response_format"] = {"type": "json_object"} # RUN 14.18.6.17 — ASSIGN — Tell OpenAI to return a JSON object that JARVIS can convert into a Python dictionary.

    # ============================================================
    # PROVIDE OPENAI WITH AVAILABLE TOOLS
    # Give OpenAI descriptions of the functions JARVIS can
    # perform, such as searching the internet.
    # ============================================================

    if "tools" in jarvis_data:  # RUN 14.18.6.18 — CHECK — Determine whether JARVIS included tools in the original request. If True, continue to RUN 14.18.6.19. Otherwise, skip to RUN 14.18.6.21.
         openai_request_data["tools"] = jarvis_data["tools"]  # RUN 14.18.6.19 — ASSIGN — Add the available tools and their descriptions to the request being prepared for OpenAI.
         openai_request_data["parallel_tool_calls"] = False  # RUN 14.18.6.20 — ASSIGN — Prevent OpenAI from requesting multiple functions at the same time.
    openai_request_data["reasoning_effort"] = "none" # RUN 14.18.6.21 — ASSIGN — Request that OpenAI use no additional reasoning effort when generating its response.

    # ============================================================
    # PREPARE AND SEND THE REQUEST TO OPENAI
    # Provide the API key, send the prepared information
    # and wait for OpenAI to return a response.
    # ============================================================

    openai_headers ={"Authorization": "Bearer " + openai_api_key,   # RUN 14.18.6.22 — ASSIGN — Create a dictionary containing the API key so OpenAI can verify JARVIS has permission to use its service.
                     "Content-Type": "application/json"}  # Inform OpenAI that the information being sent is formatted as JSON.
    openai_response = requests.post(openai_api_url, json=openai_request_data, headers=openai_headers, timeout=160) # RUN 14.18.6.23 — CALL — Send the prepared request and authentication information to OpenAI's Chat Completions API, wait for its response and store it in openai_response.

    openai_response.raise_for_status() # RUN 14.18.6.24 — CHECK — Determine whether OpenAI returned an HTTP client or server error. If an error occurred, raise an exception. Otherwise, continue to RUN 14.18.6.25.
    json_openai_response = openai_response.json() # RUN 14.18.6.25 — CONVERT — Convert OpenAI's JSON response into a Python dictionary so JARVIS can retrieve individual pieces of information.

    # ============================================================
    # RETRIEVE OPENAI'S MESSAGE
    # OpenAI returns additional information alongside its answer.
    # Navigate through the response to retrieve the message
    # containing the answer or requested function.
    # ============================================================


    openai_choices = json_openai_response["choices"] # RUN 14.18.6.26 — RETRIEVE — Retrieve the list of possible responses generated by OpenAI.
    openai_first_choice = openai_choices[0] # RUN 14.18.6.27 — RETRIEVE — Retrieve the first response from the list using index 0.
    openai_message = openai_first_choice["message"]  # RUN 14.18.6.28 — RETRIEVE — Retrieve the dictionary containing OpenAI's answer or requested function.

    # ============================================================
    # CONVERT RETURNED FUNCTION ARGUMENTS
    # OpenAI returns function arguments as JSON text.
    # Convert them into Python objects so brain.py can retrieve
    # individual values, such as the words to search for.
    # ============================================================

    if "tool_calls" in openai_message and openai_message["tool_calls"]: # RUN 14.18.6.29 — CHECK — Determine whether the tool_calls key exists and contains at least one requested function. If True, continue to RUN 14.18.6.30. Otherwise, skip to RUN 14.18.6.35.
        openai_tools_calls = openai_message["tool_calls"]  # RUN 14.18.6.30 — RETRIEVE — Retrieve the list of functions OpenAI has requested JARVIS to perform.
        for tool_call in openai_tools_calls: # RUN 14.18.6.31 — LOOP — Retrieve each requested function one at a time and store it in tool_call. Continue to RUN 14.18.6.32 for each function. Once finished, continue to RUN 14.18.6.35.
            tool_function = tool_call["function"] # RUN 14.18.6.32 — RETRIEVE — Retrieve the nested dictionary containing the requested function's name and arguments.
            tool_arguments = tool_function["arguments"]   # RUN 14.18.6.33 — RETRIEVE — Retrieve the arguments supplied by OpenAI for the requested function, such as the search words for an internet search.
            tool_function["arguments"] = json.loads(tool_arguments) # RUN 14.18.6.34 — CONVERT — Convert the JSON arguments into a Python object, normally a dictionary, and replace the original JSON string.

            # Return to RUN 14.18.6.31 to process the next requested function.
            # Once all requested functions have been processed,
            # exit the loop and continue to RUN 14.18.6.35.

            # ============================================================
            # REMOVE EMPTY FUNCTION REQUESTS
            # If OpenAI provided an answer without requesting a
            # function, remove the unnecessary tool_calls key.
            # ============================================================

    if not openai_message.get("tool_calls"):  # RUN 14.18.6.35 — CHECK — Determine whether the tool_calls key is missing or empty. If True, continue to RUN 14.18.6.36. Otherwise, skip to RUN 14.18.6.37.
        openai_message.pop("tool_calls", None)  # RUN 14.18.6.36 — REMOVE — Remove the empty tool_calls key. If the key does not exist, return None instead of raising an error.
    # ============================================================
    # RETURN THE COMPLETED OPENAI MESSAGE
    # Return the prepared response to the function responsible
    # for selecting JARVIS's AI provider.
    # ============================================================
    return {"message": openai_message}   # RUN 14.18.6.37 — RETURN — Return a dictionary containing OpenAI's message to communicate_with_ai() at RUN 14.18.6, which returns it to the original calling function.

# ============================================================
# OPENAI RESPONSES API
# This function communicates with OpenAI's Responses API.
#
# This function is responsible for:
# 1. Retrieving the OpenAI API key.
# 2. Preparing messages for OpenAI.
# 3. Continuing previous conversations.
# 4. Preparing function requests and results.
# 5. Configuring internet search and JSON responses.
# 6. Sending requests to OpenAI.
# 7. Converting OpenAI's response into a format JARVIS uses.
# 8. Returning the completed message and response ID.
# ============================================================


def communicate_with_openai_responses(jarvis_data):  # RUN 1.3.8 — DEFINE — Define the function responsible for communicating with OpenAI's Responses API. Skip its body during startup and continue to RUN 1.3.9.
    openai_api_key = os.environ.get("OPENAI_API_KEY") # RUN 14.18.5.1 — RETRIEVE — Retrieve the OpenAI API key from the computer's environment variables or return None if it does not exist.
    if not openai_api_key:  # RUN 14.18.5.2 — CHECK — Determine whether the API key is missing or empty. If True, continue to RUN 14.18.5.3. Otherwise, skip to RUN 14.18.5.4.
        raise ValueError("OpenAI API key not set")  # RUN 14.18.5.3 — RAISE — Stop the function and raise an exception explaining that the OpenAI API key is missing.

    # ============================================================
    # PREPARE THE OPENAI REQUEST
    # Create a dictionary that will hold the selected AI model
    # and the information JARVIS wants to send to OpenAI.
    # ============================================================

    openai_request_data = {"model": openai_model,  # RUN 14.18.5.4 — ASSIGN — Create the request dictionary and include the OpenAI model selected in config.py.
                           "input": []} # Create an empty list to hold messages, function requests and tool results.

    # ============================================================
    # CONTINUE A PREVIOUS OPENAI CONVERSATION
    # The previous response ID allows OpenAI to identify
    # where the conversation between JARVIS and the user
    # previously left off.
    # ============================================================

    if "previous_response_id" in jarvis_data: # RUN 14.18.5.5 — CHECK — Determine whether JARVIS supplied a previous response ID. If True, continue to RUN 14.18.5.6. Otherwise, skip to RUN 14.18.5.7.
        openai_request_data["previous_response_id"] = jarvis_data["previous_response_id"] # RUN 14.18.5.6 — ASSIGN — Add the previous response ID to the request so OpenAI can continue the existing conversation.

    # ============================================================
    # PREPARE TO PROCESS MESSAGES
    # Create temporary variables to keep track of requested
    # functions and additional messages needed after a
    # function has finished executing.
    # ============================================================

    tool_call_id = None   # RUN 14.18.5.7 — ASSIGN — Create a variable to hold the ID of a function requested by OpenAI. Start with None because no function request has been found yet.

    followup_message = None  # RUN 14.18.5.8 — ASSIGN — Create a variable to temporarily hold a message that may need to be added after the function's results.

    for message in jarvis_data["messages"]:  # RUN 14.18.5.9 — LOOP — Retrieve each message supplied by JARVIS and store it in message. Continue to RUN 14.18.5.10 for each message. Once finished, continue to RUN 14.18.5.29.

        # ========================================================
        # IDENTIFY A REQUESTED FUNCTION
        # Determine whether the current message contains a
        # request for JARVIS to perform a function, such as
        # searching the internet.
        # ========================================================

        if "tool_calls" in message and message["tool_calls"]: # RUN 14.18.5.10 — CHECK — Determine whether the message contains at least one requested function. If True, continue to RUN 14.18.5.11. Otherwise, skip to RUN 14.18.5.20.
            tool_call_id = message["tool_calls"][0]["id"]  # RUN 14.18.5.11 — RETRIEVE — Retrieve the ID of the first function request so OpenAI can match it with the results JARVIS returns.

            # ====================================================
            # RESTORE THE ORIGINAL OPENAI REQUEST AND RESPONSE
            # Check whether JARVIS previously saved the information
            # sent to OpenAI and the information OpenAI returned.
            #
            # Reusing this information allows OpenAI to continue
            # processing its original function request.
            # ====================================================

            if "original_openai_input" in message and "original_openai_output" in message: # RUN 14.18.5.12 — CHECK — Determine whether both the original OpenAI input and output were saved. If True, continue to RUN 14.18.5.13. Otherwise, skip to RUN 14.18.5.16.
                openai_request_data["input"] = message["original_openai_input"] + message["original_openai_output"] # RUN 14.18.5.13 — COMBINE — Combine the original list of information JARVIS sent to OpenAI with the list of information OpenAI returned.
                followup_message = jarvis_data["messages"][0]  # RUN 14.18.5.14 — ASSIGN — Temporarily store the first message supplied by JARVIS so it can be added after the function's results.
                continue # RUN 14.18.5.15 — CONTINUE — Skip the remaining code for this message because the original function request has already been restored. Return to RUN 14.18.5.9.

                # ====================================================
                # REBUILD THE FUNCTION REQUEST
                # If the original OpenAI input and output were
                # unavailable, rebuild the function request using
                # the information stored by JARVIS.
                # ====================================================

            tool_name = message["tool_calls"][0]["function"]["name"] # RUN 14.18.5.16 — RETRIEVE — Retrieve the name of the requested function, such as web_search.
            tool_arguments = message["tool_calls"][0]["function"]["arguments"]  # RUN 14.18.5.17 — RETRIEVE — Retrieve the arguments supplied by the AI for the requested function, such as the search words for an internet search.
            converted_tool_call = {"type": "function_call",   # RUN 14.18.5.18 — ASSIGN — Create a dictionary describing the function OpenAI requested JARVIS to perform.
                                    "call_id": tool_call_id, # Include the ID that connects the function request to its results.
                                    "name": tool_name, # Include the name of the requested function.
                                    "arguments": json.dumps(tool_arguments)} # Convert the function's arguments into JSON text.
            openai_request_data["input"].append(converted_tool_call) # RUN 14.18.5.19 — APPEND — Add the converted function request to the information being sent to OpenAI. Return to RUN 14.18.5.9.

            # ========================================================
            # PREPARE THE FUNCTION RESULTS
            # Determine whether the current message contains
            # information returned by a function JARVIS performed,
            # such as the results of an internet search.
            # ========================================================

        elif message["role"] == "tool" and tool_call_id: # RUN 14.18.5.20 — CHECK — Determine whether the message contains function results and an original request ID is available. If True, continue to RUN 14.18.5.21. Otherwise, skip to RUN 14.18.5.26.
            converted_tool_result = {"type": "function_call_output", # RUN 14.18.5.21 — ASSIGN — Create a dictionary identifying this information as the results of a requested function.
                                      "call_id": tool_call_id, # Include the ID of the function request these results belong to.
                                      "output": message["content"]}  # Include the actual results returned by the function.
            openai_request_data["input"].append(converted_tool_result)  # RUN 14.18.5.22 — APPEND — Add the function's results to the information being prepared for OpenAI.
            if followup_message is not None: # RUN 14.18.5.23 — CHECK — Determine whether a message was temporarily stored at RUN 14.18.5.14. If True, continue to RUN 14.18.5.24. Otherwise, skip to RUN 14.18.5.25.
                openai_request_data["input"].append(followup_message)  # RUN 14.18.5.24 — APPEND — Add the previously stored message after the function's results.
            openai_request_data["tool_choice"] = "none" # RUN 14.18.5.25 — ASSIGN — Prevent OpenAI from requesting another function so it can answer using the results provided. Return to RUN 14.18.5.9.

        # ========================================================
        # PREPARE AN ORDINARY MESSAGE
        # Process messages containing conversation text or
        # instructions when the message contains neither a
        # function request nor matching function results.
        # ========================================================


        else: # RUN 14.18.5.26 — CONDITIONAL — Execute this block when the conditions at RUN 14.18.5.10 and RUN 14.18.5.20 are both False.
            converted_ordinary_message = {"role": message["role"], # RUN 14.18.5.27 — ASSIGN — Create a dictionary identifying who supplied the message, such as the user or assistant.
                                          "content": message["content"]}  # Include the actual words contained in the message.
            openai_request_data["input"].append(converted_ordinary_message)  # RUN 14.18.5.28 — APPEND — Add the prepared message to the list of information being sent to OpenAI.

            # Return to RUN 14.18.5.9 to process the next message.
            # Once all messages have been processed, exit the loop
            # and continue to RUN 14.18.5.29.

            # ============================================================
            # CONFIGURE THE RESPONSE FORMAT
            # Request JSON when JARVIS needs structured information,
            # such as new facts to save in his knowledge base.
            # ============================================================

    if "format" in jarvis_data and jarvis_data["format"] == "json":  # RUN 14.18.5.29 — CHECK — Determine whether the original request specifies JSON output. If True, continue to RUN 14.18.5.30. Otherwise, skip to RUN 14.18.5.31.
        openai_request_data["text"] = {"format": {"type": "json_object"}} # RUN 14.18.5.30 — ASSIGN — Tell OpenAI to return a JSON object that JARVIS can convert into a Python dictionary.

        # ============================================================
        # PREPARE THE AVAILABLE TOOLS
        # Convert JARVIS's tool descriptions into the format
        # required by OpenAI's Responses API.
        # ============================================================

    if "tools" in jarvis_data: # RUN 14.18.5.31 — CHECK — Determine whether JARVIS included tools in the original request. If True, continue to RUN 14.18.5.32. Otherwise, skip to RUN 14.18.5.42.
        openai_request_data["tools"] = [] # RUN 14.18.5.32 — ASSIGN — Create an empty list to hold the tools OpenAI will be allowed to use.
        for original_tool_definition in jarvis_data["tools"]:  # RUN 14.18.5.33 — LOOP — Retrieve each tool's description and instructions one at a time. Continue to RUN 14.18.5.34 for each tool. Once finished, continue to RUN 14.18.5.38.
            if search_provider == "openai" and original_tool_definition["function"]["name"] == "web_search":  # RUN 14.18.5.34 — CHECK — Determine whether OpenAI's built-in search is selected and the current tool is JARVIS's web_search() function. If True, continue to RUN 14.18.5.35. Otherwise, skip to RUN 14.18.5.36.
                continue # RUN 14.18.5.35 — CONTINUE — Skip JARVIS's web_search() function because OpenAI will perform the internet search itself. Return to RUN 14.18.5.33.
            converted_tool_definition = {"type": "function", # RUN 14.18.5.36 — ASSIGN — Create a dictionary describing a function OpenAI can request JARVIS to perform.
                                         "name": original_tool_definition["function"]["name"], # Include the function's name.
                                         "description": original_tool_definition["function"]["description"],  # Explain what the function does and when OpenAI should request it.
                                         "parameters": original_tool_definition["function"]["parameters"]} # Describe the arguments the function accepts.
            openai_request_data["tools"].append(converted_tool_definition)  # RUN 14.18.5.37 — APPEND — Add the converted function description to OpenAI's list of available tools.

            # Return to RUN 14.18.5.33 to process the next tool.
            # Once all tools have been processed, exit the loop
            # and continue to RUN 14.18.5.38.

            # ========================================================
            # ENABLE OPENAI'S BUILT-IN INTERNET SEARCH
            # Allow OpenAI to search the internet directly when
            # selected as the search provider in config.py.
            # ========================================================

        if search_provider == "openai":   # RUN 14.18.5.38 — CHECK — Determine whether OpenAI is selected as JARVIS's internet search provider. If True, continue to RUN 14.18.5.39. Otherwise, skip to RUN 14.18.5.41.
            openai_websearch = {"type": "web_search"}  # RUN 14.18.5.39 — ASSIGN — Create a dictionary identifying OpenAI's built-in internet search tool.
            openai_request_data["tools"].append(openai_websearch) # RUN 14.18.5.40 — APPEND — Add OpenAI's built-in internet search to the list of available tools.

        openai_request_data["parallel_tool_calls"] = False  # RUN 14.18.5.41 — ASSIGN — Prevent OpenAI from requesting multiple functions at the same time.

        # ============================================================
        # PREPARE AND SEND THE REQUEST TO OPENAI
        # Provide the API key, send the prepared information
        # and wait for OpenAI to return a response.
        # ============================================================

    openai_request_data["reasoning"] = {"effort": "low"}   # RUN 14.18.5.42 — ASSIGN — Request that OpenAI use a low amount of reasoning effort when processing the request.
    openai_request_data["include"] = ["reasoning.encrypted_content"]  # RUN 14.18.5.43 — ASSIGN — Ask OpenAI to include encrypted reasoning information that JARVIS can send back during a follow-up request.
    openai_headers = {"Authorization": "Bearer " + openai_api_key, # RUN 14.18.5.44 — ASSIGN — Create a dictionary containing the API key so OpenAI can verify JARVIS has permission to use its service.
                      "Content-Type": "application/json"} # Inform OpenAI that the information being sent is formatted as JSON.



    openai_response = requests.post(openai_responses_api_url, json=openai_request_data, headers=openai_headers, timeout=160) # RUN 14.18.5.45 — CALL — Send the prepared request and authentication information to OpenAI's Responses API, wait for its response and store it in openai_response.

    openai_response.raise_for_status() # RUN 14.18.5.46 — CHECK — Determine whether OpenAI returned an HTTP client or server error. If an error occurred, raise an exception. Otherwise, continue to RUN 14.18.5.47.
    json_openai_response = openai_response.json() # RUN 14.18.5.47 — CONVERT — Convert OpenAI's JSON response into a Python dictionary so JARVIS can retrieve individual pieces of information.

    # ============================================================
    # RETRIEVE OPENAI'S RESPONSE
    # Separate the information OpenAI generated from the ID
    # JARVIS can use to continue the conversation later.
    # ============================================================

    openai_output = json_openai_response["output"] # RUN 14.18.5.48 — RETRIEVE — Retrieve the list containing OpenAI's messages, function requests and other generated information.
    openai_response_id = json_openai_response["id"] # RUN 14.18.5.49 — RETRIEVE — Retrieve the unique ID assigned to this response so JARVIS can continue the conversation later.
    openai_message = {"role": "assistant", # RUN 14.18.5.50 — ASSIGN — Create a dictionary identifying the response as a message from the assistant.
                      "content": "",   # Create an empty string to hold the words generated by OpenAI.
                      "tool_calls": []} # Create an empty list to hold any functions OpenAI requests.

    # ============================================================
    # IDENTIFY THE INFORMATION RETURNED BY OPENAI
    # OpenAI can return several types of information within
    # the same response. Process each type separately.
    # ============================================================

    for response_data in openai_output: # RUN 14.18.5.51 — LOOP — Retrieve each item returned by OpenAI and store it in response_data. Continue to RUN 14.18.5.52 for each item. Once finished, continue to RUN 14.18.5.62.

        # ========================================================
        # RETRIEVE OPENAI'S ANSWER
        # Combine the individual pieces of text into the
        # complete answer JARVIS will display and speak.
        # ========================================================

        if response_data["type"] == "message": # RUN 14.18.5.52 — CHECK — Determine whether the current item contains a message from OpenAI. If True, continue to RUN 14.18.5.53. Otherwise, skip to RUN 14.18.5.56.
            for openai_message_piece in response_data["content"]: # RUN 14.18.5.53 — LOOP — Retrieve each individual piece of the message. Continue to RUN 14.18.5.54 for each piece. Once finished, return to RUN 14.18.5.51.
                if openai_message_piece["type"] == "output_text":  # RUN 14.18.5.54 — CHECK — Determine whether the current piece contains text generated by OpenAI. If True, continue to RUN 14.18.5.55. Otherwise, return to RUN 14.18.5.53.
                    openai_message["content"] += openai_message_piece["text"] # RUN 14.18.5.55 — APPEND — Add the generated words to the existing text stored in openai_message["content"].

                    # Return to RUN 14.18.5.53 to retrieve the next piece.
                    # Once the entire message has been processed,
                    # return to RUN 14.18.5.51.

                    # ========================================================
                    # RETRIEVE A REQUESTED FUNCTION
                    # Convert OpenAI's function request into the format
                    # brain.py uses to identify and execute tools.
                    # ========================================================

        elif response_data["type"] == "function_call":  # RUN 14.18.5.56 — CHECK — Determine whether OpenAI requested JARVIS to perform a function. If True, continue to RUN 14.18.5.57. Otherwise, skip to RUN 14.18.5.59.
            converted_tool_request = {"id": response_data["call_id"], # RUN 14.18.5.57 — ASSIGN — Create a dictionary containing the ID of the requested function call.
                                      "type": "function", # Identify the request as a function call.
                                      "function": {"name":response_data["name"], # # Include the name of the requested function, such as web_search.
                                                   "arguments": response_data["arguments"]}} # Include the arguments supplied by OpenAI, such as the search words for an internet search.
            openai_message["tool_calls"].append(converted_tool_request)   # RUN 14.18.5.58 — APPEND — Add the converted request to the list of functions JARVIS has been asked to perform. Return to RUN 14.18.5.51.

            # ========================================================
            # PRESERVE INFORMATION FOR A FOLLOW-UP REQUEST
            # Keep the original request and response available in
            # case JARVIS needs to send function results back to
            # OpenAI.
            # ========================================================

        elif response_data["type"] == "reasoning": # RUN 14.18.5.59 — CHECK — Determine whether OpenAI returned a reasoning item. If True, continue to RUN 14.18.5.60. Otherwise, return to RUN 14.18.5.51.
            openai_message["original_openai_output"] = openai_output # RUN 14.18.5.60 — ASSIGN — Save the complete list of information OpenAI returned so JARVIS can supply it again with the function results.
            openai_message["original_openai_input"] = openai_request_data["input"]  # RUN 14.18.5.61 — ASSIGN — Save the original information JARVIS sent to OpenAI so it can be included in a follow-up request.

            # Return to RUN 14.18.5.51 to process the next item.
            # Once all items have been processed, exit the loop
            # and continue to RUN 14.18.5.62.

        # ============================================================
        # CONVERT RETURNED FUNCTION ARGUMENTS
        # OpenAI returns function arguments as JSON text.
        # Convert them into Python objects so brain.py can retrieve
        # the information needed to perform the requested function.
        # ============================================================

    if "tool_calls" in openai_message and openai_message["tool_calls"]: # RUN 14.18.5.62 — CHECK — Determine whether the tool_calls key exists and contains at least one requested function. If True, continue to RUN 14.18.5.63. Otherwise, skip to RUN 14.18.5.68.
        openai_tools_calls = openai_message["tool_calls"]  # RUN 14.18.5.63 — RETRIEVE — Retrieve the list of functions OpenAI requested JARVIS to perform.
        for tool_call in openai_tools_calls: # RUN 14.18.5.64 — LOOP — Retrieve each requested function one at a time. Continue to RUN 14.18.5.65 for each function. Once finished, continue to RUN 14.18.5.68.
            tool_function = tool_call["function"] # RUN 14.18.5.65 — RETRIEVE — Retrieve the nested dictionary containing the requested function's name and arguments.
            tool_arguments = tool_function["arguments"] # RUN 14.18.5.66 — RETRIEVE — Retrieve the arguments supplied by OpenAI for the requested function, such as the search words for an internet search.
            tool_function["arguments"] = json.loads(tool_arguments) # RUN 14.18.5.67 — CONVERT — Convert the JSON arguments into a Python object, normally a dictionary, and replace the original JSON string.

            # Return to RUN 14.18.5.64 to process the next function.
            # Once all functions have been processed, exit the loop
            # and continue to RUN 14.18.5.68.

            # ============================================================
            # REMOVE UNNECESSARY INFORMATION
            # If OpenAI finished answering without requesting a
            # function, JARVIS no longer needs the additional information
            # collected for a potential follow-up request.
            # ============================================================

    if not openai_message.get("tool_calls"): ## RUN 14.18.5.68 — CHECK — Determine whether the tool_calls key is missing or empty. If True, continue to RUN 14.18.5.69. Otherwise, skip to RUN 14.18.5.72.
        openai_message.pop("tool_calls", None) # RUN 14.18.5.69 — REMOVE — Remove the empty list of requested functions if it exists.
        openai_message.pop("original_openai_output", None)  # RUN 14.18.5.70 — REMOVE — Remove the saved original OpenAI output because no function results need to be returned.
        openai_message.pop("original_openai_input", None) # RUN 14.18.5.71 — REMOVE — Remove the saved original input because no function results need to be returned.

        # ============================================================
        # RETURN THE COMPLETED OPENAI RESPONSE
        # Return the prepared assistant message and the response
        # ID needed to continue the conversation later.
        # ============================================================

    return {"message": openai_message, # RUN 14.18.5.72 — RETURN — Return a dictionary containing the prepared message to communicate_with_ai() at RUN 14.18.5, which returns it to the original calling function.
            "response_id": openai_response_id}  # Include OpenAI's response ID so think() in brain.py can save it for the next conversation turn.


# ============================================================
# SELECT THE AI PROVIDER
# Determine which AI service and communication method JARVIS
# should use based on the settings selected in config.py.
#
# This allows JARVIS to communicate with different AI
# providers through a single function.
# ============================================================

def communicate_with_ai(jarvis_data):   # RUN 1.3.9 — DEFINE — Define the function responsible for selecting the AI provider. Skip its body during startup, finish loading ai_model.py, return to brain.py at RUN 1.3 and continue to RUN 1.4.
    if ai_provider == "ollama":  # RUN 14.18.1 — CHECK — Determine whether Ollama is selected as the AI provider in config.py. If True, continue to RUN 14.18.2. Otherwise, skip to RUN 14.18.3.
        return communicate_with_ollama(jarvis_data) # RUN 14.18.2 — CALL AND RETURN — Pass jarvis_data to communicate_with_ollama() at RUN 14.18.2.1, wait for Ollama's response and return it to the original calling function.
    elif ai_provider == "openai":   # RUN 14.18.3 — CHECK — Determine whether OpenAI is selected as the AI provider in config.py. If True, continue to RUN 14.18.4. Otherwise, skip to RUN 14.18.7.
        if openai_model == "gpt-6.3-astra" or search_provider == "openai" or openai_conversation_enabled == True:  # RUN 14.18.4 — CHECK — Determine whether Astra, OpenAI internet search or OpenAI conversation history is selected. If any condition is True, continue to RUN 14.18.5. Otherwise, skip to RUN 14.18.6.
            return communicate_with_openai_responses(jarvis_data) # RUN 14.18.5 — CALL AND RETURN — Pass jarvis_data to communicate_with_openai_responses() at RUN 14.18.5.1, wait for the Responses API to return its answer and return it to the original calling function.
        return communicate_with_openai(jarvis_data)  # RUN 14.18.6 — CALL AND RETURN — Pass jarvis_data to communicate_with_openai() at RUN 14.18.6.1, wait for the Chat Completions API to return its answer and return it to the original calling function.
    else:   # RUN 14.18.7 — CONDITIONAL — Execute this block when the conditions at RUN 14.18.1 and RUN 14.18.3 are both False. Continue to RUN 14.18.8.
        raise ValueError("AI provider not supported") # RUN 14.18.8 — RAISE — Stop the function and raise an exception explaining that the selected AI provider is unsupported.

# ============================================================
# RETURN TO THE ORIGINAL CALLING FUNCTION
#
# communicate_with_ai() is called from multiple locations.
# Where execution continues depends on which function
# originally requested the AI response.
#
# MEMORY IDENTIFICATION
# Return to identify_knowledge() in memory.py so JARVIS
# can determine what information is worth remembering.
#
# NORMAL CONVERSATION
# Return to think() in brain.py at RUN 14.18, store the
# returned response and continue to RUN 14.19.
#
# FOLLOW-UP REQUEST AFTER AN INTERNET SEARCH
# Return to think() in brain.py at RUN 14.27, store the
# returned response and continue to RUN 14.28.
# ============================================================
