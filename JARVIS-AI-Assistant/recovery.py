# ============================================================
# AUTOMATIC EMBEDDING RECOVERY PROGRAM
# This file allows JARVIS to automatically recover missing
# or outdated embeddings without restarting the program.
#
# This file is responsible for:
# 1. Creating and starting the background recovery thread.
# 2. Waiting between recovery attempts.
# 3. Checking whether embedding recovery is necessary.
# 4. Creating a temporary copy of the knowledge base.
# 5. Regenerating missing or outdated embeddings.
# 6. Detecting memory changes made during recovery.
# 7. Safely resetting the recovery flag.
# 8. Handling unexpected recovery errors.
# 9. Stopping the recovery thread during shutdown.
#
# During normal JARVIS startup, execution enters recovery.py
# when main.py reaches RUN 5.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# Import the libraries and existing memory system needed
# to perform automatic background recovery.
# ============================================================

import threading # RUN 5.1 — IMPORT — Import threading so start_recovery_thread() can create a separate thread to recover embeddings while JARVIS continues processing conversations.
import memory # RUN 5.2 — IMPORT — Retrieve the already-loaded memory.py module so recovery can access the current knowledge base, recovery flag, memory lock and indexing functions.

# ============================================================
# AUTOMATIC EMBEDDING RECOVERY
# This function runs independently of the main conversation
# thread and checks whether any embeddings need attention.
#
# If an embedding provider becomes available again after
# a failure, JARVIS can recover the missing embeddings
# without requiring the user to restart the program.
#
# When start_recovery_thread() starts the background thread
# at RUN 7.2, execution of this function begins at RUN 7.2.1.
# ============================================================


def automatic_recovery(shutdown_event): # RUN 5.3 — DEFINE — Define the function responsible for automatically recovering missing and outdated embeddings. Skip its body during startup and continue to RUN 5.4.
    while not shutdown_event.is_set(): # RUN 7.2.1 — LOOP — Determine whether the shutdown signal is still off. If True, continue to RUN 7.2.2. Otherwise, exit the loop and finish the recovery thread.

        # ====================================================
        # WAIT BETWEEN RECOVERY ATTEMPTS
        # Wait 60 seconds before checking whether recovery
        # is necessary to prevent unnecessary CPU usage and
        # repeated requests to unavailable embedding providers.
        #
        # Using shutdown_event.wait() allows the recovery
        # thread to wake up immediately if JARVIS receives
        # a shutdown signal during the waiting period.
        # ====================================================


        if shutdown_event.wait(60) == True: # RUN 7.2.2 — WAIT AND CHECK — Wait up to 60 seconds for the shutdown signal. If the signal is received, continue to RUN 7.2.3. If 60 seconds pass without receiving it, skip to RUN 7.2.4.
            break # RUN 7.2.3 — BREAK — Exit the while loop and finish the recovery thread because JARVIS is shutting down.

            # ====================================================
            # CHECK WHETHER EMBEDDING RECOVERY IS NECESSARY
            # index_memory() in memory.py turns on the recovery
            # flag when a required embedding cannot be generated
            # or successfully saved.
            # ====================================================

        if memory.embedding_recovery_needed: # RUN 7.2.4 — CHECK — Determine whether the recovery flag is True. If True, continue to RUN 7.2.5. Otherwise, return to RUN 7.2.1 and begin another waiting period.
            try: # RUN 7.2.5 — TRY — Attempt to recover missing or outdated embeddings. If an exception occurs inside this block, skip to RUN 7.2.14. Otherwise, begin recovery at RUN 7.2.6.

                # ================================================
                # CREATE A TEMPORARY KNOWLEDGE BASE SNAPSHOT
                # Copy the current knowledge base so recovery
                # can examine memories without holding the
                # memory lock during embedding generation.
                #
                # Also record the current change counter so
                # JARVIS can determine whether any memories
                # were written while recovery was working.
                # ================================================

                with memory.memory_lock: # RUN 7.2.6 — LOCK — Acquire the shared memory lock so another thread using this lock cannot modify the knowledge base while recovery copies it and records the change counter.
                    knowledge_snapshot = memory.knowledge_base.copy() # RUN 7.2.7 — COPY — Create a shallow copy of the current knowledge base so recovery can work from its own dictionary while JARVIS continues learning.
                    snapshot_change_count = memory.knowledge_base_change_count # RUN 7.2.8 — ASSIGN — Store the current number of memory writes so JARVIS can compare it with the change counter after recovery finishes.

                    # Release memory_lock when leaving the with block.
                    # The main thread can now continue performing
                    # protected memory operations while recovery works.

                    # ================================================
                    # RECOVER MISSING AND OUTDATED EMBEDDINGS
                    # Supply the temporary knowledge base snapshot
                    # to the existing indexing function in memory.py.
                    #
                    # Existing valid embeddings are preserved.
                    # Missing or outdated embeddings are regenerated
                    # when the required providers are available.
                    # ================================================


                recovery_successful = memory.index_knowledge_base(memory.embedding_index_path, knowledge_snapshot) # RUN 7.2.9 — CALL — Pass the SQLite database path and temporary knowledge base into index_knowledge_base() in memory.py at RUN 1.6.39.1. Store the returned Boolean in recovery_successful and continue to RUN 7.2.10.

                # ================================================
                # VERIFY THAT RECOVERY IS COMPLETE
                # Before turning off the recovery flag, JARVIS
                # must verify three conditions:
                #
                # 1. All supplied memories indexed successfully.
                # 2. The current knowledge base matches the
                #    original snapshot.
                # 3. The memory change counter has not increased
                #    since the snapshot was created.
                #
                # The change counter also detects situations
                # where a memory changes and then returns to
                # its original value during recovery.
                # ================================================

                with memory.memory_lock: # RUN 7.2.10 — LOCK — Acquire the shared memory lock again so another thread using this lock cannot change the knowledge base or recovery flag between the final checks and resetting the flag.
                    if recovery_successful == True and memory.knowledge_base == knowledge_snapshot and snapshot_change_count == memory.knowledge_base_change_count:  # RUN 7.2.11 — CHECK — Determine whether recovery succeeded, the knowledge base still matches the snapshot and the change counter remains unchanged. If all three conditions are True, continue to RUN 7.2.12. Otherwise, skip to RUN 7.2.13.
                        memory.embedding_recovery_needed = False # RUN 7.2.12 — ASSIGN — Turn off the recovery flag because indexing succeeded and no new memory writes were detected during recovery.

                        # RUN 7.2.13 — RELEASE — Automatically release
                        # memory_lock when execution leaves the with block.
                        #
                        # If any recovery condition was False, the
                        # recovery flag remains unchanged so JARVIS
                        # can attempt recovery again.
                        #
                        # Skip the exception block and return to
                        # RUN 7.2.1 to begin the next recovery cycle.

                        # ====================================================
                        # HANDLE UNEXPECTED RECOVERY ERRORS
                        # Prevent an unexpected exception during recovery
                        # from permanently stopping the background thread.
                        # ====================================================

            except Exception as error: # RUN 7.2.14 — EXCEPTION — Catch an unexpected exception raised during the recovery attempt and store its details in error. Continue to RUN 7.2.15.
                print(f"recovery failure {error}") # RUN 7.2.15 — DISPLAY — Display the recovery error so the user knows why the recovery attempt failed.


              # Return to RUN 7.2.1 to check the shutdown signal
                # and begin another waiting period.
                #
                # If the recovery flag remains True, JARVIS
                # will attempt recovery again after waiting.

    # ========================================================
    # FINISH THE RECOVERY THREAD
    # Once the while loop ends, automatic_recovery() finishes
    # and the background recovery thread stops running.
    #
    # If main.py is waiting at RUN 23 using
    # recovery_thread.join(), the main thread can now
    # finish its shutdown process.
    # ========================================================


# ============================================================
# CREATE AND START THE RECOVERY THREAD
# This function creates a separate thread responsible for
# executing automatic_recovery().
#
# Running recovery in a separate thread allows JARVIS to
# continue receiving and processing messages while missing
# embeddings are being recovered.
#
# When main.py calls start_recovery_thread() at RUN 7,
# execution begins at RUN 7.1.
# ============================================================


def start_recovery_thread(shutdown_event):  # RUN 5.4 — DEFINE — Define the function responsible for creating and starting the recovery thread. Skip its body during startup, finish loading recovery.py, return to main.py at RUN 5 and continue to RUN 6.
    recovery_thread = threading.Thread(target=automatic_recovery, args=(shutdown_event,)) # RUN 7.1 — CREATE — Create a thread assigned to execute automatic_recovery() and supply the shared shutdown_event as its argument. Store the thread object in recovery_thread.
    recovery_thread.start() # RUN 7.2 — THREAD — Start automatic_recovery() at RUN 7.2.1 in a separate thread. The main thread continues independently to RUN 7.3.
    return recovery_thread # RUN 7.3 — RETURN — Return the running thread object to main.py at RUN 7, where it is stored in recovery_thread so main.py can wait for it during shutdown. Continue to RUN 8.


# ============================================================
# RETURN TO THE MAIN PROGRAM
#
# DURING STARTUP
# After defining both recovery functions, return to main.py
# at RUN 5 and continue to RUN 6.
#
# DURING THREAD CREATION
# Return the recovery thread object to main.py at RUN 7
# and continue to RUN 8.
#
# DURING NORMAL OPERATION
# The recovery thread independently repeats RUN 7.2.1
# through RUN 7.2.15 as required while the main thread
# continues processing conversations.
#
# DURING SHUTDOWN
# At RUN 22, main.py calls shutdown_event.set() to inform
# the recovery thread that JARVIS is shutting down.
#
# At RUN 23, main.py calls recovery_thread.join() to wait
# for the recovery thread to finish.
#
# If recovery is waiting, the shutdown signal wakes it.
# If recovery is already indexing memories, it finishes
# the current attempt before checking the shutdown signal
# again and exiting the loop.
# ============================================================
