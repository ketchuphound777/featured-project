# ============================================================
# WAKE-WORD PROGRAM
# This file continuously monitors microphone audio to detect
# JARVIS's wake word when wake-word detection is enabled.
#
# This file is responsible for:
# 1. Loading the necessary wake-word and audio libraries.
# 2. Establishing the custom wake-word model file path.
# 3. Loading the wake-word detection model.
# 4. Continuously monitoring microphone audio.
# 5. Checking manual activation and JARVIS's busy state.
# 6. Evaluating wake-word detection scores.
# 7. Returning control to input_manager.py.
#
# During normal JARVIS startup, execution enters wake_word.py
# when input_manager.py reaches RUN 4.5.
#
# This file is imported through that path only when both
# microphone input and wake-word detection are enabled
# in config.py.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Import the libraries and configuration settings needed
# to monitor microphone audio and recognize JARVIS's
# wake word.
# ============================================================

from openwakeword.model import Model # RUN 4.5.1 — IMPORT — Import Model so JARVIS can load a trained wake-word detection model and use it to recognize his name.
import sounddevice as sd  # RUN 4.5.2 — IMPORT — Import sounddevice using the shorter name sd so detect_wake_word() can continuously receive audio from the microphone.
from config import microphone_device  # RUN 4.5.3 — IMPORT — Retrieve the selected microphone from the already-loaded config.py so JARVIS knows which device to monitor.
from pathlib import Path  # RUN 4.5.4 — IMPORT — Import Path so JARVIS can locate his wake-word model without relying on a specific computer's folder structure.

# ============================================================
# ESTABLISH THE WAKE-WORD MODEL FILE PATH — STARTUP
# Locate the folder containing wake_word.py and construct
# the path to JARVIS's custom wake-word detection model.
#
# Using a path relative to wake_word.py allows the project
# folder to be moved without rewriting the model's address.
# ============================================================

wake_word_folder = Path(__file__).parent   # RUN 4.5.5 — ASSIGN — Retrieve the folder containing wake_word.py and store its location in wake_word_folder.
wake_word_path = wake_word_folder / "models/jarvis_recovery_v1.onnx"  # RUN 4.5.6 — ASSIGN — Construct the path to the trained wake-word model inside the models folder so Model() knows where to find it.

# ============================================================
# LOAD THE WAKE-WORD MODEL — STARTUP
# Load the custom model trained to recognize JARVIS's
# wake word using the ONNX inference framework.
#
# Inference is the process of using a trained model to
# make predictions about new information.
#
# Loading the model during startup allows JARVIS to reuse
# it whenever he needs to listen for his wake word.
# ============================================================

wake_word_model = Model(wakeword_models=[str(wake_word_path)], inference_framework="onnx") # RUN 4.5.7 — LOAD — Convert the model's file path into a string, load the trained model using ONNX and store it in wake_word_model so JARVIS can analyze microphone audio.

# ============================================================
# PREPARE WAKE-WORD DETECTION
# This function continuously monitors microphone audio
# until one of three situations occurs:
#
# 1. JARVIS begins processing a message or speaking.
# 2. The user manually activates the microphone using F8.
# 3. The wake-word model recognizes JARVIS's wake word.
#
# When microphone_input() in input_manager.py calls
# detect_wake_word() at RUN 6.8.6, it supplies the shared
# microphone_event and jarvis_busy_event signals.
#
# Execution begins at RUN 6.8.6.1.
# ============================================================


def detect_wake_word(microphone_event, jarvis_busy_event): # RUN 4.5.8 — DEFINE — Define the function responsible for detecting JARVIS's wake word. Skip its body during startup, finish loading wake_word.py, return to input_manager.py at RUN 4.5 and continue to RUN 4.6.
    wake_word_model.reset()  # RUN 6.8.6.1 — RESET — Clear the model's previous detection history so earlier audio does not influence the new wake-word detection session
    wake_sample_rate = 16000  # RUN 6.8.6.2 — ASSIGN — Set the microphone to capture 16,000 audio samples per second so the incoming audio matches the wake-word model's expected sample rate.
    wake_channels = 1  # RUN 6.8.6.3 — ASSIGN — Select one audio channel, also known as mono audio, so the wake-word model receives a single audio signal.

    # ========================================================
    # OPEN THE MICROPHONE STREAM
    # Continuously receive audio from the microphone so
    # JARVIS can listen for his wake word without knowing
    # in advance when the user will speak.
    #
    # samplerate — Number of audio samples captured per second.
    # channels   — Number of separate audio channels.
    # dtype      — Numerical format used to store each sample.
    # device     — Microphone selected in config.py.
    #
    # The with statement automatically closes the microphone
    # stream when execution leaves the indented block.
    # ========================================================

    with sd.InputStream(samplerate=wake_sample_rate,channels=wake_channels,dtype="int16", device=microphone_device) as recording: # RUN 6.8.6.4 — OPEN — Open a continuous microphone stream using the selected microphone, sample rate, channel count and 16-bit integer audio format. Store the stream in recording.
        while True: # RUN 6.8.6.5 — LOOP — Continuously check JARVIS's status and analyze incoming microphone audio until the function returns. Begin each iteration at RUN 6.8.6.6.

            # ====================================================
            # CHECK WHETHER JARVIS IS BUSY
            # JARVIS may begin processing a typed message
            # while the microphone thread is listening for
            # his wake word.
            #
            # Stop wake-word detection when JARVIS becomes
            # busy to help prevent him from activating
            # speech recognition with his own voice.
            # ====================================================

            if jarvis_busy_event.is_set(): # RUN 6.8.6.6 — CHECK — Determine whether JARVIS has started processing a message or speaking a response. If True, continue to RUN 6.8.6.7. Otherwise, skip to RUN 6.8.6.8.
                return  # RUN 6.8.6.7 — RETURN — Stop wake-word detection because JARVIS is busy, automatically close the microphone stream and return None to microphone_input() in input_manager.py at RUN 6.8.6. Continue to RUN 6.8.7.

            # ====================================================
            # CHECK FOR MANUAL MICROPHONE ACTIVATION
            # The user can manually activate speech recognition
            # by pressing F8 while JARVIS is listening for
            # his wake word.
            #
            # activate_microphone() in input_manager.py turns
            # on microphone_event at RUN 6.5.3.2.
            # ====================================================

            if microphone_event.is_set(): # RUN 6.8.6.8 — CHECK — Determine whether the user has manually activated the microphone using F8. If True, continue to RUN 6.8.6.9. Otherwise, skip to RUN 6.8.6.10.
                return  # RUN 6.8.6.9 — RETURN — Stop waiting for the wake word because the user manually activated the microphone. Automatically close the stream and return None to microphone_input() at RUN 6.8.6. Continue to RUN 6.8.7.

            # ====================================================
            # CAPTURE A SMALL SECTION OF MICROPHONE AUDIO
            # Retrieve 1,280 audio frames at a time so the
            # wake-word model can repeatedly analyze incoming
            # speech without waiting for a complete sentence.
            #
            # At a sample rate of 16,000 samples per second:
            #
            # 1,280 / 16,000 = 0.08 seconds of audio.
            #
            # Each section represents 80 milliseconds of audio.
            #
            # recording.read() returns two pieces of information:
            #
            # audio_chunk — The captured numerical audio samples.
            # audio_lost  — A Boolean indicating whether an input
            #               overflow caused audio to be lost.
            # ====================================================

            audio_chunk,audio_lost = recording.read(frames=1280)  # RUN 6.8.6.10 — READ — Retrieve 80 milliseconds of microphone audio and store the samples in audio_chunk and the overflow status in audio_lost.
            audio_chunk = audio_chunk.flatten() # RUN 6.8.6.11 — CONVERT — Convert the captured audio into a one-dimensional NumPy array so the wake-word model can process the individual audio samples.

            # ====================================================
            # ANALYZE THE MICROPHONE AUDIO
            # Pass the captured audio into the trained model
            # to determine how strongly the incoming speech
            # matches JARVIS's wake word.
            #
            # The model returns a dictionary containing
            # wake-word names and their detection scores.
            #
            # Example:
            #
            # {
            #     "jarvis_recovery_v1": 0.94
            # }
            #
            # A higher detection score indicates a stronger
            # match with the trained wake word.
            # ====================================================

            wake_word_scores = wake_word_model.predict(audio_chunk) # RUN 6.8.6.12 — CALL — Pass the captured microphone audio into the wake-word model and store the returned dictionary of wake-word names and detection scores in wake_word_scores.

            # ====================================================
            # EVALUATE WAKE-WORD DETECTION SCORES
            # Compare each detection score with the minimum
            # score required to activate speech recognition.
            #
            # The current detection threshold is 0.90.
            #
            # Example:
            #
            # 0.35 — Below the threshold. Continue listening.
            # 0.89 — Below the threshold. Continue listening.
            # 0.90 — Meets the threshold. Detect the wake word.
            # 0.97 — Above the threshold. Detect the wake word.
            # ====================================================

            for wake_word_name, detection_score in wake_word_scores.items():  # RUN 6.8.6.13 — LOOP — Retrieve each wake-word name and its corresponding detection score. Continue to RUN 6.8.6.14 for each entry. Once finished, return to RUN 6.8.6.5.
                if detection_score >= 0.90: # RUN 6.8.6.14 — CHECK — Determine whether the detection score meets or exceeds the required threshold of 0.90. If True, continue to RUN 6.8.6.15. Otherwise, return to RUN 6.8.6.13.
                    return wake_word_name  # RUN 6.8.6.15 — RETURN — Return the recognized wake-word name to microphone_input() in input_manager.py at RUN 6.8.6 and automatically close the microphone stream. Continue to RUN 6.8.7.

                    # If the detection score is below 0.90,
                    # return to RUN 6.8.6.13 to check any
                    # remaining wake-word detection scores.

                    # If no detection score meets the required threshold,
                    # return to RUN 6.8.6.5 to check the shared signals
                    # and retrieve another section of microphone audio.

                    # ============================================================
                    # RETURN TO THE INPUT MANAGER PROGRAM
                    #
                    # DURING STARTUP
                    # After defining detect_wake_word() at RUN 4.5.8,
                    # finish loading wake_word.py, return to input_manager.py
                    # at RUN 4.5 and continue to RUN 4.6.
                    #
                    # DURING WAKE-WORD DETECTION
                    # detect_wake_word() can finish normally in three ways:
                    #
                    # RUN 6.8.6.7
                    # JARVIS became busy. Return None.
                    #
                    # RUN 6.8.6.9
                    # The user manually activated the microphone. Return None.
                    #
                    # RUN 6.8.6.15
                    # The model recognized the wake word. Return wake_word_name.
                    #
                    # All three return paths automatically close the microphone
                    # stream and return control to microphone_input() in
                    # input_manager.py at RUN 6.8.6.
                    #
                    # microphone_input() does not store the returned value.
                    # It continues to RUN 6.8.7 to check whether JARVIS is busy.
                    #
                    # If JARVIS is busy, continue to RUN 6.8.8 and restart
                    # the microphone input loop.
                    #
                    # Otherwise, continue to RUN 6.8.9 to activate the
                    # microphone and proceed toward speech recognition.
                    # ============================================================
