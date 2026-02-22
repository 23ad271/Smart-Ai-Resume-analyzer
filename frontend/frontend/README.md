# AI Resume Analyzer (AWS AI Powered)

## Overview
This system analyzes resumes using AWS AI services.

## Features
- Upload Resume
- Extract Text (Textract)
- Sentiment Analysis (Comprehend)
- Key Phrase Detection
- Entity Recognition
- Cloud Storage

## Architecture
React → Flask API → S3 → Textract → Comprehend → Response → UI

## Tech Stack
Frontend: React
Backend: Flask
Cloud: AWS S3, Textract, Comprehend
SDK: Boto3

## Run Backend
cd backend
pip install -r requirements.txt
python app.py

## Run Frontend
cd frontend
npm install
npm start

## Architecture Diagram

![Architecture](screenshots/architecture.jpeg)
