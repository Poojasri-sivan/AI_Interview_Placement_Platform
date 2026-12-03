
# AI Interview and Placement Preparation Platform
   ##- Pooja Sri

## Project Overview

The AI Interview and Placement Preparation Platform is a
web-based application developed to help engineering students
prepare for campus placements and job interviews.

The platform provides aptitude tests, technical interview
questions, HR interview preparation, mock interviews,
automated answer evaluation and student performance tracking.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

## Main Modules

### 1. Student Registration and Login
Students can create accounts and securely access their profiles.

### 2. Aptitude Preparation
Practice quantitative aptitude, logical reasoning and verbal
ability questions.

### 3. Technical Interview Preparation
Prepare commonly asked questions from:
- Python
- Java
- SQL and DBMS
- OOP Concepts

### 4. HR Interview Preparation
Practise commonly asked HR interview questions.

### 5. AI Mock Interview
Submit answers to technical and HR questions.
The application provides automated feedback using a local
keyword and answer-completeness evaluation method.

### 6. Performance Dashboard
Track quiz scores, interview attempts and preparation history.

### 7. Placement Resources
Explore preparation topics for popular campus recruiters.

## Project Structure

```text
AI_Interview_Placement_Platform/
│
├── app.py
├── requirements.txt
├── README.md
├── database/
├── templates/
└── static/
    ├── css/
    └── js/
```

## Installation and Execution

### Step 1: Install Python

Download Python from:

https://www.python.org/downloads/

### Step 2: Open Project in VS Code

Open the project folder in Visual Studio Code.

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Environment

Windows PowerShell:

```powershell
venv\Scripts\activate
```

### Step 5: Install Requirements

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open Browser

Visit:

http://127.0.0.1:5000

## Database

SQLite database is automatically created at:

database/placement.db

It stores student accounts, quiz attempts and interview
practice results.

## Mock Interview Evaluation

The initial mock interview evaluator uses a local scoring
method based on answer length and reference keyword overlap.

It provides practice feedback and improvement suggestions.
It is not a trained generative AI model or a professional
recruitment assessment.

## Future Enhancements

- Integration with a generative AI API
- Resume analysis and job matching
- Voice-based mock interviews
- Speech recognition
- Interview performance analytics
- Admin dashboard
- Company-specific question recommendations

## Project Purpose

The main objective is to provide engineering students with
an accessible environment for improving their aptitude,
technical knowledge and interview confidence.

## Developed Using

Python Flask and SQLite.
