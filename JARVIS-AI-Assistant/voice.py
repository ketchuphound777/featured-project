# ============================================================
# VOICE PROGRAM
# This file controls how JARVIS speaks. It allows JARVIS
# to switch between Chatterbox, OpenAI and Fish Audio
# without changing the main conversation program.
#
# This file is responsible for:
# 1. Retrieving the selected voice provider and settings.
# 2. Establishing the location of the generated audio file.
# 3. Detecting available hardware for local speech generation.
# 4. Generating speech using Chatterbox, OpenAI or Fish Audio.
# 5. Receiving and combining audio returned by voice providers.
# 6. Adjusting the pitch and bass of generated speech.
# 7. Saving generated speech to a WAV audio file.
# 8. Playing speech through the selected speaker.
# 9. Returning control to main.py after playback finishes.
#
# During normal JARVIS startup, execution enters voice.py
# when main.py reaches RUN 2.
# ============================================================


# ============================================================
# ESTABLISH THE AUDIO FILE PATH — STARTUP
# Locate the folder containing voice.py and construct
# the path where JARVIS will save generated speech.
# ============================================================

from pathlib import Path  # RUN 2.1 — IMPORT — Import Path so JARVIS can locate his audio file without relying on a specific computer's folder structure.
voice_folder = Path(__file__).parent  # RUN 2.2 — ASSIGN — Retrieve the folder containing voice.py and store its location in voice_folder.
audio_file_path = voice_folder / "Jarvis.wav"  # RUN 2.3 — ASSIGN — Construct the path to Jarvis.wav so the voice functions know where to save and retrieve generated speech.

# ============================================================
# IMPORT VOICE CONFIGURATION SETTINGS — STARTUP
# Retrieve the selected voice provider, speech models,
# connection addresses, voice ID and speaker settings.
# ============================================================

from config import voice_provider, openai_voice_model, openai_voice_api_url, fish_voice_model, fish_voice_api_url, fish_voice_id, speaker_device # RUN 2.4 — IMPORT — Retrieve the voice and speaker settings from the already-loaded config.py so JARVIS knows which service, model, voice and audio device to use.

# ============================================================
# IMPORT AUDIO AND COMMUNICATION LIBRARIES — STARTUP
# Import the libraries needed to generate, receive,
# convert, modify, save and play JARVIS's speech.
# ============================================================

import soundfile as sound   # RUN 2.5 — IMPORT — Import soundfile using the shorter name sound so JARVIS can read and write audio files using sound.read() and sound.write().
import librosa   # RUN 2.6 — IMPORT — Import librosa so JARVIS can adjust the pitch of generated speech using librosa.effects.pitch_shift().
import os    # RUN 2.7 — IMPORT — Import os so the voice functions can retrieve API keys from the computer's environment variables.
import websocket  # RUN 2.8 — IMPORT — Import websocket so JARVIS can establish connections with OpenAI and Fish Audio to send text and receive generated speech.
import json   # RUN 2.9 — IMPORT — Import json so JARVIS can convert OpenAI requests into JSON text and convert returned JSON responses into Python objects.
import base64  # RUN 2.10 — IMPORT — Import base64 so JARVIS can convert encoded audio text received from OpenAI back into audio bytes.
import wave   # RUN 2.11 — IMPORT — Import wave so JARVIS can create WAV files from the raw audio bytes received from OpenAI.
from scipy import signal # RUN 2.12 — IMPORT — Import signal so JARVIS can separate and strengthen the lower frequencies of generated speech.
import msgpack # RUN 2.13 — IMPORT — Import msgpack so JARVIS can convert Fish Audio requests into binary messages and convert returned messages into Python objects.
import sounddevice as sd # RUN 2.14 — IMPORT — Import sounddevice using the shorter name sd so JARVIS can play generated speech through the selected speaker.


# ============================================================
# PREPARE CHATTERBOX — STARTUP
# Only load Chatterbox and its required libraries when
# Chatterbox is selected as the voice provider in config.py.
#
# This prevents JARVIS from loading the local speech model
# when OpenAI or Fish Audio is selected.
# ============================================================

if voice_provider == "chatterbox": # RUN 2.15 — CHECK — Determine whether Chatterbox is selected as JARVIS's voice provider. If True, continue to RUN 2.16. Otherwise, skip to RUN 2.23.
    from chatterbox.tts import ChatterboxTTS # RUN 2.16 — IMPORT — Import ChatterboxTTS so JARVIS can load a local AI model that converts written text into speech.
    import torch  # RUN 2.17 — IMPORT — Import PyTorch so JARVIS can check for an available CUDA-compatible GPU and control aspects of local speech generation.

    # ========================================================
    # SELECT THE PROCESSING DEVICE
    # Determine whether Chatterbox should use the computer's
    # NVIDIA graphics processor or central processor to
    # generate speech.
    # ========================================================

    if torch.cuda.is_available():  # RUN 2.18 — CHECK — Determine whether PyTorch can use a CUDA-compatible GPU. If True, continue to RUN 2.19. Otherwise, skip to RUN 2.20.
        chatter_box_device = "cuda" # RUN 2.19 — CONDITIONAL — Select the NVIDIA GPU for processing. Continue to RUN 2.22.
    else: # RUN 2.20 — CONDITIONAL — Execute this block if CUDA is unavailable. Continue to RUN 2.21.
        chatter_box_device = "cpu" # RUN 2.21 — ASSIGN — Select the computer's CPU to perform Chatterbox speech generation.

        # ========================================================
        # LOAD THE CHATTERBOX MODEL
        # Load the previously trained speech generation model
        # onto the selected processing device so it is available
        # when JARVIS needs to speak.
        # ========================================================

    model = ChatterboxTTS.from_pretrained(device=chatter_box_device) # RUN 2.22 — LOAD — Load the Chatterbox speech model using the selected GPU or CPU and store it in model. Continue to RUN 2.23.

# ============================================================
# GENERATE SPEECH USING CHATTERBOX
# This function converts JARVIS's written response into
# speech using a locally running Chatterbox model.
#
# This function is responsible for:
# 1. Generating speech from the supplied text.
# 2. Converting the generated audio into a NumPy array.
# 3. Lowering the pitch of JARVIS's voice.
# 4. Saving the generated speech to Jarvis.wav.
# 5. Playing the speech through the selected speaker.
#
# When speak() calls speak_chatterbox() at RUN 17.1.2,
# execution begins at RUN 17.1.2.1.
# ============================================================

def speak_chatterbox(text): # RUN 2.23 — DEFINE — Define the function responsible for generating speech using Chatterbox. Skip its body during startup and continue to RUN 2.24.
    torch.manual_seed(32)   # RUN 17.1.2.1 — SET — Set PyTorch's random seed to 32 to help produce more consistent results during speech generation.
    audio = model.generate(text, exaggeration=0.25, cfg_weight=0.4)  # RUN 17.1.2.2 — CALL — Pass JARVIS's written response into the Chatterbox model along with the selected expression and guidance settings. Store the generated audio in audio.

    # ========================================================
    # CONVERT THE GENERATED AUDIO
    # Chatterbox returns audio as a PyTorch tensor.
    # Convert it into a NumPy array so the audio libraries
    # can modify, save and play the generated speech.
    #
    # squeeze() — Remove unnecessary dimensions of size one.
    # cpu()     — Move the audio data into CPU memory if needed.
    # numpy()   — Convert the tensor into a NumPy array.
    # ========================================================

    audio = audio.squeeze().cpu().numpy() # RUN 17.1.2.3 — CONVERT — Remove unnecessary dimensions, move the audio to CPU memory and convert it into a NumPy array so the audio libraries can process it.

    # ========================================================
    # ADJUST THE PITCH OF JARVIS'S VOICE
    # Lower the generated speech by two semitones to give
    # JARVIS a deeper voice.
    # ========================================================

    jarvis_deep_voice = librosa.effects.pitch_shift(audio, sr=model.sr, n_steps=-2) # RUN 17.1.2.4 — MODIFY — Lower the pitch of the generated audio by two semitones using the model's sample rate and store the modified audio in jarvis_deep_voice.

    # ========================================================
    # SAVE AND PLAY CHATTERBOX SPEECH
    # Save the modified speech to Jarvis.wav and play it
    # through the speaker selected in config.py.
    # ========================================================

    sound.write(audio_file_path, jarvis_deep_voice, model.sr) # RUN 17.1.2.5 — SAVE — Write the modified audio into Jarvis.wav using the Chatterbox model's sample rate.
    sd.play(jarvis_deep_voice, model.sr, device=speaker_device)   # RUN 17.1.2.6 — PLAY — Begin playing JARVIS's modified speech through the selected speaker.
    sd.wait() # RUN 17.1.2.7 — WAIT — Pause the current thread until speech playback finishes so JARVIS does not begin speaking the next piece of text too early.


    # Once playback finishes, speak_chatterbox() automatically
    # returns None to speak() at RUN 17.1.2.
    #
    # speak() then finishes and returns to main.py at
    # RUN 17.1. Return to RUN 17 to check for another
    # piece of text to speak.


# ============================================================
# GENERATE SPEECH USING OPENAI
# This function communicates with OpenAI's Realtime API
# to convert JARVIS's written response into speech.
#
# This function is responsible for:
# 1. Retrieving the OpenAI API key.
# 2. Establishing a WebSocket connection.
# 3. Configuring JARVIS's voice and speaking style.
# 4. Sending the written response to OpenAI.
# 5. Receiving and combining generated audio.
# 6. Creating a WAV audio file.
# 7. Enhancing the bass of JARVIS's voice.
# 8. Playing the completed speech.
#
# When speak() calls speak_openai() at RUN 17.1.4,
# execution begins at RUN 17.1.4.1.
# ============================================================

def speak_openai(text):  # RUN 2.24 — DEFINE — Define the function responsible for generating speech using OpenAI. Skip its body during startup and continue to RUN 2.25.
    openai_api_key = os.environ.get("OPENAI_API_KEY")   # RUN 17.1.4.1 — RETRIEVE — Retrieve the OpenAI API key from the computer's environment variables. If the key does not exist, store None.
    connection_url = f"{openai_voice_api_url}?model={openai_voice_model}"   # RUN 17.1.4.2 — ASSIGN — Combine the OpenAI WebSocket address and selected voice model name so JARVIS knows where to connect and which model to request.


    if not openai_api_key:  # RUN 17.1.4.3 — CHECK — Determine whether the OpenAI API key is missing or empty. If True, continue to RUN 17.1.4.4. Otherwise, skip to RUN 17.1.4.5.
        raise ValueError("OpenAI API key not set")   # RUN 17.1.4.4 — RAISE — Stop speech generation because the API key is missing. Pass the exception back to main.py, where it is handled at RUN 18.

    # ========================================================
    # ESTABLISH THE OPENAI WEBSOCKET CONNECTION
    # A WebSocket allows JARVIS to send instructions and
    # receive multiple audio messages through the same
    # connection.
    # ========================================================

    openai_headers = {"Authorization": "Bearer " + openai_api_key, # RUN 17.1.4.5 — ASSIGN — Create a dictionary containing the API key so OpenAI can verify that JARVIS has permission to access its voice service.
                      "Content-Type": "application/json"} # # Inform OpenAI that JARVIS is sending information formatted as JSON.
    openai_connection = websocket.create_connection(connection_url, header=openai_headers)  # RUN 17.1.4.6 — CONNECT — Establish a WebSocket connection with the selected OpenAI voice model and store the connection in openai_connection.


    # ========================================================
    # CONFIGURE OPENAI'S VOICE SETTINGS
    # Tell OpenAI which voice to use, how quickly JARVIS
    # should speak and what type of response to return.
    # ========================================================

    voice_settings = {  # RUN 17.1.4.7 — ASSIGN — Create a dictionary containing the settings OpenAI should use when generating JARVIS's speech.
        "type": "session.update", # Tell OpenAI to update the settings for the current connection.
        "session":{ # Group the settings that apply to the current voice session.
            "type": "realtime", # Identify the session as a real-time communication session.
            "output_modalities": ["audio"], # Request that OpenAI generate an audio response.
            "audio": {"output":{"voice": "ash", "speed": 1.3}} # Select the Ash voice and request a speaking speed of 1.3 times the normal speed.
        }
    }
    voice_settings_json = json.dumps(voice_settings)  # RUN 17.1.4.8 — CONVERT — Convert the Python dictionary containing JARVIS's voice settings into JSON text so it can be sent to OpenAI.
    openai_connection.send(voice_settings_json)   ## RUN 17.1.4.9 — SEND — Send the prepared voice settings to OpenAI through the existing WebSocket connection.

    # ========================================================
    # PREPARE THE OPENAI SPEECH REQUEST
    # Give OpenAI instructions describing JARVIS's accent,
    # tone, personality and speaking pace.
    #
    # Include the written response generated by JARVIS's
    # brain so OpenAI knows exactly what to read aloud.
    # ========================================================


    voice_request = {"type": "response.create", # RUN 17.1.4.10 — ASSIGN — Create a dictionary requesting that OpenAI generate a new spoken response.
                     "response": { # Group the instructions OpenAI should follow when generating speech.
                         "instructions": f"Speak exclusively in a clear British Received Pronunciation (RP) accent throughout the entire response. "
                                         f"Never switch to an American accent. "
                                         f"Use a deep, rich, resonant baritone voice with a smooth masculine tone. "
                                         f"Speak at a brisk, natural conversational pace with short pauses. "
                                         f"Sound confident, intelligent, charming, and effortlessly articulate. "
                                         f"Speak with a composed, refined, professional British butler's tone. "
                                         f"Avoid raspiness, slow speech, dramatic pauses, and theatrical delivery. "
                                         f"Read the following text aloud exactly as written: {text}" # Include the actual words JARVIS needs OpenAI to speak.
                     }}
    voice_request_json = json.dumps(voice_request) # RUN 17.1.4.11 — CONVERT — Convert the speech request and speaking instructions into JSON text so OpenAI can receive them.
    openai_connection.send(voice_request_json)  # RUN 17.1.4.12 — SEND — Send JARVIS's written response and speaking instructions to OpenAI through the WebSocket connection.

    # ========================================================
    # RECEIVE GENERATED AUDIO FROM OPENAI
    # OpenAI sends generated speech in multiple smaller
    # pieces called audio chunks.
    #
    # Store each received audio chunk until OpenAI reports
    # that it has finished processing the response.
    # ========================================================

    audio_chunks = [] # RUN 17.1.4.13 — ASSIGN — Create an empty list to hold the individual pieces of audio received from OpenAI.
    while True: # RUN 17.1.4.14 — LOOP — Continue receiving messages from OpenAI until a completion message ends the loop or an exception interrupts speech generation.
        openai_response = openai_connection.recv() # RUN 17.1.4.15 — WAIT — Wait for OpenAI to send its next WebSocket message and store it in openai_response.
        openai_response_data = json.loads(openai_response)   # RUN 17.1.4.16 — CONVERT — Convert OpenAI's JSON message into a Python object so JARVIS can determine what information was received.
        if openai_response_data["type"] == "response.done":  # RUN 17.1.4.17 — CHECK — Determine whether OpenAI has finished processing the response. If True, continue to RUN 17.1.4.18. Otherwise, skip to RUN 17.1.4.19.
            break  # RUN 17.1.4.18 — BREAK — Exit the receiving loop because OpenAI has finished processing the response. Continue to RUN 17.1.4.23.

            # ====================================================
            # IDENTIFY AND DECODE AN AUDIO CHUNK
            # OpenAI sends individual pieces of audio encoded
            # as Base64 text. Convert each piece back into
            # audio bytes before storing it.
            # ====================================================

        elif openai_response_data["type"] == "response.output_audio.delta": # RUN 17.1.4.19 — CHECK — Determine whether the received message contains another piece of generated audio. If True, continue to RUN 17.1.4.20. Otherwise, skip to RUN 17.1.4.21.
            audio_chunks.append(base64.b64decode(openai_response_data["delta"])) # RUN 17.1.4.20 — CONVERT AND APPEND — Retrieve the encoded audio from the delta key, convert it into audio bytes and add it to audio_chunks. Return to RUN 17.1.4.14.

            # ====================================================
            # CHECK FOR OPENAI ERRORS
            # Determine whether OpenAI encountered a problem
            # while generating JARVIS's speech.
            # ====================================================

        elif openai_response_data["type"] == "error":   # RUN 17.1.4.21 — CHECK — Determine whether OpenAI returned an error message. If True, continue to RUN 17.1.4.22. Otherwise, return to RUN 17.1.4.14.
            raise RuntimeError(openai_response_data["error"])  # RUN 17.1.4.22 — RAISE — Stop speech generation and pass OpenAI's error information back to main.py, where it is handled at RUN 18.

            # Return to RUN 17.1.4.14 to receive the next message.
            # Continue until OpenAI sends a response.done message
            # or an exception interrupts execution.

        # ========================================================
        # COMBINE THE RECEIVED AUDIO
        # Close the completed WebSocket connection and combine
        # the individual audio chunks into one sequence of bytes.
        # ========================================================

    openai_connection.close()   # RUN 17.1.4.23 — CLOSE — Close the WebSocket connection because JARVIS has finished receiving messages from OpenAI.
    audio_data = b"".join(audio_chunks)   # RUN 17.1.4.24 — COMBINE — Join the individual audio chunks in the order they were received and store the complete sequence of audio bytes in audio_data.

    # ========================================================
    # CREATE THE OPENAI WAV AUDIO FILE
    # Raw audio bytes require additional information describing
    # how the audio should be interpreted during playback.
    #
    # Channels     — Number of separate audio channels.
    # Sample width — Number of bytes used for each audio sample.
    # Sample rate  — Number of audio samples played per second.
    # ========================================================

    with wave.open(str(audio_file_path), "wb") as recording:  # RUN 17.1.4.25 — OPEN — Create or overwrite Jarvis.wav in binary writing mode so JARVIS can save the generated audio and its playback settings.
        recording.setnchannels(1)  # RUN 17.1.4.26 — SET — Configure the WAV file to use one audio channel, also known as mono audio.
        recording.setsampwidth(2)  # RUN 17.1.4.27 — SET — Configure each audio sample to occupy two bytes, equivalent to 16 bits.
        recording.setframerate(24000)   # RUN 17.1.4.28 — SET — Configure the WAV file to play 24,000 audio samples per second.
        recording.writeframes(audio_data)  # RUN 17.1.4.29 — SAVE — Write the combined audio bytes into Jarvis.wav. Automatically close the file when leaving the with block.

    # ========================================================
    # PREPARE THE GENERATED AUDIO FOR MODIFICATION
    # Read the completed WAV file so JARVIS can adjust
    # its pitch and bass before playback.
    # ========================================================


    audio, sample_rate = sound.read(audio_file_path)  # RUN 17.1.4.30 — LOAD — Read Jarvis.wav and store its numerical audio samples in audio and the number of samples per second in sample_rate.
    jarvis_deep_voice = librosa.effects.pitch_shift(audio, sr=sample_rate, n_steps=0)  # RUN 17.1.4.31 — MODIFY — Pass the audio through the pitch adjustment function. The current setting of zero requests no change in pitch.
    sound.write(audio_file_path, jarvis_deep_voice, sample_rate) # RUN 17.1.4.32 — SAVE — Write the audio returned by the pitch adjustment function into Jarvis.wav using the original sample rate.

    # ========================================================
    # ISOLATE THE LOWER AUDIO FREQUENCIES
    # Create a low-pass filter that reduces frequencies
    # above 250 Hz so JARVIS can isolate the lower sounds
    # that contribute to the bass of his voice.
    # ========================================================

    low_frequencies = signal.butter(2, 250, btype="lowpass", fs=sample_rate, output="sos")  # RUN 17.1.4.33 — CREATE — Create a second-order Butterworth low-pass filter with a cutoff frequency of 250 Hz and store its filter settings in low_frequencies.
    bass = signal.sosfiltfilt(low_frequencies, jarvis_deep_voice)  # RUN 17.1.4.34 — FILTER — Apply the low-pass filter forward and backward to isolate the lower frequencies of JARVIS's voice while avoiding a net timing shift.

    # ========================================================
    # ENHANCE THE BASS AND CONTROL AUDIO VOLUME
    # Add a portion of the isolated bass back into the
    # original speech to strengthen the lower frequencies.
    #
    # Reduce the overall volume if the largest audio sample
    # exceeds the normal playback range.
    # ========================================================

    enhanced_voice = jarvis_deep_voice + (bass * 0.8)  # RUN 17.1.4.35 — CALCULATE — Multiply the isolated bass by 0.8 and add it to the original speech to strengthen the lower frequencies.
    enhanced_voice = enhanced_voice / max(1.0, abs(enhanced_voice).max()) # RUN 17.1.4.36 — CALCULATE — Find the largest absolute audio sample. If it exceeds 1.0, reduce all samples proportionally. Otherwise, leave their volume unchanged.

    # ========================================================
    # SAVE AND PLAY THE ENHANCED OPENAI SPEECH
    # Save the completed audio and play it through the
    # speaker selected in config.py.
    # ========================================================

    sound.write(audio_file_path, enhanced_voice, sample_rate) # RUN 17.1.4.37 — SAVE — Replace the contents of Jarvis.wav with the completed bass-enhanced speech.

    # ========================================================
    # PLAY THE OPENAI VOICE
    # Play the finished audio through the computer's speakers.
    # ========================================================

    sd.play(enhanced_voice, sample_rate, device=speaker_device) # RUN 17.1.4.38 — PLAY — Begin playing JARVIS's enhanced speech through the selected speaker.
    sd.wait() # RUN 17.1.4.39 — WAIT — Pause the current thread until JARVIS finishes speaking the current piece of text.

    # Once playback finishes, speak_openai() automatically
    # returns None to speak() at RUN 17.1.4.
    #
    # speak() then finishes and returns to main.py at
    # RUN 17.1. Return to RUN 17 to check for another
    # piece of text to speak.


# ============================================================
# GENERATE SPEECH USING FISH AUDIO
# This function communicates with Fish Audio's WebSocket
# service to convert JARVIS's written response into speech.
#
# This function is responsible for:
# 1. Retrieving the Fish Audio API key.
# 2. Establishing a WebSocket connection.
# 3. Selecting JARVIS's speech model and voice.
# 4. Sending the text JARVIS needs to speak.
# 5. Receiving and combining generated audio.
# 6. Saving the generated speech to Jarvis.wav.
# 7. Playing the completed speech.
#
# When speak() calls speak_fish() at RUN 17.1.6,
# execution begins at RUN 17.1.6.1.
# ============================================================

def speak_fish(text):  # RUN 2.25 — DEFINE — Define the function responsible for generating speech using Fish Audio. Skip its body during startup and continue to RUN 2.26.
    fish_api_key = os.environ.get("FISH_AUDIO_API_KEY") # RUN 17.1.6.1 — RETRIEVE — Retrieve the Fish Audio API key from the computer's environment variables. If the key does not exist, store None.
    if not fish_api_key: # RUN 17.1.6.2 — CHECK — Determine whether the Fish Audio API key is missing or empty. If True, continue to RUN 17.1.6.3. Otherwise, skip to RUN 17.1.6.4.
        raise ValueError("FISH API key not set") # RUN 17.1.6.3 — RAISE — Stop speech generation because the Fish Audio API key is missing. Pass the exception back to main.py, where it is handled at RUN 18.

    # ========================================================
    # ESTABLISH THE FISH AUDIO WEBSOCKET CONNECTION
    # Provide the API key and selected speech generation
    # model before connecting to Fish Audio.
    # ========================================================

    fish_headers = {"Authorization": "Bearer " + fish_api_key, # RUN 17.1.6.4 — ASSIGN — Create a dictionary containing the API key so Fish Audio can verify that JARVIS has permission to use its service.
                      "model": fish_voice_model} # Include the speech generation model selected in config.py.
    fish_connection = websocket.create_connection(fish_voice_api_url, header=fish_headers, timeout=60) # RUN 17.1.6.5 — CONNECT — Establish a WebSocket connection with Fish Audio using the configured address and authentication information. Apply a 60-second socket timeout and store the connection in fish_connection.

    # ========================================================
    # PREPARE THE FISH AUDIO VOICE SETTINGS
    # Tell Fish Audio to begin a speech generation session,
    # select JARVIS's voice and specify the desired audio
    # file format.
    # ========================================================

    fish_voice_settings = {"event": "start", # RUN 17.1.6.6 — ASSIGN — Create a dictionary instructing Fish Audio to begin a new speech generation session.
                           "request":{"text": "", # Start with an empty string because JARVIS will send the text in a separate message.
                           "reference_id": fish_voice_id,  # Include the voice ID selected in config.py so Fish Audio knows which voice JARVIS should use.
                           "format": "wav"}} # Request that Fish Audio return the generated speech in WAV format.

    # ========================================================
    # CONVERT AND SEND THE VOICE SETTINGS
    # Fish Audio uses MessagePack to transmit information
    # as binary messages through its WebSocket connection.
    # ========================================================

    fish_voice_settings_bytes = msgpack.packb(fish_voice_settings)  # RUN 17.1.6.7 — CONVERT — Convert the Python dictionary containing JARVIS's voice settings into MessagePack bytes so Fish Audio can receive them.
    fish_connection.send_binary(fish_voice_settings_bytes)   # RUN 17.1.6.8 — SEND — Send the converted voice settings to Fish Audio through the existing WebSocket connection.

    # ========================================================
    # PREPARE AND SEND JARVIS'S WRITTEN RESPONSE
    # Supply Fish Audio with the words JARVIS needs to
    # speak using the previously selected voice.
    # ========================================================

    fish_request = {"event": "text",  # RUN 17.1.6.9 — ASSIGN — Create a dictionary identifying the next message as text that Fish Audio should convert into speech.
                    "text": text} # Store JARVIS's written response so Fish Audio knows which words to speak.

    fish_voice_request_bytes = msgpack.packb(fish_request) # RUN 17.1.6.10 — CONVERT — Convert the speech request containing JARVIS's written response into MessagePack bytes.
    fish_connection.send_binary(fish_voice_request_bytes)  # RUN 17.1.6.11 — SEND — Send the prepared text to Fish Audio so it can generate JARVIS's speech.


    # ========================================================
    # INFORM FISH AUDIO THAT ALL TEXT HAS BEEN SENT
    # Send a stop event to indicate that JARVIS has finished
    # supplying text for the current speech request.
    #
    # Fish Audio can now finish generating and returning
    # the remaining audio.
    # ========================================================

    fish_stop_request = {"event": "stop"} # RUN 17.1.6.12 — ASSIGN — Create a dictionary informing Fish Audio that JARVIS has finished sending text for this request.
    fish_stop_request_bytes = msgpack.packb(fish_stop_request)  # RUN 17.1.6.13 — CONVERT — Convert the stop request into MessagePack bytes so Fish Audio can receive it.
    fish_connection.send_binary(fish_stop_request_bytes)  # RUN 17.1.6.14 — SEND — Send the stop event to Fish Audio so it knows no additional text will be supplied for this request.

    # ========================================================
    # RECEIVE GENERATED AUDIO FROM FISH AUDIO
    # Fish Audio sends generated speech in multiple smaller
    # pieces called audio chunks.
    #
    # Store each received audio chunk until Fish Audio
    # confirms that speech generation has finished.
    # ========================================================

    fish_audio_chunks = []  # RUN 17.1.6.15 — ASSIGN — Create an empty list to hold the individual pieces of generated audio returned by Fish Audio.
    while True: # RUN 17.1.6.16 — LOOP — Continue receiving messages from Fish Audio until a successful finish event ends the loop or an exception interrupts speech generation.
        fish_response = fish_connection.recv() # RUN 17.1.6.17 — WAIT — Wait for Fish Audio to send its next WebSocket message and store the received information in fish_response.
        fish_response_data = msgpack.unpackb(fish_response, raw=False) # RUN 17.1.6.18 — CONVERT — Convert the received MessagePack bytes into a Python object so JARVIS can identify the event and access its contents.

        # ====================================================
        # CHECK WHETHER FISH AUDIO HAS FINISHED
        # Determine whether Fish Audio has finished generating
        # speech and whether it finished successfully.
        # ====================================================

        if fish_response_data["event"] == "finish":    # RUN 17.1.6.19 — CHECK — Determine whether Fish Audio has finished processing the speech request. If True, continue to RUN 17.1.6.20. Otherwise, skip to RUN 17.1.6.23.
            if fish_response_data["reason"] != "stop":  # RUN 17.1.6.20 — CHECK — Determine whether Fish Audio finished for a reason other than the expected stop event. If True, continue to RUN 17.1.6.21. Otherwise, skip to RUN 17.1.6.22.
                raise RuntimeError(fish_response_data["reason"])  # RUN 17.1.6.21 — RAISE — Stop speech processing and pass the unexpected reason for termination back to main.py, where it is handled at RUN 18.
            break # RUN 17.1.6.22 — BREAK — Exit the receiving loop because Fish Audio reported the expected completion reason. Continue to RUN 17.1.6.27.

            # ====================================================
            # RETRIEVE AN AUDIO CHUNK
            # Determine whether the received message contains
            # another piece of JARVIS's generated speech.
            # ====================================================

        elif fish_response_data["event"] == "audio": # RUN 17.1.6.23 — CHECK — Determine whether the current message contains generated audio. If True, continue to RUN 17.1.6.24. Otherwise, skip to RUN 17.1.6.25.
            fish_audio_chunks.append(fish_response_data["audio"])  # RUN 17.1.6.24 — APPEND — Retrieve the audio bytes from the current message and add them to fish_audio_chunks. Return to RUN 17.1.6.16.

            # ====================================================
            # CHECK FOR FISH AUDIO ERRORS
            # Determine whether Fish Audio encountered a problem
            # while generating JARVIS's speech.
            # ====================================================

        elif fish_response_data["event"] == "error": # RUN 17.1.6.25 — CHECK — Determine whether Fish Audio returned an error message. If True, continue to RUN 17.1.6.26. Otherwise, return to RUN 17.1.6.16.
            raise RuntimeError(fish_response_data["error"])  # RUN 17.1.6.26 — RAISE — Stop speech processing and pass Fish Audio's error information back to main.py, where it is handled at RUN 18.

            # Return to RUN 17.1.6.16 to receive the next message.
            # Continue until Fish Audio reports successful completion
            # or an exception interrupts execution.

        # ========================================================
        # COMBINE THE RECEIVED AUDIO
        # Close the completed WebSocket connection and combine
        # the individual pieces of audio into one sequence
        # of bytes.
        # ========================================================

    fish_connection.close() # RUN 17.1.6.27 — CLOSE — Close the WebSocket connection because JARVIS has finished receiving the generated speech.
    fish_audio_data = b"".join(fish_audio_chunks)  ## RUN 17.1.6.28 — COMBINE — Join the individual audio chunks in the order they were received and store the complete audio data in fish_audio_data.

    # ========================================================
    # SAVE THE FISH AUDIO RECORDING
    # Write the received WAV audio data into Jarvis.wav
    # so JARVIS can read and play the generated speech.
    # ========================================================

    with open(audio_file_path, "wb") as fish_recording:  # RUN 17.1.6.29 — OPEN — Create or overwrite Jarvis.wav in binary writing mode and store the opened file in fish_recording.
        fish_recording.write(fish_audio_data)  # RUN 17.1.6.30 — SAVE — Write the combined audio bytes into Jarvis.wav. Automatically close the file when leaving the with block.

        # ========================================================
        # CONVERT THE SAVED AUDIO FORMAT
        # Read the received WAV file and save its audio using
        # 16-bit Pulse Code Modulation (PCM).
        #
        # PCM represents sound as a sequence of numerical samples.
        # PCM_16 stores each sample using 16 bits.
        # ========================================================

    audio, sample_rate = sound.read(audio_file_path)  # RUN 17.1.6.31 — LOAD — Read Jarvis.wav and store its numerical audio samples in audio and its number of samples per second in sample_rate.
    sound.write(audio_file_path, audio, sample_rate, subtype="PCM_16")   # RUN 17.1.6.32 — SAVE — Rewrite Jarvis.wav using 16-bit PCM audio while preserving the original sample rate.
    # ========================================================
    # PLAY THE GENERATED FISH AUDIO SPEECH
    # Play the audio samples loaded from Jarvis.wav through
    # the speaker selected in config.py.
    # ========================================================

    sd.play(audio, sample_rate, device=speaker_device)  # RUN 17.1.6.33 — PLAY — Begin playing JARVIS's generated speech through the selected speaker using the retrieved sample rate.
    sd.wait() # RUN 17.1.6.34 — WAIT — Pause the current thread until JARVIS finishes speaking the current piece of text.

    # Once playback finishes, speak_fish() automatically
    # returns None to speak() at RUN 17.1.6.
    #
    # speak() then finishes and returns to main.py at
    # RUN 17.1. Return to RUN 17 to check for another
    # piece of text to speak.

    # ============================================================
    # SELECT THE VOICE PROVIDER
    # This function determines which speech generation service
    # JARVIS uses based on voice_provider in config.py.
    #
    # This allows main.py to call the same speak() function
    # regardless of which voice provider is selected.
    #
    # Supported voice providers:
    #
    # "chatterbox" — Generate speech locally using Chatterbox.
    # "openai"     — Generate speech using OpenAI.
    # "fish"       — Generate speech using Fish Audio.
    #
    # When main.py calls speak(chunk) at RUN 17.1, the current
    # piece of JARVIS's response is passed into text.
    #
    # Execution begins at RUN 17.1.1.
    # ============================================================
def speak(text):  # RUN 2.26 — DEFINE — Define the function responsible for selecting JARVIS's voice provider. Skip its body during startup, finish loading voice.py, return to main.py at RUN 2 and continue to RUN 3.
    if voice_provider == "chatterbox": # RUN 17.1.1 — CHECK — Determine whether Chatterbox is selected as the voice provider. If True, continue to RUN 17.1.2. Otherwise, skip to RUN 17.1.3.
        speak_chatterbox(text) # RUN 17.1.2 — CALL — Pass JARVIS's written response into speak_chatterbox() at RUN 17.1.2.1 and wait for local speech generation and playback to finish. Return to main.py at RUN 17.1.
    elif voice_provider == "openai":  # RUN 17.1.3 — CHECK — Determine whether OpenAI is selected as the voice provider. If True, continue to RUN 17.1.4. Otherwise, skip to RUN 17.1.5.
        speak_openai(text)   # RUN 17.1.4 — CALL — Pass JARVIS's written response into speak_openai() at RUN 17.1.4.1 and wait for OpenAI speech generation and playback to finish. Return to main.py at RUN 17.1.

    elif voice_provider == "fish": # RUN 17.1.5 — CHECK — Determine whether Fish Audio is selected as the voice provider. If True, continue to RUN 17.1.6. Otherwise, finish speak() without generating speech and return to main.py at RUN 17.1.
        speak_fish(text)   # RUN 17.1.6 — CALL — Pass JARVIS's written response into speak_fish() at RUN 17.1.6.1 and wait for Fish Audio speech generation and playback to finish. Return to main.py at RUN 17.1.

    # ============================================================
    # RETURN TO THE MAIN PROGRAM
    #
    # DURING STARTUP
    # After defining speak() at RUN 2.26, finish loading
    # voice.py, return to main.py at RUN 2 and continue
    # to RUN 3.
    #
    # DURING NORMAL SPEECH PLAYBACK
    # After the selected voice function finishes generating
    # and playing speech, speak() automatically returns None
    # to main.py at RUN 17.1.
    #
    # Return to RUN 17 to retrieve the next piece of text.
    # If another piece exists, repeat RUN 17.1.
    # If no pieces remain, continue to RUN 20.
    #
    # DURING A SPEECH GENERATION OR PLAYBACK ERROR
    # If an exception escapes speak(), execution returns
    # to the exception handler in main.py at RUN 18.
    #
    # RUN 19 displays the voice error.
    # RUN 20 clears jarvis_busy_event.
    #
    # JARVIS can then continue processing incoming messages
    # beginning at RUN 9.
    # ============================================================
