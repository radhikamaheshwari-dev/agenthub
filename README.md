# agenthub
Multi-tenant AI agent platform with RAG-powered knowledge bases, document ingestion, visual agent builder, and API-based agent deployment.

AgentHub
---------

An AI Agent Platform


AgentHub is a locally developed AI agent platform designed to explore and implement modern AI technologies, including Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), vector databases, semantic search, and intelligent agent workflows.

The project uses locally hosted language models through Ollama and integrates multiple backend services to provide a foundation for building intelligent AI applications.

Technology Stack
------------------

Python 3.10: Primary programming language.
PostgreSQL: Relational database for structured data storage.
Redis: In-memory data store for caching and background operations.
Qdrant: Vector database for embedding storage and semantic search.
Ollama: Local LLM runtime for running AI models.
Llama 3.2: Language model for conversations and response generation.
Nomic Embed Text: Embedding model for converting text into numerical vectors.
Git: Version control.
Visual Studio Code: Development environment.

Project Architecture
--------------------

AgentHub uses different services for different responsibilities:

PostgreSQL manages structured application data.
Redis provides fast in-memory storage and caching.
Qdrant stores and retrieves vector embeddings.
Ollama hosts language and embedding models locally.
Python connects these components and manages application logic.

Development Environment
------------------------

The project is developed on Ubuntu Linux.

Python dependencies are isolated using a virtual environment to avoid conflicts with system-level packages.

The project also uses Git for version control and maintains a separate environment configuration file for application settings.

AI Models
----------

AgentHub currently uses two local models:

Chat Model: Llama 3.2

Responsible for understanding user queries, generating responses, summarizing information, and supporting AI agent workflows.

Embedding Model: Nomic Embed Text

Responsible for converting text into numerical vector representations. These vectors are used for semantic search and retrieving relevant information from Qdrant.

The embedding model produces vectors with 768 dimensions.

Database and Infrastructure
----------------------------

The following services are configured for local development:

Service	   Port	  Responsibility
PostgreSQL 5432	  Structured data
Redis	   6379	  Caching
Qdrant	   6333	  Vector database
Qdrant gRPC 6334	Vector communication
Ollama	   11434	Local AI model server

Qdrant and Redis run through Docker, while PostgreSQL and Ollama are installed as local services.

Environment Configuration
--------------------------

Application configuration is maintained through environment variables.

The .env file contains local configuration such as database credentials, service URLs, and model settings.

A .env.example file provides a reference for the required configuration keys.

Sensitive configuration files are excluded from version control through .gitignore.

Getting Started
----------------

To work on the project locally:

Navigate to the project directory.
Activate the Python virtual environment.
Install dependencies from requirements.txt.
Configure environment variables using .env.example.
Ensure PostgreSQL, Redis, Qdrant, and Ollama are running.
Verify that the required Ollama models are available.

Planned Development
--------------------

The project will be developed incrementally, with the following planned milestones:

Backend application architecture.
----------------------------------

PostgreSQL integration.
Redis integration.
Qdrant collection management.
LLM integration through Ollama.
Text embedding and vector storage.
Retrieval-Augmented Generation (RAG).
AI agent orchestration.
Tool calling and execution.
API development.
Testing and deployment.

Project Goal
-------------
The primary goal of AgentHub is to build a practical understanding of AI agent architecture by developing a complete system that combines language models, memory, vector search, databases, and external tools into a unified application.