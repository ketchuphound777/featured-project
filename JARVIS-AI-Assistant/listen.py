# ============================================================
# LISTEN PROGRAM
# This file controls how JARVIS records microphone audio
# and converts spoken messages into text.
#
# This file is responsible for:
# 1. Loading the necessary audio and speech recognition libraries.
# 2. Detecting available processing hardware.
# 3. Loading the configured Whisper speech recognition model.
# 4. Recording audio using the configured microphone.
# 5. Converting recorded speech into written text.
# 6. Returning the recognized text to input_manager.py.
#
# During normal JARVIS startup, execution enters listen.py
# when input_manager.py reaches RUN 4.3.
#
# This file is imported through that path only when
# microphone input is enabled in config.py.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Import the libraries and configuration settings needed
# to record microphone audio and recognize spoken words.
# ============================================================

import sounddevice as sd # RUN 4.3.1 — IMPORT — Import sounddevice using the shorter name sd so listen() can record audio from the selected microphone.
import ctranslate2  # RUN 4.3.2 — IMPORT — Import ctranslate2 so JARVIS can determine whether a CUDA-compatible GPU is available for speech recognition.
from faster_whisper import WhisperModel  # RUN 4.3.3 — IMPORT — Import WhisperModel so JARVIS can load a speech recognition model that converts recorded speech into text.
from config import microphone_device, whisper_model_name  # RUN 4.3.4 — IMPORT — Retrieve the selected microphone and Whisper model name from the already-loaded config.py.

# ============================================================
# SELECT THE PROCESSING DEVICE — STARTUP
# Determine whether JARVIS can use an NVIDIA GPU to
# perform speech recognition.
#
# If a CUDA-compatible GPU is available, select the GPU.
# Otherwise, select the computer's CPU.
#
# This allows JARVIS to select the processing hardware
# automatically when transferred to another computer.
# ============================================================


if ctranslate2.get_cuda_device_count() > 0: # RUN 4.3.5 — CHECK — Determine whether at least one CUDA-compatible GPU is detected. If True, continue to RUN 4.3.6. Otherwise, skip to RUN 4.3.9.
    import torch   # RUN 4.3.6 — IMPORT — Import PyTorch when a CUDA-compatible GPU is detected.
    whisper_device = "cuda"  # RUN 4.3.7 — ASSIGN — Select the NVIDIA GPU to perform the calculations required to recognize spoken words.
    whisper_compute_type =  "float16"   # RUN 4.3.8 — ASSIGN — Select 16-bit floating-point calculations to reduce memory usage and support efficient GPU processing. Continue to RUN 4.3.12.
else: # RUN 4.3.9 — CONDITIONAL — Execute this block if no CUDA-compatible GPU was detected. Continue to RUN 4.3.10.
    whisper_device = "cpu" # RUN 4.3.10 — ASSIGN — Select the computer's CPU to perform speech recognition when a CUDA-compatible GPU is unavailable.
    whisper_compute_type = "int8"  # RUN 4.3.11 — ASSIGN — Select 8-bit integer computation to reduce memory usage and support efficient CPU processing.

# After either processing device has been selected,
# continue to RUN 4.3.12.


# ============================================================
# LOAD THE WHISPER MODEL — STARTUP
# Load the speech recognition model selected in config.py
# using the previously selected processing device and
# computation type.
#
# Loading the model during startup allows JARVIS to reuse
# it each time the user speaks without loading it again.
# ============================================================

whisper_model = WhisperModel(whisper_model_name, device=whisper_device, compute_type=whisper_compute_type)  # RUN 4.3.12 — LOAD — Load the selected Whisper model using the configured processing device and computation type. Store the loaded model in whisper_model so listen() can use it to recognize speech.

# ============================================================
# RECORD MICROPHONE AUDIO
# This function records the user's spoken message and
# converts the recorded audio into written text.
#
# When microphone_input() in input_manager.py calls
# listen() at RUN 6.8.14, the recording duration selected
# in config.py is passed into the duration parameter.
#
# Execution begins at RUN 6.8.14.1.
# ============================================================

def listen(duration): # RUN 4.3.13 — DEFINE — Define the function responsible for recording and recognizing spoken messages. Skip its body during startup, finish loading listen.py, return to input_manager.py at RUN 4.3 and continue to RUN 4.4.
    sample_rate = 16000 # RUN 6.8.14.1 — ASSIGN — Set the microphone to capture 16,000 audio samples per second so the recording matches Whisper's expected sample rate.
    channels = 1   # RUN 6.8.14.2 — ASSIGN — Select one audio channel, also known as mono audio, so Whisper receives a single audio signal.

    # ========================================================
    # BEGIN RECORDING THE USER'S VOICE
    # Multiply the sample rate by the recording duration
    # to determine how many audio frames to capture.
    #
    # Example using a five-second recording:
    #
    # 16,000 samples per second × 5 seconds = 80,000 samples.
    #
    # Each sample represents the audio signal's amplitude
    # at a particular moment during the recording.
    # ========================================================

    recording = sd.rec(sample_rate * duration,sample_rate,channels, device=microphone_device)   # RUN 6.8.14.3 — CALL — Calculate the required number of audio frames and begin recording through the selected microphone. Store the NumPy array being filled with audio samples in recording.

    sd.wait()   # RUN 6.8.14.4 — WAIT — Pause the microphone thread until recording finishes so JARVIS does not attempt to recognize speech from an incomplete recording.

    # ========================================================
    # PREPARE THE RECORDING FOR WHISPER
    # sounddevice returns audio samples in an array containing
    # separate dimensions for audio frames and channels.
    #
    # Since JARVIS records using one channel, flatten the
    # array into a single sequence of audio samples.
    # ========================================================

    recording = recording.flatten()  # RUN 6.8.14.5 — CONVERT — Convert the recorded audio into a one-dimensional NumPy array so Whisper can process the individual audio samples.

    # ========================================================
    # TRANSCRIBE THE RECORDED AUDIO
    # Pass the recorded audio to Whisper so it can identify
    # the words spoken by the user.
    #
    # Whisper returns two pieces of information:
    #
    # segments — A generator that produces sections of
    #            recognized speech as they are requested.
    #
    # info     — Additional transcription information,
    #            such as the detected language and duration.
    # ========================================================

    segments, info = whisper_model.transcribe(recording)  # RUN 6.8.14.6 — CALL — Pass the recorded audio into Whisper's transcribe() function. Store the speech segment generator in segments and the additional transcription information in info.

    # ========================================================
    # COMBINE THE RECOGNIZED SPEECH
    # Whisper may divide the user's spoken message into
    # multiple sections of recognized text.
    #
    # Retrieve each section and combine its words into
    # one complete message.
    #
    # Example:
    #
    # First section  — "What is"
    # Second section — " my favorite"
    # Third section  — " color?"
    #
    # Completed message — "What is my favorite color?"
    # ========================================================

    recognized_text = ""   # RUN 6.8.14.7 — ASSIGN — Create an empty string to hold the words Whisper recognizes in the user's recording.
    for speech_section in segments: # RUN 6.8.14.8 — LOOP — Request each speech segment from Whisper and store it in speech_section. Continue to RUN 6.8.14.9 for each segment. Once finished, continue to RUN 6.8.14.10.
        recognized_text += speech_section.text   # RUN 6.8.14.9 — APPEND — Retrieve the recognized words from the current speech segment and add them to the end of recognized_text.

        # Return to RUN 6.8.14.8 to retrieve the next
        # section of recognized speech.
        #
        # Once all speech segments have been processed,
        # exit the loop and continue to RUN 6.8.14.10.
        #
        # If Whisper does not produce any speech segments,
        # recognized_text remains an empty string.

        # ========================================================
        # RETURN THE RECOGNIZED TEXT
        # Return the completed message to the microphone thread
        # so JARVIS can determine whether any speech was recognized
        # before adding the message to the shared message queue.
        # ========================================================

    return recognized_text # RUN 6.8.14.10 — RETURN — Return the completed text to microphone_input() in input_manager.py at RUN 6.8.14, where it is stored in spoken_message. Continue to RUN 6.8.15.

# ============================================================
# RETURN TO THE INPUT MANAGER PROGRAM
#
# DURING STARTUP
# After defining listen() at RUN 4.3.13, finish loading
# listen.py, return to input_manager.py at RUN 4.3
# and continue to RUN 4.4.
#
# DURING MICROPHONE RECORDING
# Return the recognized text to microphone_input()
# in input_manager.py at RUN 6.8.14.
#
# RUN 6.8.15 checks whether spoken_message contains
# anything other than an empty string.
#
# If True, continue to RUN 6.8.16 and add the recognized
# message to the shared message queue.
#
# If False, return to RUN 6.8.1 and begin another
# microphone input cycle.
# ============================================================



