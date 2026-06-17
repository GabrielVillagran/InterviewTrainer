# LLM Interview Trainer

LLM Interview Trainer is a Python and Streamlit application that helps users practice technical interview questions in a Kahoot-style quiz format.

The app can run with local generated questions or generate new questions dynamically using a local LLM through Ollama and demonstrates how to build an AI-powered educational tool using Python, Streamlit, and a local LLM.

It also shows how to separate UI logic, local data, LLM integration, response validation, and quiz state management.

## Features

* Create interview quizzes based on a role or technology.
* Choose difficulty: Basic, Intermediate, Advanced, or Mixed.
* Answer questions using a button-based Kahoot-style interface.
* Get immediate feedback after each answer.
* Track final score.
* Review missed questions.
* See weak areas grouped by category.
* Generate questions locally with Ollama.
* Use hardcoded local questions as a fallback.

## Tech Stack

* Python
* Streamlit
* Ollama
* Requests
* python-dotenv

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd llm-interview-trainer
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download and install Ollama from the official Ollama website.

After installing it, verify the installation:

```bash
ollama --version
```

### 5. Download a model

This project was tested with:

```bash
ollama pull llama3.2:3b
```

You can verify downloaded models with:

```bash
ollama list
```

### 6. Create your `.env` file

Copy `.env.example` and create a new file called `.env`.

```env
OLLAMA_BASE_URL=http://localhost:1234
OLLAMA_MODEL=llama3.2:3b
```

## Running the App

Start Streamlit:

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal.

## Recommended Input Format

For best results, do not paste the full job offer. Paste only the sections that help generate technical interview questions.

Example:

Target role:
iOS Engineer

Responsibilities:
- Own the native iOS app architecture and UI implementation.
- Build and maintain a WidgetKit home screen widget.
- Optimize iOS performance, memory usage, rendering, and battery efficiency.
- Work with Unity integration, native plugins, Swift/ObjC bridging, and embedded Unity.

Requirements:
- 2+ years of native iOS development experience.
- Swift, UIKit, SwiftUI.
- App Store deployment.
- WidgetKit.
- Unity to iOS integration.
- Mobile performance fundamentals.
- AI coding tools.

Avoid pasting:

Benefits
Salary
Legal text
Privacy policy
Equal opportunity statements
Long company descriptions