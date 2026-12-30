# ============================================================
# MEMORY BENCHMARK PROGRAM
# This file evaluates JARVIS's memory retrieval performance.
#
# This file is responsible for:
# 1. Defining test questions and expected memory IDs.
# 2. Measuring memory retrieval time.
# 3. Checking whether the correct memory ranks first.
# 4. Handling empty retrieval results.
# 5. Calculating overall test accuracy.
# 6. Calculating average retrieval time.
#
# This benchmark allows memory retrieval performance to be
# compared before and after modifications to the memory system.
# ============================================================


# ============================================================
# IMPORTS — STARTUP
# ============================================================

import time # RUN BENCH.1 — Import Python's timing module.
from memory import rank_memories, embedding_index_path  # RUN BENCH.2 — Load memory.py if it has not already been loaded, and import the memory ranking function and SQLite database path.

# ============================================================
# TEST QUESTIONS AND TRACKING VARIABLES
# Store the questions, expected memory IDs, and variables
# used to track accuracy and retrieval time.
# ============================================================

test_questions ={"What is my favorite animal?": "favorite_animal",
                 "What is my favorite color?": "favorite_color",
                 "What is my favorite dessert?": "favorite_dessert",
                 "Which programming language do I prefer?": "favorite_programming_language",
                 "What is my friend's name?": "friends",
                 "What is my cousin's name?": "cousin_name",
                 "What is my robotic arm budget?": "robotic_arm_budget",
                 "What is my favorie colr?": "favorite_color",
                 "Which animal do I like the most?": "favorite_animal"} # RUN BENCH.3 — Create a dictionary containing test questions as keys and their expected memory IDs as values.
passed_tests = 0 # RUN BENCH.4 — Store the number of successfully passed tests, starting at zero.
total_retrieval_time = 0 # RUN BENCH.5 — Store the combined retrieval time of all tests, starting at zero.

# ============================================================
# MEMORY RETRIEVAL BENCHMARK
# Retrieve relevant memories for each question and measure
# how long the retrieval process takes.
# ============================================================

for text, expected_memory_id in test_questions.items(): # RUN BENCH.6 — LOOP — Retrieve each question and its corresponding expected memory ID from the test_questions dictionary.
    start_time = time.perf_counter()  # RUN BENCH.7 — Record the timer value before memory retrieval begins.
    retrieved_memories = rank_memories(embedding_index_path, text, 5) # RUN BENCH.8 — CALL — Retrieve and rank up to five relevant memories, then store the returned list of tuples.
    end_time = time.perf_counter()  # RUN BENCH.9 — Record the timer value after memory retrieval finishes.
    retrieval_time = end_time - start_time # RUN BENCH.10 — Subtract the starting time from the ending time to calculate the elapsed time in seconds.
    total_retrieval_time += retrieval_time # RUN BENCH.11 — Add the current question's retrieval time to the combined retrieval time.
    print(f"Retrieval time: {retrieval_time:.4f} seconds")  # RUN BENCH.12 — Display the current retrieval time rounded to four decimal places.
    print(retrieved_memories) # RUN BENCH.13 — Display the retrieved memory IDs and their similarity scores.

    # ============================================================
    # VERIFY MEMORY RETRIEVAL ACCURACY
    # Check whether any memories were retrieved before accessing
    # the highest-ranked memory.
    # ============================================================

    if len(retrieved_memories) >= 1: # RUN BENCH.14 — CHECK — Determine whether the retrieval process returned at least one memory.
        actual_memory_id = retrieved_memories[0][0]  # RUN BENCH.15 — Access the first tuple in the ranked list, then extract its memory ID.
        if actual_memory_id == expected_memory_id:   # RUN BENCH.16 — CHECK — Determine whether the highest-ranked memory ID matches the expected memory ID.
            print("Test passed Yay!")  # RUN BENCH.17 — CONDITIONAL — Display a success message if the memory IDs match.
            passed_tests += 1  # RUN BENCH.18 — Increase the number of successfully passed tests by one.
        else:  # RUN BENCH.19 — CONDITIONAL — Execute this block if the memory IDs do not match.
            print("Test failed =(")  # RUN BENCH.20 — Display a failure message because the expected memory did not rank first.
    else:# RUN BENCH.21 — CONDITIONAL — Execute this block if no memories were retrieved.
        print("No memory found. Test failed =(")   # RUN BENCH.22 — Display a failure message without attempting to access an empty list.

        # Return to RUN BENCH.6 and repeat the process for the next
        # test question. Once all questions have been tested,
        # exit the loop and continue to RUN BENCH.23.

        # ============================================================
        # FINAL BENCHMARK RESULTS
        # Calculate overall retrieval accuracy and average retrieval
        # time after all test questions have been processed.
        # ============================================================
test_accuracy = passed_tests / len(test_questions) * 100 # RUN BENCH.23 — Divide the number of passed tests by the total number of questions, then multiply by 100 to calculate first-place retrieval accuracy.
print(f"Test accuracy: {test_accuracy:.4f} %") # RUN BENCH.24 — Display the overall accuracy percentage rounded to four decimal places.
average_retrieval_time = total_retrieval_time / len(test_questions)  # RUN BENCH.25 — Divide the combined retrieval time by the total number of questions to calculate the average retrieval time.
print(f"Average retrieval time: {average_retrieval_time:.4f} seconds") # RUN BENCH.26 — Display the average retrieval time rounded to four decimal places.
