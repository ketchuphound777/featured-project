# ============================================================
# CONFIGURATION PROGRAM
# This file stores the settings that control how JARVIS operates.
#
# This file is responsible for:
# 1. Selecting AI, voice and embedding providers.
# 2. Selecting AI, voice and speech recognition models.
# 3. Storing API and WebSocket addresses.
# 4. Configuring internet search and conversation memory.
# 5. Selecting audio devices and input methods.
# 6. Checking for incompatible input settings.
#
# During normal JARVIS startup, execution enters config.py
# when ai_model.py reaches RUN 1.3.4.
# ============================================================


# ============================================================
# AI PROVIDER AND MODEL SETTINGS — STARTUP
# Select the AI provider and models JARVIS uses to respond.
# ============================================================


ai_provider = "openai"   # RUN 1.3.4.1 — ASSIGN — Store the AI provider used by communicate_with_ai() in ai_model.py to select between OpenAI and Ollama.
ollama_model = "qwen3:4b"   # RUN 1.3.4.2 — ASSIGN — Store the local AI model name used by communicate_with_ollama() in ai_model.py.
ollama_url = "http://localhost:11434/api/chat"   # RUN 1.3.4.3 — ASSIGN — Store Ollama's address so communicate_with_ollama() in ai_model.py knows where to send messages.
voice_provider = "fish"   # RUN 1.3.4.4 — ASSIGN — Store the voice provider used by speak() in voice.py to select JARVIS's voice service.
openai_model = "gpt-6.3-astra"   # RUN 1.3.4.5 — ASSIGN — Store the OpenAI model name used by communicate_with_ai() in ai_model.py to help select which OpenAI API to use.
openai_api_url = "https://api.openai.com/v1/chat/completions" # RUN 1.3.4.6 — ASSIGN — Store the address where communicate_with_openai() in ai_model.py sends Chat Completions requests.
openai_responses_api_url = "https://api.openai.com/v1/responses" # RUN 1.3.4.7 — ASSIGN — Store the address where communicate_with_openai_responses() in ai_model.py sends Responses API requests.

# ============================================================
# INTERNET SEARCH AND CONVERSATION SETTINGS — STARTUP
# Select how JARVIS searches the internet and whether OpenAI
# should continue previous conversations.
# ============================================================

search_provider = "openai"  # RUN 1.3.4.8 — ASSIGN — Store the search provider used by communicate_with_openai_responses() in ai_model.py to select the internet search method.
openai_conversation_enabled = True  # RUN 1.3.4.9 — ASSIGN — Tell think() in brain.py whether to continue an OpenAI conversation using its previous response ID.

# ============================================================
# HYBRID MEMORY AND EMBEDDING SETTINGS — STARTUP
# Select the providers and models that convert text into
# numbers so JARVIS can search memories by their meaning.
#
# When embedding_provider is set to "auto":
# 1. index_memory() maintains embeddings for both providers.
# 2. embedding_choice() attempts to use OpenAI first.
# 3. If OpenAI is unavailable or returns None, embedding_choice()
#    attempts to use Ollama instead.
# ============================================================


embedding_provider = "auto" # RUN 1.3.4.10 — ASSIGN — Select the embedding providers used by index_memory() in memory.py and embedding_choice() in embedding.py.
openai_embedding_model = "text-embedding-3-large"  # RUN 1.3.4.11 — ASSIGN — Store the model name used by openai_embedding() in embedding.py to convert text into embeddings.
openai_embedding_url = "https://api.openai.com/v1/embeddings"  # RUN 1.3.4.12 — ASSIGN — Store the address where openai_embedding() in embedding.py sends text to OpenAI.
ollama_embedding_model = "qwen3-embedding:4b"  # RUN 1.3.4.13 — ASSIGN — Store the local model name used by ollama_embedding() in embedding.py to convert text into embeddings.
ollama_embedding_url = "http://localhost:11434/api/embed" # RUN 1.3.4.14 — ASSIGN — Store the address where ollama_embedding() in embedding.py sends text to Ollama.

# ============================================================
# OPENAI VOICE SETTINGS — STARTUP
# Select the speech generation model and connection address
# JARVIS uses when OpenAI is selected as the voice provider.
# ============================================================

openai_voice_model = "gpt-realtime-2.1-mini" # RUN 1.3.4.15 — ASSIGN — Store the voice model used by speak_openai() in voice.py to generate speech.
openai_voice_api_url = "wss://api.openai.com/v1/realtime" # RUN 1.3.4.16 — ASSIGN — Store the WebSocket address used by speak_openai() in voice.py to connect to OpenAI.


# ============================================================
# FISH AUDIO VOICE SETTINGS — STARTUP
# Select the speech generation model, connection address
# and voice JARVIS uses when Fish Audio is selected.
# ============================================================

fish_voice_model = "s3-pro-free"    # RUN 1.3.4.17 — ASSIGN — Store the speech model used by speak_fish() in voice.py to generate speech.
fish_voice_api_url = "wss://api.fish.audio/v1/tts/live"   # RUN 1.3.4.18 — ASSIGN — Store the WebSocket address used by speak_fish() in voice.py to connect to Fish Audio.
fish_voice_id = "14129c3e320149449d6bada6862f7338"   # RUN 1.3.4.19 — ASSIGN — Store the voice ID used by speak_fish() in voice.py to select how JARVIS sounds.

# ============================================================
# AUDIO DEVICES AND INPUT SETTINGS — STARTUP
# Configure microphone activation, audio devices, keyboard
# input, recording duration and speech recognition.
# ============================================================

wake_word_enabled = False # RUN 1.3.4.20 — ASSIGN — Tell microphone_input() in input_manager.py whether to listen for JARVIS's wake word.
speaker_device = None  # RUN 1.3.4.21 — ASSIGN — Select the speaker used for audio playback in voice.py. None uses the computer's default speaker.
microphone_device = None # RUN 1.3.4.22 — ASSIGN — Select the microphone used by listen() in listen.py and detect_wake_word() in wake_word.py. None uses the default microphone.
keyboard_enabled = True   # RUN 1.3.4.23 — ASSIGN — Tell start_input_thread() in input_manager.py whether to start the keyboard input thread.
microphone_enabled = True  # RUN 1.3.4.24 — ASSIGN — Tell start_input_thread() in input_manager.py whether to start the microphone input thread.
recording_duration = 5  # RUN 1.3.4.25 — ASSIGN — Store how many seconds listen() in listen.py records microphone audio each time it is activated.
whisper_model_name = "small" # RUN 1.3.4.26 — ASSIGN — Store the Whisper model name used by WhisperModel() in listen.py to convert spoken words into text.

# ============================================================
# VALIDATE INPUT SETTINGS — STARTUP
# Make sure the microphone can be activated using either
# the F8 keyboard shortcut or wake-word detection.
#
# If microphone input is enabled while both activation
# methods are disabled, JARVIS would have no way to begin
# recording a spoken message.
# ============================================================

if keyboard_enabled == False and microphone_enabled == True and wake_word_enabled == False: # RUN 1.3.4.27 — CHECK — Determine whether microphone input is enabled without an activation method. If True, continue to RUN 1.3.4.28. Otherwise, finish loading config.py and return to ai_model.py at RUN 1.3.4.
    raise ValueError("You must enable keyboard input or wake word detection when using microphone input")  # RUN 1.3.4.28 — RAISE — Stop startup and explain that keyboard input or wake-word detection must be enabled to activate the microphone.



# ============================================================
# FINISH LOADING CONFIGURATION SETTINGS
#
# After successfully storing and validating all settings,
# return to ai_model.py at RUN 1.3.4 and continue to RUN 1.3.5.
#
# When other modules import configuration settings later,
# Python normally retrieves them from the already-loaded
# config.py without executing this file again.
# ============================================================
