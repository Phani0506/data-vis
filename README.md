# 🏏 Natural Language Cricket Analytics Dashboard

An interactive, AI-powered Streamlit web application that lets you upload your cricket ball-by-ball CSV data and ask questions in natural language to generate instant insights and data visualizations (Plotly charts). Powered by Google Gemini and LangChain.

## 🚀 Features
- **File Upload:** Upload any standard CSV containing cricket data.
- **Dynamic Schema Processing:** Automatically adapts to any column names present in the dataset.
- **Natural Language Parsing:** Type queries like `"Plot a bar chart of Runs by Over Number"` and instantly get back Plotly charts.
- **Code Execution Environment:** Uses Langchain to securely generate visualization code and execute it in an isolated dict.

## 💻 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Phani0506/data-vis.git
   cd data-vis
   ```

2. **Install requirements:**
   Ensure you have Python installed, then run:
   ```bash
   pip install streamlit pandas plotly langchain langchain-google-genai langchain-core
   ```

## ⚙️ Running the App

1. **Start the Streamlit Server:**
   ```bash
   streamlit run app.py
   ```

2. **Access the App:** 
   Open your browser and navigate to `http://localhost:8501`.

3. **Provide API Key:**
   Get a Gemini API Key from Google AI Studio. Paste the key directly into the secure standard input provided within the app's sidebar. Do not hardcode the key into the main codebase for security.

4. **Upload Data & Query:**
   Upload your CSV file inside the left sidebar. Try a query like:
   - *"Show me a pie chart of the dismissal type"*
   - *"What are the total runs scored across the entire innings?"*

## Dependencies
- Streamlit
- Pandas
- Plotly
- LangChain
- Langchain-Google-GenAI
