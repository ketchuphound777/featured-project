# ============================================================
# INPUT MANAGER PROGRAM
# This file controls how JARVIS receives typed and spoken
# messages independently of the main conversation thread.
#
# This file is responsible for:
# 1. Loading the enabled input methods.
# 2. Configuring the F8 microphone activation shortcut.
# 3. Creating a shared message queue.
# 4. Creating signals that coordinate JARVIS's threads.
# 5. Receiving typed messages from the keyboard.
# 6. Monitoring wake-word and manual microphone activation.
# 7. Retrieving recognized speech from listen.py.
# 8. Sending typed and spoken messages to main.py.
# 9. Creating and starting the enabled input threads.
#
# During normal JARVIS startup, execution enters
# input_manager.py when main.py reaches RUN 4.
# ============================================================


# ============================================================
# IMPORT INPUT CONFIGURATION SETTINGS — STARTUP
# Retrieve the settings that determine how JARVIS receives
# messages and how long the microphone records audio.
# ============================================================

from config import wake_word_enabled, keyboard_enabled, microphone_enabled, recording_duration # RUN 4.1 — IMPORT — Retrieve the wake-word, keyboard, microphone and recording duration settings from the already-loaded config.py.

# ============================================================
# LOAD MICROPHONE AND WAKE-WORD FUNCTIONS — STARTUP
# Only load the speech recognition and wake-word models
# when their corresponding features are enabled.
#
# This prevents JARVIS from unnecessarily loading models
# that will not be used during the current program run.
# ============================================================

if microphone_enabled == True:   # RUN 4.2 — CHECK — Determine whether microphone input is enabled in config.py. If True, continue to RUN 4.3. Otherwise, skip to RUN 4.6.
    from listen import listen  # RUN 4.3 — IMPORT — Enter listen.py at RUN 4.3.1 and import listen() so JARVIS can record microphone audio and convert spoken words into text. Return here and continue to RUN 4.4.
    if wake_word_enabled == True: # RUN 4.4 — CHECK — Determine whether wake-word detection is enabled in config.py. If True, continue to RUN 4.5. Otherwise, skip to RUN 4.6.
        from wake_word import detect_wake_word  # RUN 4.5 — IMPORT — Enter wake_word.py at RUN 4.5.1 and import detect_wake_word() so JARVIS can recognize his wake word. Return here and continue to RUN 4.6.

# ============================================================
# LOAD KEYBOARD INPUT LIBRARIES — STARTUP
# Only load the keyboard input features when keyboard
# input is enabled in config.py.
#
# These libraries allow JARVIS to receive typed messages,
# display responses while the user is typing and recognize
# keyboard shortcuts.
# ============================================================

if keyboard_enabled == True:  # RUN 4.6 — CHECK — Determine whether keyboard input is enabled in config.py. If True, continue to RUN 4.7. Otherwise, skip to RUN 4.13.
    from prompt_toolkit import prompt # RUN 4.7 — IMPORT — Import prompt() so keyboard_input() can display the input prompt and receive typed messages from the user.
    from prompt_toolkit.patch_stdout import patch_stdout # RUN 4.8 — IMPORT — Import patch_stdout() so JARVIS can print responses without disrupting the message the user is currently typing.
    from prompt_toolkit.key_binding import KeyBindings  # RUN 4.9 — IMPORT — Import KeyBindings so JARVIS can assign functions to specific keyboard shortcuts.

    # ========================================================
    # CONFIGURE THE F8 MICROPHONE SHORTCUT — STARTUP
    # Assign the F8 key to activate_microphone() so the
    # user can manually activate speech recognition without
    # saying JARVIS's wake word.
    # ========================================================

    keybindings = KeyBindings()  # RUN 4.10 — ASSIGN — Create an object to store the keyboard shortcuts JARVIS should recognize while receiving keyboard input.
    @keybindings.add('f8')   # RUN 4.11 — REGISTER — Prepare the F8 keyboard shortcut so the function defined immediately below is registered as its handler.
    def activate_microphone(event):  # RUN 4.12 — DEFINE — Define activate_microphone() and register it with F8. Skip its body during startup and continue to RUN 4.13.
        if microphone_enabled == True:  # RUN 6.5.3.1 — CHECK — Determine whether microphone input is enabled. If True, continue to RUN 6.5.3.2. Otherwise, finish the function and return to prompt() at RUN 6.5.3.
            microphone_event.set()  # RUN 6.5.3.2 — SIGNAL — Turn on the microphone activation signal so the microphone thread knows the user wants to begin speaking.

            # If the microphone thread is waiting for activation
            # at RUN 6.8.10, the signal allows it to continue.
            #
            # If the microphone thread is monitoring the wake
            # word at RUN 6.8.6, detect_wake_word() can detect
            # the manual activation signal and return.
            #
            # Finish activate_microphone() and return control
            # to prompt() at RUN 6.5.3.
            #
            # Pressing F8 does not submit the typed message.

            # ============================================================
            # IMPORT THREADING AND MESSAGE MANAGEMENT LIBRARIES — STARTUP
            # Import the libraries needed to run input methods
            # independently, transfer messages between threads and
            # temporarily pause the microphone thread.
            # ============================================================

import threading # RUN 4.13 — IMPORT — Import threading so JARVIS can create independent keyboard and microphone threads and shared event signals.
import queue # RUN 4.14 — IMPORT — Import queue so JARVIS can safely transfer typed and spoken messages from the input threads to the main thread.
import time # RUN 4.15 — IMPORT — Import time so microphone_input() can temporarily pause its thread while JARVIS is busy.

# ============================================================
# CREATE THE SHARED MESSAGE QUEUE — STARTUP
# Both the keyboard and microphone threads place incoming
# messages into the same queue.
#
# The main thread retrieves these messages one at a time
# in the order they were added.
#
# This follows the First In, First Out (FIFO) principle.
# ============================================================

message_queue = queue.Queue()   # RUN 4.16 — ASSIGN — Create an empty thread-safe queue to hold incoming keyboard and microphone messages until main.py retrieves them at RUN 10.

# ============================================================
# CREATE SHARED THREAD SIGNALS — STARTUP
# A threading.Event acts as an on/off signal that different
# threads can use to communicate with one another.
#
# .set()    — Turn the signal on.
# .clear()  — Turn the signal off.
# .is_set() — Check whether the signal is currently on.
# .wait()   — Pause the calling thread until the signal
#             turns on or an optional timeout expires.
#
# Each event starts with its signal turned off.
# ============================================================


microphone_event = threading.Event() # RUN 4.17 — ASSIGN — Create an activation signal that allows the F8 shortcut or wake-word detection to tell the microphone thread to begin recording.


jarvis_busy_event = threading.Event()   # RUN 4.18 — ASSIGN — Create a shared signal that allows main.py to tell the microphone thread when JARVIS is processing a message or speaking.
shutdown_event = threading.Event() # RUN 4.19 — ASSIGN — Create a shared shutdown signal that main.py activates at RUN 22 to inform the recovery thread that JARVIS is shutting down.


# ============================================================
# RECEIVE KEYBOARD INPUT
# This function continuously receives typed messages from
# the user and places them into the shared message queue.
#
# The keyboard thread operates independently of the main
# thread so the user can type while JARVIS is processing
# or speaking a previous response.
#
# When start_input_thread() starts the keyboard thread
# at RUN 6.5, execution begins at RUN 6.5.1.
# ============================================================

def keyboard_input(): # RUN 4.20 — DEFINE — Define the function responsible for receiving typed messages. Skip its body during startup and continue to RUN 4.21.
    with patch_stdout():  # RUN 6.5.1 — CONFIGURE — Allow other threads to print messages above the keyboard prompt without disrupting the text the user is currently typing.
        while True:  # RUN 6.5.2 — LOOP — Continuously repeat the keyboard input process while the thread is running. Begin each iteration at RUN 6.5.3.
            comment = prompt("You ", key_bindings=keybindings) # RUN 6.5.3 — WAIT — Display "You " and wait for the user to submit a message. Store the submitted text in comment. If F8 is pressed, enter activate_microphone() at RUN 6.5.3.1.
            message_queue.put(comment) # RUN 6.5.4 — ADD — Place the typed message into the shared message queue so main.py can retrieve it at RUN 10.

            # Return to RUN 6.5.2 and wait for another
            # typed message.
            #
            # If main.py is waiting at RUN 10, adding a message
            # allows the main thread to retrieve it and continue.
            #
            # The keyboard thread does not wait for JARVIS
            # to finish processing the submitted message.


# ============================================================
# RECEIVE MICROPHONE INPUT
# This function monitors microphone activation, records
# spoken messages and sends recognized text to main.py.
#
# The microphone can be activated through:
#
# 1. Manual activation using the F8 keyboard shortcut.
# 2. Automatic activation using JARVIS's wake word.
#
# When start_input_thread() starts the microphone thread
# at RUN 6.8, execution begins at RUN 6.8.1.
# ============================================================

def microphone_input(): # RUN 4.21 — DEFINE — Define the function responsible for receiving spoken messages. Skip its body during startup and continue to RUN 4.22.
    while True:   # RUN 6.8.1 — LOOP — Continuously repeat the microphone input process while the thread is running. Begin each iteration at RUN 6.8.2.

        # ====================================================
        # CHECK WHETHER JARVIS IS BUSY
        # main.py turns on jarvis_busy_event at RUN 13 when
        # JARVIS begins processing a message.
        #
        # The signal is turned off at RUN 20 after JARVIS
        # finishes processing speech playback or handles
        # a voice error.
        #
        # Checking this signal helps prevent JARVIS from
        # treating his own speech as a new user message.
        # ====================================================

        if jarvis_busy_event.is_set(): # RUN 6.8.2 — CHECK — Determine whether JARVIS is currently processing a message or speaking. If True, continue to RUN 6.8.3. Otherwise, skip to RUN 6.8.5.
            time.sleep(0.1) # RUN 6.8.3 — WAIT — Pause the microphone thread for one-tenth of a second to prevent it from continuously checking the busy signal and unnecessarily consuming CPU resources.
            continue  # RUN 6.8.4 — CONTINUE — Skip the remaining microphone instructions and return to RUN 6.8.1 to check whether JARVIS is still busy.

            # ====================================================
            # CHECK WHETHER WAKE-WORD DETECTION IS ENABLED
            # If wake-word detection is enabled, monitor the
            # microphone for JARVIS's wake word or manual
            # activation using F8.
            #
            # If wake-word detection is disabled, skip directly
            # to waiting for the microphone activation signal.
            # ====================================================

        if wake_word_enabled == True:  # RUN 6.8.5 — CHECK — Determine whether wake-word detection is enabled in config.py. If True, continue to RUN 6.8.6. Otherwise, skip to RUN 6.8.10.
            detect_wake_word(microphone_event, jarvis_busy_event)   # RUN 6.8.6 — CALL — Pass the microphone activation and busy signals into detect_wake_word() in wake_word.py at RUN 6.8.6.1. Wait for wake-word detection to finish and continue to RUN 6.8.7.

            # =================================================
            # CHECK WHETHER JARVIS BECAME BUSY
            # JARVIS may have started processing a keyboard
            # message while the microphone thread was waiting
            # for the wake word.
            #
            # Check the busy signal again before allowing
            # speech recognition to proceed.
            # =================================================

            if jarvis_busy_event.is_set() == True: # RUN 6.8.7 — CHECK — Determine whether JARVIS became busy while detect_wake_word() was running. If True, continue to RUN 6.8.8. Otherwise, skip to RUN 6.8.9.
                continue # RUN 6.8.8 — CONTINUE — Skip microphone recording because JARVIS is busy. Return to RUN 6.8.1 to begin another microphone cycle.
            microphone_event.set()  # RUN 6.8.9 — SIGNAL — Turn on the microphone activation signal so recording can proceed after wake-word detection or manual activation.

        # ====================================================
        # WAIT FOR MICROPHONE ACTIVATION
        # Both microphone activation methods use the same
        # event to begin speech recognition.
        #
        # If the user pressed F8, activate_microphone()
        # turned on the signal at RUN 6.5.3.2.
        #
        # If wake-word detection finished while JARVIS was
        # available, the signal was turned on at RUN 6.8.9.
        # ====================================================

        microphone_event.wait() # RUN 6.8.10 — WAIT — If the microphone activation signal is off, pause the microphone thread until it turns on. If it is already on, immediately continue to RUN 6.8.11.
        microphone_event.clear()  # RUN 6.8.11 — SIGNAL — Turn off the microphone activation signal so the current activation does not repeatedly trigger new recordings.

        # ====================================================
        # PREPARE AND RECORD THE SPOKEN MESSAGE
        # Retrieve the recording duration selected in config.py
        # and inform the user that JARVIS is ready to listen.
        # ====================================================

        duration = recording_duration   # RUN 6.8.12 — ASSIGN — Store the configured number of seconds JARVIS should record microphone audio in duration.
        print("Listening...")  # RUN 6.8.13 — DISPLAY — Inform the user that JARVIS is about to begin recording their spoken message.
        spoken_message = listen(duration)  # RUN 6.8.14 — CALL — Pass the recording duration into listen() in listen.py at RUN 6.8.14.1. Wait for microphone recording and speech recognition to finish and store the returned text in spoken_message. Continue to RUN 6.8.15.

        # ====================================================
        # VERIFY AND SUBMIT THE SPOKEN MESSAGE
        # Check whether speech recognition returned any text
        # before sending the message to the main thread.
        # ====================================================

        if spoken_message != "":  # RUN 6.8.15 — CHECK — Determine whether speech recognition returned something other than an empty string. If True, continue to RUN 6.8.16. Otherwise, return to RUN 6.8.1.
            message_queue.put(spoken_message)   # RUN 6.8.16 — ADD — Place the recognized speech into the shared message queue so main.py can retrieve it at RUN 10.

            # Return to RUN 6.8.1 to begin another microphone cycle.
            #
            # If main.py is waiting at RUN 10, adding a message
            # allows the main thread to retrieve it and continue.
            #
            # Typed and spoken messages are processed through
            # the same conversation loop in main.py.

            # ============================================================
            # CREATE AND START THE INPUT THREADS
            # This function determines which input methods are enabled
            # and starts a separate thread for each enabled method.
            #
            # The keyboard and microphone threads are daemon threads.
            # This allows Python to finish shutting down when all
            # non-daemon threads have finished, even if an input thread
            # is still waiting for the user.
            #
            # When main.py calls start_input_thread() at RUN 6,
            # execution begins at RUN 6.1.
            # ============================================================


def start_input_thread(): # RUN 4.22 — DEFINE — Define the function responsible for starting the enabled input threads. Skip its body during startup, finish loading input_manager.py, return to main.py at RUN 4 and continue to RUN 5.
    if keyboard_enabled == False and microphone_enabled == False: # RUN 6.1 — CHECK — Determine whether both keyboard and microphone input are disabled. If True, continue to RUN 6.2. Otherwise, skip to RUN 6.3.
        raise ValueError("keyboard_enabled and microphone_enabled are False")  # RUN 6.2 — RAISE — Stop startup and report that JARVIS has no enabled method of receiving messages.

    # ========================================================
    # CREATE AND START THE KEYBOARD THREAD
    # Start keyboard_input() independently of the main
    # conversation thread so JARVIS can continuously
    # receive typed messages.
    # ========================================================

    if keyboard_enabled == True: # RUN 6.3 — CHECK — Determine whether keyboard input is enabled in config.py. If True, continue to RUN 6.4. Otherwise, skip to RUN 6.6.
        keyboard_thread = threading.Thread(target=keyboard_input, daemon=True) # RUN 6.4 — CREATE — Create a daemon thread assigned to execute keyboard_input() and store the thread object in keyboard_thread.
        keyboard_thread.start()    # RUN 6.5 — THREAD — Start keyboard_input() at RUN 6.5.1 in a separate thread so JARVIS can receive typed messages. The main thread continues independently to RUN 6.6.

        # ========================================================
        # CREATE AND START THE MICROPHONE THREAD
        # Start microphone_input() independently of the main
        # conversation and keyboard threads so JARVIS can
        # monitor microphone activation and receive speech.
        #
        # This is a separate if statement so both input threads
        # can operate when both settings are enabled.
        # ========================================================

    if microphone_enabled == True: # RUN 6.6 — CHECK — Determine whether microphone input is enabled in config.py. If True, continue to RUN 6.7. Otherwise, finish start_input_thread() and return to main.py at RUN 6.
        microphone_thread = threading.Thread(target=microphone_input, daemon=True) # RUN 6.7 — CREATE — Create a daemon thread assigned to execute microphone_input() and store the thread object in microphone_thread.
        microphone_thread.start() # RUN 6.8 — THREAD — Start microphone_input() at RUN 6.8.1 in a separate thread so JARVIS can receive spoken messages. Finish start_input_thread() and return to main.py at RUN 6.

        # After the enabled input threads have been started,
        # start_input_thread() automatically returns None.
        #
        # Continue to RUN 7 in main.py to start the background
        # embedding recovery thread.
        #
        # The enabled input threads continue running independently.

    # ============================================================
    # RETURN TO THE MAIN PROGRAM
    #
    # DURING STARTUP
    # After defining start_input_thread() at RUN 4.22,
    # finish loading input_manager.py, return to main.py
    # at RUN 4 and continue to RUN 5.
    #
    # DURING INPUT THREAD CREATION
    # After starting the enabled input threads, return to
    # main.py at RUN 6 and continue to RUN 7.
    #
    # DURING KEYBOARD INPUT
    # keyboard_input() adds typed messages to message_queue
    # at RUN 6.5.4.
    #
    # DURING MICROPHONE INPUT
    # microphone_input() adds recognized spoken messages
    # to message_queue at RUN 6.8.16.
    #
    # DURING CONVERSATION PROCESSING
    # The main thread retrieves the oldest queued message
    # at RUN 10 and continues to RUN 11.
    #
    # DURING SHUTDOWN
    # main.py activates shutdown_event at RUN 22 and waits
    # for the recovery thread to finish at RUN 23.
    #
    # The keyboard and microphone daemon threads do not
    # currently monitor shutdown_event. Python may terminate
    # them when all non-daemon threads have finished.
    # ============================================================
