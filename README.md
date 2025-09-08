# AI-based-Weather-Agent

# Overview

The Weather AI Agent is a backend system built with FastAPI and PostgreSQL, designed to manage user registrations (name, email, city) and deliver personalized daily weather updates.
It integrates with OpenWeatherMap for live weather data and uses n8n to automate workflows that generate and send human-friendly weather reports via Gmail.

# Features

User Registration: Register users with name, email, and city (via REST API or web form).

Data Management: Store and retrieve user details securely from PostgreSQL.

Weather Fetching: Pulls daily weather data from OpenWeatherMap API.

Automated Emails: Uses Google Gemini to generate natural weather summaries and sends them via Gmail.

Workflow Automation: n8n orchestrates triggers, API calls, and email delivery at 8 AM daily.

External Access: Exposed via ngrok for easy integration with external services.

# Tech Stack

Backend: FastAPI (Python)

Database: PostgreSQL (via psycopg2 & Pandas)

Workflow Automation: n8n

AI: Google Gemini (for natural email generation)

Weather Data: OpenWeatherMap API

Email Service: Gmail API
