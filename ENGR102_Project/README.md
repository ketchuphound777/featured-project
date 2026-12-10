This project is a software design concept for a smart transit‑management system that uses GPS, schedule data, and traffic‑signal communication to keep buses and trains running on time.
The system monitors vehicle location, predicts arrival times, and automatically adjusts traffic signals or vehicle speed based on whether the vehicle is early, late, or on schedule.

Project Overview
The system uses real‑time GPS data to determine whether a bus or train is ahead of schedule, behind schedule, or on time. Based on that status, the software can:

Give buses or trains priority at traffic lights when they’re late

Slow down vehicles or extend red lights when they’re early

Recommend alternate routes during congestion

Enforce safe speeds in restricted zones

Track boarding efficiency to reduce stop delays

This project includes data design, logic gates, pseudocode, functions, test cases, and flowcharts that outline how the system operates.

Key Software Components
1. GPS Tracking System
Tracks real‑time vehicle location and speed, displaying movement on a live map.

2. AI Route System
Uses GPS + traffic incident data to recommend alternate routes when congestion or accidents occur.

3. Schedule Tracking System
Compares real‑time arrival data with scheduled arrival times to determine early/on‑time/late status.

4. Traffic Light Priority System
Communicates with traffic signals to give priority to late buses or trains approaching intersections.

5. Safety System
Automatically reduces speed in restricted zones or when speeding is detected.

Logic Gates Used
AND Gate — Combines GPS + map data to enable live tracking

OR Gate — Triggers speed reduction if speeding OR in a restricted zone

XOR Gate — Detects mismatches between scheduled vs actual arrival times

Test Cases Included
Two systems include full test tables:

Traffic Light Priority System

Schedule Tracking System

Each table covers normal, edge, and failure scenarios.

Flowchart
A high‑level flowchart shows how the system:

Reads GPS data

Computes ETA

Determines schedule status

Adjusts traffic signals or proceeds normally

Target Users
Public transit riders

Bus and train operators

Transit agencies looking to improve reliability

Target Engineers
Software engineers working on GPS systems

Engineers designing traffic‑signal communication protocols

Developers implementing real‑time transit automation

Images Included
Live GPS bus‑tracking software screenshot

Diagram showing how traffic signals adjust for bus priority

Files in This Folder
ENGR102 Final Portfolio Project – Design Document (PDF)

README.md (this file)

6. Boarding Efficiency System
Monitors passenger boarding/exiting times to identify causes of stop delays.
