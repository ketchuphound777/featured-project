# ============================================================
# MAIN PROGRAM
# This is the starting point of JARVIS.
#
# This file is responsible for:
# 1. Loading the necessary modules.
# 2. Starting the enabled input and recovery threads.
# 3. Receiving typed or spoken messages.
# 4. Sending messages to JARVIS's brain.
# 5. Displaying and speaking his responses.
# 6. Repeating the conversation process.
# 7. Coordinating the shutdown of JARVIS.
# ============================================================


# ============================================================
# EXECUTION GUIDE
#
# STARTUP — Executes when JARVIS starts.
# IMPORT — Loads a module or retrieves functions and variables.
# ASSIGN — Stores a value in a variable.
# CALL — Enters a function and waits for it to return.
# DEFINE — Defines a function without executing its body.
# CHECK — Evaluates whether a condition is True or False.
# CONDITIONAL — Executes only when a condition is satisfied.
# LOOP — Repeats a section of code.
# WAIT — Pauses the current thread until something happens.
# THREAD — Starts a separate path of execution.
# LOCK — Prevents other threads using the same lock from entering.
# TRY — Executes code while allowing exceptions to be handled.
# EXCEPT — Handles a specified exception.
# FINALLY — Executes when leaving a try block.
# BREAK — Exits the current loop.
# RETURN — Returns execution or information to the caller.
# DISPLAY — Displays information in the console.
#
# RUN numbers identify execution steps, not line numbers.
# Decimal numbers identify execution inside another step.
# Conditional steps may be skipped.
# Loop steps may execute multiple times.
# Separate threads do not follow one guaranteed execution order.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Python executes a module's startup code when first imported.
# Previously loaded modules are normally retrieved from memory.
# ============================================================

from brain import think  # RUN 1 — IMPORT — Enter brain.py at RUN 1.1 and import think(). Return here and continue to RUN 2.
from voice import speak   # RUN 2 — IMPORT — Enter voice.py at RUN 2.1 and import speak(). Return here and continue to RUN 3.
from textwrap import wrap # RUN 3 — IMPORT — Import Python's wrap() function to divide long responses into smaller pieces.
from input_manager import start_input_thread, message_queue, jarvis_busy_event, shutdown_event  # RUN 4 — IMPORT — Enter input_manager.py at RUN 4.1 and import the input function, message queue and shared signals. Continue to RUN 5.
from recovery import start_recovery_thread # RUN 5 — IMPORT — Enter recovery.py at RUN 5.1 and import start_recovery_thread(). Return here and continue to RUN 6.

# ============================================================
# START THE BACKGROUND THREADS
# Start the enabled keyboard and microphone threads so JARVIS
# can receive messages independently of the main thread.
#
# Start the recovery thread so missing or outdated embeddings
# can be repaired while conversations continue.
# ============================================================

start_input_thread()  # RUN 6 — CALL — Enter start_input_thread() in input_manager.py at RUN 6.1 and start the enabled input threads. Return here and continue to RUN 7.
recovery_thread = start_recovery_thread(shutdown_event) # RUN 7 — CALL — Pass shutdown_event into start_recovery_thread() in recovery.py at RUN 7.1. Store the returned thread object in recovery_thread so JARVIS can wait for it during shutdown. Continue to RUN 8.
# ============================================================
# MAIN CONVERSATION LOOP
# Both typed and spoken messages enter the same message queue.
# The main thread processes one message at a time.
# ============================================================
try: # RUN 8 — TRY — Run the conversation loop so the shutdown instructions at RUN 21 execute when leaving this block.
    while True:   # RUN 9 — LOOP — Repeat the conversation process until JARVIS exits or an unhandled error occurs.
        comment = message_queue.get()   # RUN 10 — WAIT — Wait for the oldest available message, remove it from the queue and store it in comment.

        # ====================================================
        # CHECK FOR A SHUTDOWN REQUEST
        # Exit the conversation loop if the received message
        # exactly matches "exit".
        # ====================================================

        if comment == "exit":  # RUN 11 — CHECK — Determine whether the received message exactly matches "exit". If True, continue to RUN 12. Otherwise, skip to RUN 13.
            break # RUN 12 — BREAK — Exit the conversation loop and continue to RUN 21.

            # ====================================================
            # PROCESS THE USER'S MESSAGE
            # Notify the microphone thread that JARVIS is busy,
            # generate a response and display it in the console.
            # ====================================================

        jarvis_busy_event.set()  # RUN 13 — CALL — Turn on the busy signal so the microphone thread pauses wake-word detection.
        reply_text = think(comment)  # RUN 14 — CALL — Pass the user's message into think() in brain.py at RUN 14.1. Store the returned response in reply_text and continue to RUN 15.
        print(reply_text)  # RUN 15 — DISPLAY — Display JARVIS's complete response in the console.

        # ====================================================
        # TURN JARVIS'S RESPONSE INTO SPEECH
        # Divide the response into smaller pieces and send
        # each piece to voice.py for speech generation.
        # ====================================================
        try: # RUN 16 — TRY — Attempt to speak the response while allowing voice errors to be handled.
            for chunk in wrap(reply_text, width=550, break_long_words=False):  # RUN 17 — LOOP — Divide the response into pieces of up to 550 characters when possible without splitting long words.
                speak(chunk)  # RUN 17.1 — CALL — Enter speak() in voice.py at RUN 17.1.1 and wait for the current piece to finish playing.

                # Return to RUN 17 for the next piece.
                # When all pieces have been spoken successfully,
                # skip RUN 18 and RUN 19 and continue to RUN 20.

        except Exception as error:  # RUN 18 — EXCEPT — Catch an exception during speech generation or playback and store it in error.
            print(f"Voice unavailable: {error}") # RUN 19 — DISPLAY — Display the voice error so the conversation can continue without speech.

        # ====================================================
        # FINISH THE CURRENT CONVERSATION TURN
        # Allow JARVIS to resume wake-word detection and
        # receive another message.
        # ====================================================

        jarvis_busy_event.clear()  # RUN 20 — CALL — Turn off the busy signal so the microphone thread can resume wake-word detection.

        # Return to RUN 9 and wait for another message at RUN 10.

# ============================================================
# SHUT DOWN JARVIS
# Signal the recovery thread to stop and wait for it to
# finish before allowing the main thread to exit.
# ============================================================

finally:  # RUN 21 — FINALLY — Execute the shutdown instructions when the conversation loop ends or an unhandled exception leaves the try block.
    shutdown_event.set()  # RUN 22 — CALL — Turn on the shutdown signal so automatic_recovery() in recovery.py knows to stop.
    recovery_thread.join() # RUN 23 — WAIT — Wait for the recovery thread to finish before the main thread exits.
