# Bootcamp Project Outline

## Project Description

This project aims at preparing undergraduate students with enterprise-ready AI agent skills. The students will learn by doing the following:

### Employee Time-Off Management Agent

A simple AI agent that manages employee time-off requests in an organization. The agent provides the following capabilities:

- Request time-off balance from employees
- Accept time-off requests from employees
- Validate requests against company policies
- Approve or reject requests
- Notify employees and their managers about request status
- Answer questions about time-off policies

In the course of building this agent, the students will learn the following:
- Basic AI agent architecture
- Tool creation and management
- State management
- Prompt engineering
- Agent testing and debugging
- Basic search and retrieval techniques
- Basic security considerations

## Prerequisites

- Basic understanding of Python programming

## Project setup

The employee details and time-off management data are assumed to be stored on a ServiceNow instance. A scripted REST API endpoint will be provided to access this data. The time-off policies are stored in a local file system for simplicity.

## Technology Stack

- Python 3.8+
- LangGraph
- Azure OpenAI with API key authentication
- ServiceNow REST API
- Local file system for time-off policies   
- ChromaDB for vector storage
- FastAPI for REST API endpoints
- Lit.js based frontend that provides a chat interface for employees to interact with the agent

## Project Structure

- A locahost running on port 8000 will be used to serve the FastAPI backend and the Lit.js frontend.
- The UI will be a simple chat interface that allows employees to interact with the agent.
- LangGraph will be used to build the AI agent. It will detect the intent of the user's question and performs one the following actions:
    - Answers policy related questions
    - Retrieves employee time-off balance
    - Accepts time-off requests
    - Validates requests against company policies
    - Approves or rejects requests
    - Notifies employees and their managers about request status
- RAG search is used to search through policy documents.
- ServiceNow REST API are invoked to fetch/request time-off details.
- Policy documents are indexed in ChromaDB for efficient search and retrieval.


