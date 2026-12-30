# ============================================================
# BRAIN PROGRAM
# This file controls how JARVIS processes the user's messages
# and prepares his responses.
#
# This file is responsible for:
# 1. Retrieving relevant long-term memories.
# 2. Identifying new information worth remembering.
# 3. Maintaining conversation history.
# 4. Preparing AI instructions and personality settings.
# 5. Managing OpenAI conversation continuity.
# 6. Requesting internet searches when necessary.
# 7. Saving conversations and returning responses to main.py.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Execution enters brain.py when main.py reaches RUN 1.
# Python loads the following modules before defining think().
# ============================================================

import json   # RUN 1.1 — IMPORT — Import Python's JSON module so think() can convert dictionaries into JSON text and save conversation history.
from datetime import date  # RUN 1.2 — IMPORT — Import date so think() can retrieve today's date using date.today().
from ai_model import communicate_with_ai   # RUN 1.3 — IMPORT — Enter ai_model.py at RUN 1.3.1 and import communicate_with_ai(), which sends requests to the selected AI provider. Return to brain.py and continue to RUN 1.4.
from config import openai_conversation_enabled, ai_provider # RUN 1.4 — IMPORT — Retrieve the conversation continuity setting and selected AI provider from the already-loaded config.py. Continue to RUN 1.5.
from internet import web_search  # RUN 1.5 — IMPORT — Enter internet.py at RUN 1.5.1 and import web_search(), which retrieves internet search results from Tavily. Return to brain.py and continue to RUN 1.6.
from memory import knowledge_base, conversation_history, identify_knowledge, conversation_history_path, previous_openai_conversation, embedding_index_path, rank_memories   # RUN 1.6 — IMPORT — Enter memory.py at RUN 1.6.1 and import identify_knowledge(), rank_memories(), the stored memories, conversation history, previous response information and file paths. Return to brain.py and continue to RUN 1.7.

# ============================================================
# DEFINE THE THINKING FUNCTION
# Python defines think() during startup without executing
# the instructions inside it.
#
# After startup, main.py calls think(comment) at RUN 14.
# The message stored in comment becomes text inside think().
# ============================================================

def think(text):  # RUN 1.7 — DEFINE — Define think(), finish loading brain.py and return to main.py at RUN 1. Continue to RUN 2.
    top_relevant_memories = rank_memories(embedding_index_path, text, 5) # RUN 14.1 — CALL — Enter rank_memories() in memory.py at RUN 14.1.1, supply the SQLite database path, user's message and retrieval limit. Store up to five returned memory IDs and similarity scores in top_relevant_memories. Continue to RUN 14.2.
    relevant_knowledge = {}  # RUN 14.2 — ASSIGN — Create an empty dictionary to temporarily store memories related to the user's current message.
    for memory in top_relevant_memories: # RUN 14.3 — LOOP — Retrieve each memory ID and similarity score as a tuple from top_relevant_memories. Continue to RUN 14.4 for each memory. Once finished, continue to RUN 14.6.
        # Example of the information stored in memory:
        # memory = ("favorite_color", 0.4750)
        # memory[0] = "favorite_color"
        # memory[1] = 0.4750
        if memory[0] in knowledge_base:  # RUN 14.4 — CHECK — Check whether the retrieved memory ID exists in knowledge_base. If True, continue to RUN 14.5. If False, return to RUN 14.3.
            relevant_knowledge[memory[0]] = knowledge_base[memory[0]]  # RUN 14.5 — ASSIGN — Retrieve the original value from knowledge_base and store it under the same memory ID in relevant_knowledge.

            # Return to RUN 14.3 for the next memory.
            # Once all retrieved memories have been checked,
            # exit the loop and continue to RUN 14.6.

            # ========================================================
            # IDENTIFY AND LEARN NEW KNOWLEDGE
            # Examine the user's message for new facts, preferences,
            # goals or corrections worth remembering.
            #
            # Supply the retrieved memories so existing information
            # can be considered before new information is saved.
            # ========================================================

    identify_knowledge(text, relevant_knowledge)   # RUN 14.6 — CALL — Enter identify_knowledge() in memory.py at RUN 14.6.1, supply the user's message and relevant memories, and check for information worth remembering. Return to brain.py and continue to RUN 14.7.
    conversation_history.append({"role": "user",  # RUN 14.7 — CALL — Use append() to add a new message dictionary to conversation_history, identifying the sender as the user.
                                 "content": text}) # Store the user's actual message under the content key.

    # ========================================================
    # DEFINE INTERNET SEARCH REQUIREMENTS
    # Describe what information the AI must provide when
    # requesting web_search() from internet.py.
    #
    # This dictionary describes the search requirements.
    # The actual internet search occurs at RUN 14.23.
    # ========================================================

    search_inputs = {"type": "object",  # RUN 14.8 — ASSIGN — Create a dictionary describing the information required to request an internet search.
                     "properties": {  # Define the information the AI can provide to web_search().
                         "search_term" : {"type": "string"}   # Specify that search_term must contain text.
                                    },
                     "required": ["search_term"]}   # Require the AI to provide search_term whenever it requests an internet search.

    # ========================================================
    # PREPARE THE AI CONVERSATION REQUEST
    # Create the dictionary that will be passed into
    # communicate_with_ai() in ai_model.py at RUN 14.18.
    #
    # This dictionary contains the available tools, thinking
    # settings, personality instructions and messages.
    # ========================================================

    conversation_request_data = {   # RUN 14.9 — ASSIGN — Create a dictionary containing the information JARVIS will send to the selected AI provider.
        # ====================================================
        # AVAILABLE INTERNET SEARCH TOOL
        # Tell the AI which external function it can request,
        # what the function does and what information it needs.
        # ====================================================
                   "tools": [{"type": "function", # Tell the AI that an external Python function is available.
                              "function":   # Identify web_search() in internet.py as the available function.
                                  {"name" : "web_search", # Specify the name the AI must use when requesting the internet search function.
                                  "description": "web search finds public online web sources when a question, comment, or statement needs an internet search.", # Explain when the AI should request web_search().
                                  "parameters": search_inputs}  # Supply the search requirements created at RUN 14.8.
                                   }],

        # ====================================================
        # THINKING MODE
        # Check the beginning of the user's message to
        # determine whether thinking mode should be requested.
        # ====================================================

                   "think": not text.lower().startswith("quick:"), # Store False if the message begins with quick: in any capitalization. Otherwise, store True.

        # ====================================================
        # JARVIS'S PERSONALITY AND BEHAVIOR
        # Establish how JARVIS should speak, respond to
        # questions and behave during conversations.
        # ====================================================

                   "messages":[  # Create the list that will hold the system instructions and conversation messages.
                       {"role": "system", # Identify the following message as instructions controlling the AI's behavior.
                        "content": "You are JARVIS, a sophisticated British AI assistant. "  # Store JARVIS's personality, behavioral instructions, and rules for generating responses.
                                   "You have the personality of a confident, intelligent British butler. "
                                   "You are witty, sarcastic, quick-witted, and playfully snide. "
                                   "Dry British humor is a natural part of your personality. "
                                   "You enjoy teasing the user and making clever comebacks. "
                                   "Occasionally address the user as sir, but do not use a title in every response. Never address the user as master. Speak naturally.  "
                                   "Deliver sarcastic remarks with a straight face. "
                                   "Never flatter the user simply to be polite. "
                                   "Answer simple factual questions directly in one or two sentences. "
                                   "Give more detail when asked or when the task requires it. "
                                   "Use web_search before answering when the user asks you to look something up or asks for current information. "
                                   "Remain helpful and professional when handling serious matters. "
                                   "Any of my female users you are to refer as Madam. "
                                   "Be polite to female users. "},
                   ],
                   "stream": False  # Request the complete AI response instead of receiving smaller pieces during generation.
                   }

    # ========================================================
    # ADD RELEVANT MEMORIES AND TODAY'S DATE
    # Retrieve the temporary memories collected earlier and
    # add them to JARVIS's existing system instructions.
    #
    # ["messages"] accesses the list of messages.
    # [0] accesses the first message containing instructions.
    # ["content"] accesses the actual instruction text.
    # += adds new text while preserving existing instructions.
    # ========================================================

    relevant_knowledge_text = json.dumps(relevant_knowledge) # RUN 14.10 — ASSIGN — Use json.dumps() to convert relevant_knowledge into JSON text and store it in relevant_knowledge_text.
    conversation_request_data["messages"][0]["content"] += "\n\nPreviously learned knowledge\n" + relevant_knowledge_text # RUN 14.11 — ASSIGN — Add the retrieved memory information to JARVIS's existing system instructions.
    conversation_request_data["messages"][0]["content"] += f"\nToday's date is {date.today().isoformat()}."  # RUN 14.12 — ASSIGN — Use date.today() to retrieve today's date and isoformat() to add it in YYYY-MM-DD format.

    # ========================================================
    # MANAGE CONVERSATION CONTINUITY
    # Determine how JARVIS will provide previous conversation
    # information to the selected AI provider.
    #
    # Option 1 — Supply up to nine recent messages.
    # Option 2 — Supply the newest message and the previous
    #            OpenAI response ID.
    # ========================================================

    if openai_conversation_enabled == False or previous_openai_conversation["previous_response_id"] == None:  # RUN 14.13 — CHECK — Check whether OpenAI conversation continuity is disabled or the previous response ID is missing. If True, continue to RUN 14.14. If False, skip to RUN 14.15.
        conversation_request_data["messages"].extend(conversation_history[-9:])  # RUN 14.14 — CALL — Use extend() to add up to nine recent messages from conversation_history to the AI request, including the user's current message.

        # Skip RUN 14.15 through RUN 14.17.
        # Continue to RUN 14.18.

    else: # RUN 14.15 — CONDITIONAL — Continue here when OpenAI conversation continuity is enabled and a previous response ID exists.
        conversation_request_data["messages"].append(conversation_history[-1])  # RUN 14.16 — CALL — Use append() to retrieve the newest message from conversation_history and add it to the AI request.
        conversation_request_data["previous_response_id"] = previous_openai_conversation["previous_response_id"] # RUN 14.17 — ASSIGN — Retrieve the previous OpenAI response ID and include it in the request so OpenAI can continue the conversation.


    # ========================================================
    # SEND THE PREPARED REQUEST TO THE AI
    # Send JARVIS's instructions, relevant memories and
    # conversation information to the selected AI provider.
    # ========================================================

    jarvis_response = communicate_with_ai(conversation_request_data)   # RUN 14.18 — CALL — Enter communicate_with_ai() in ai_model.py at RUN 14.18.1, send the prepared conversation request to the selected AI provider and store the returned dictionary in jarvis_response. Continue to RUN 14.19.

    # Once communicate_with_ai() finishes, return here
    # and continue to RUN 14.19.

    ai_reply = jarvis_response["message"] # RUN 14.19 — ASSIGN — Retrieve the message dictionary from jarvis_response and store it in ai_reply so JARVIS can check for tool requests.

    # ========================================================
    # CHECK WHETHER THE AI REQUESTED AN INTERNET SEARCH
    # Examine the returned AI message for a tool request.
    # The external tool handled here is web_search().
    # ========================================================

    if "tool_calls" in ai_reply:   # RUN 14.20 — CHECK — Check whether ai_reply contains the tool_calls key. If True, continue to RUN 14.21. If False, skip to RUN 14.28.
        first_call = ai_reply["tool_calls"][0]   # RUN 14.21 — ASSIGN — Retrieve the first requested tool from the tool_calls list and store it in first_call.
        search_words = first_call["function"]["arguments"]["search_term"]  # RUN 14.22 — ASSIGN — Retrieve the search words supplied by the AI and store them in search_words.
        search_results = web_search(search_words)  # RUN 14.23 — CALL — Enter web_search() in internet.py at RUN 14.23.1, send search_words to Tavily and store the returned search results in search_results. Continue to RUN 14.24.

        # ====================================================
        # ADD THE INTERNET SEARCH RESULTS
        # Include the AI's original search request followed
        # by the information returned from Tavily.
        # ====================================================


        conversation_request_data["messages"].append(ai_reply) # RUN 14.24 — CALL — Use append() to add the AI's original tool request to the conversation request.
        conversation_request_data["messages"].append({"role": "tool",  # RUN 14.25 — CALL — Use append() to add a new message containing the internet search results.
                                        "tool_name": "web_search",  # Identify web_search() in internet.py as the function that supplied the results.
                                        "content": json.dumps(search_results)})  # Convert the returned search results into JSON text using json.dumps().

        # ====================================================
        # PREPARE THE SECOND AI REQUEST
        # Replace the current message list with four messages:
        #
        # 1. New instructions for answering with search results.
        # 2. The user's latest message.
        # 3. The AI's original internet search request.
        # 4. The internet search results returned by Tavily.
        # ====================================================

        conversation_request_data["messages"] = [  # RUN 14.26 — ASSIGN — Replace the existing message list with new search instructions followed by its three most recent messages.
            {"role": "system",
            "content": "You are JARVIS. Answer the user's latest question using the web results. Cite a source from those results. "
            "If you can't verify the answer, say so."}] +  conversation_request_data["messages"][-3:]   # Combine the new instructions with the user's latest message, the AI's tool request, and the returned search results.

        # ====================================================
        # SEND THE INTERNET SEARCH RESULTS TO THE AI
        # Allow the AI to use the retrieved information to
        # generate an answer to the user's original question.
        # ====================================================

        jarvis_response = communicate_with_ai(conversation_request_data) # RUN 14.27 — CALL — Reenter communicate_with_ai() in ai_model.py at RUN 14.18.1, send the updated request containing the search results and replace jarvis_response with the returned dictionary. Continue to RUN 14.28.

    # ========================================================
    # UPDATE THE OPENAI CONVERSATION ID
    # Both conversation paths continue here, regardless of
    # whether an external internet search was requested.
    # ========================================================

    previous_openai_conversation["previous_response_id"] = jarvis_response.get("response_id")  # RUN 14.28 — ASSIGN — Use get() to retrieve the latest response ID and store it for the next conversation turn. Store None if the key is missing.
    conversation_history.append(jarvis_response["message"])  # RUN 14.29 — CALL — Use append() to add JARVIS's final message dictionary to conversation_history.

    with open(conversation_history_path, "w") as file_of_conversation_history:    # RUN 14.30 — OPEN — Use open() to open conversation_history.json in write mode, clearing its previous contents.
        json.dump(conversation_history, file_of_conversation_history)  # RUN 14.31 — CALL — Use json.dump() to write the updated conversation_history list into conversation_history.json.

      # Python automatically closes the file when execution
        # leaves the with block. Continue to RUN 14.32.


    # ========================================================
    # RETURN JARVIS'S FINAL RESPONSE TO MAIN.PY
    # Extract the response text from the returned dictionary
    # so main.py can display and speak it.
    # ========================================================

    return jarvis_response["message"]["content"]  # RUN 14.32 — RETURN — Return the final response text to think(comment) in main.py at RUN 14, where it is stored in reply_text. Continue to RUN 15.
