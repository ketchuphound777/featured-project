# J.A.R.V.I.S. — Personal AI Assistant

**Developer:** Tyler Velez  
**Project Status:** Work in Progress | Active Development  
**Current Version:** V2  
**Current Programming Language:** Python  
**Last Updated:** December 29, 2026

## Overview

JARVIS is a personal AI assistant inspired by JARVIS from the Iron Man films. I started this project to challenge myself and expand my knowledge of programming, artificial intelligence, software engineering, and systems integration.

This project is currently under active development and is far from a finished product. As I gain experience with new programming languages, technologies, and engineering concepts, I intend to continue expanding his capabilities.

My long-term vision extends beyond a traditional AI assistant. I would eventually like to explore integrating JARVIS with robotics, physical hardware, computer systems, and other technologies. I want this project to evolve alongside my education and technical experience without limiting its potential to a predefined roadmap.

## Current Capabilities

### Artificial Intelligence

- Modular software architecture
- Interchangeable AI models and providers
- Local AI integration through Ollama
- Cloud-based AI integration through OpenAI
- OpenAI Responses API integration
- Internet search and research through Tavily
- Centralized configuration settings

### Voice and Interaction

- Wake-word detection
- Microphone input and speech recognition
- Interchangeable voice providers
- Text-to-speech generation
- Keyboard and voice input
- Cross-platform audio implementation
- CPU and GPU detection for speech recognition
- Multithreading and thread synchronization

### Memory and Retrieval

- Persistent conversation history
- Hybrid long-term memory using JSON and SQLite
- Local and cloud-based vector embeddings
- Semantic memory retrieval
- Cosine similarity calculations
- Memory ranking and relevance-based selection
- Retrieval-augmented generation (RAG) for personal knowledge
- Memory indexing and recovery mechanisms
- Memory retrieval performance benchmarking

### Reliability and Security

- API authentication through environment variables
- Error and exception handling
- Portable file path management
- Memory backup and recovery mechanisms
- Separation of personal data from public source code

## Project Architecture

| File | Purpose |
|---|---|
| `main.py` | Controls the main program and conversation loop. |
| `brain.py` | Processes user input, AI responses, and tool requests. |
| `ai_model.py` | Manages communication with different AI providers and APIs. |
| `voice.py` | Manages speech generation, audio playback, and voice providers. |
| `memory.py` | Manages long-term knowledge storage, retrieval, and memory operations. |
| `embedding.py` | Generates, stores, retrieves, and ranks vector embeddings. |
| `recovery.py` | Handles memory indexing and recovery operations. |
| `internet.py` | Handles internet searches through the Tavily API. |
| `config.py` | Stores provider selections, model settings, and configuration options. |
| `listen.py` | Records microphone audio and converts speech into text. |
| `wake_word.py` | Handles wake-word detection. |
| `input_manager.py` | Coordinates keyboard input, microphone input, and background events. |
| `benchmark_memory.py` | Evaluates memory retrieval accuracy and performance. |

The modular architecture allows individual components to be modified, upgraded, or replaced without requiring major changes to the entire program.

## Technologies Used

### Programming and Software Engineering

- Python
- Multithreading
- Thread synchronization
- Modular software architecture
- REST APIs
- WebSockets
- PyCharm
- Git and GitHub

### Artificial Intelligence

- OpenAI API
- OpenAI Responses API
- Ollama
- Qwen
- Vector embeddings
- Cosine similarity
- Semantic search
- Retrieval-augmented generation (RAG)

### Voice and Audio Processing

- Faster Whisper
- OpenWakeWord
- ONNX
- SoundDevice
- Fish Audio
- CUDA

### Data Storage

- SQLite
- JSON
- Vector embedding storage

## Version History

### V2 — December 29, 2026

Major architecture and capability update.

- Added wake-word detection and speech recognition.
- Implemented cross-platform audio support.
- Integrated the OpenAI Responses API.
- Developed hybrid long-term memory using JSON and SQLite.
- Implemented vector embeddings and semantic memory retrieval.
- Added memory recovery and benchmarking.
- Improved error handling and software architecture.
- Expanded source code documentation.

### V1 — December 2026

Initial release of JARVIS.

- Established the core modular architecture.
- Integrated local and cloud-based AI providers.
- Implemented text-to-speech generation.
- Developed persistent conversation history and long-term knowledge storage.
- Integrated internet search capabilities.

Previous versions and individual source code revisions are available through the main JARVIS repository's commit history.

[Main JARVIS Repository and Development History](https://github.com/ketchuphound777/JARVIS-AI-Assistant)

## AI Assistance and Development Approach

I use AI-assisted tools throughout this project to support technical research, code development, debugging, documentation, and learning unfamiliar programming concepts.

The detailed comments and execution-order labels throughout the source code are intentionally included to help me understand how each component operates and how information moves between modules.

My goal is not simply to create a functioning AI assistant, but to understand the underlying code and technologies well enough to independently maintain, troubleshoot, modify, and expand the system.

This repository documents both the development of JARVIS and my personal growth as a programmer.

## Security and Privacy

API keys are retrieved through environment variables rather than being hardcoded into the source code.

Personal conversation history, knowledge base data, embedding databases, memory backups, and generated audio files are intentionally excluded from this public repository to protect personal information.

## Development Status

JARVIS is an ongoing personal project. His capabilities, architecture, and implementation will continue to evolve as I learn new technologies and explore different areas of software and hardware engineering.

New features continue to undergo testing, refinement, and performance evaluation.

The source code and documentation will be updated throughout development.

## About the Developer

I am a Computer Science student at Oregon State University and a member of the Honors College, with interests in software engineering, artificial intelligence, robotics, embedded systems, and software-hardware integration.

I am developing JARVIS as a hands-on opportunity to explore these interests while strengthening my technical and problem-solving skills.

Follow this repository to stay up to date with JARVIS's development.
