import streamlit as st
import pandas as pd
import plotly.express as px
import re
import traceback

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.prompts import PromptTemplate
except ImportError:
    st.error("Missing required libraries. Please install them using: `pip install langchain langchain-google-genai plotly pandas`")
    st.stop()

# --- Page Configuration ---
st.set_page_config(page_title="Cricket Analytics Dashboard", page_icon="🏏", layout="wide")

# --- UI Setup ---
st.title("🏏 Natural Language Cricket Analytics Dashboard")
st.write("Upload your cricket ball-by-ball CSV data and ask questions in natural language to generate instant insights and charts!")

# --- Sidebar Configuration ---
st.sidebar.header("Configuration")
api_key = st.sidebar.text_input(
    "Enter your Gemini API Key", 
    type="password", 
    help="Required to generate insights. Get one from Google AI Studio."
)
st.sidebar.markdown("---")
st.sidebar.header("Data Upload")
uploaded_file = st.sidebar.file_uploader("Upload your ball-by-ball CSV file", type=["csv"])

# --- Graceful Validation ---
if not api_key:
    st.warning("⚠️ Please enter your Gemini API Key in the sidebar to proceed.")
    st.stop()
    
if not uploaded_file:
    st.info("📂 Please upload a CSV file in the sidebar to get started.")
    st.stop()

# --- Load Data ---
@st.cache_data
def load_data(file):
    return pd.read_csv(file)

try:
    df = load_data(uploaded_file)
except Exception as e:
    st.error(f"Error loading CSV file: {e}")
    st.stop()

# --- Data Preview ---
st.subheader("Data Preview")
with st.expander("Show Data Head (First 5 Rows)", expanded=True):
    st.dataframe(df.head())

with st.expander("Show Dataset Basic Statistics"):
    st.dataframe(df.describe())

# --- Schema Extraction ---
df_schema = "\n".join([f"- {col}: {dtype}" for col, dtype in zip(df.columns, df.dtypes)])

# --- LLM Setup ---
try:
    # Defaulting to gemini-2.5-flash for speed and reliability in code generation
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key, temperature=0)
except Exception as e:
    st.error(f"Failed to initialize the Gemini LLM. Please check your API key. Error: {e}")
    st.stop()

# --- Prompt engineering ---
prompt_template = """
You are an expert full-stack Python data analyst and cricket expert.
You have a pandas DataFrame named `df` containing ball-by-ball cricket data with the following columns and types:
{schema}

The user wants to know or see the following:
"{query}"

Write ONLY Python code to answer the query. You have pandas available as `pd` and plotly.express available as `px`.

CRITICAL INSTRUCTIONS:
1. If the user expects a chart/visualization (e.g., "show me", "plot", "trend", "distribution", or if the result is naturally best viewed as a chart like a time series or categorical breakdown), you MUST use Plotly Express (`px`) to create the chart and assign it to a variable EXACTLY named `fig`.
2. If the user expects a single text or numerical answer (e.g., "what is the total", "how many", "who is the top"), or if a chart is NOT appropriate, assign your text/numerical answer to a string variable EXACTLY named `answer`.
3. NEVER assume columns exist if they are not in the schema. Check column names carefully. E.g., if the user asks for "off-side", find string matches in the direction/zone columns you see in the schema.
4. NEVER print() or st.write() anything. Just create the `fig` or `answer` variable in memory.
5. Your output MUST be valid executable Python code enclosed in a ```python block. Do not include any conversational text before or after the code block.
6. USE EXACT COLUMN NAMES strictly from the provided schema (e.g. use 'Over Number' instead of 'over', 'Runs' instead of 'batsman_runs' if that is what the schema shows).

Example 1 (Chart expectation):
```python
grouped_data = df.groupby('Over Number')['Runs'].sum().reset_index()
fig = px.bar(grouped_data, x='Over Number', y='Runs', title='Runs per Over')
```

Example 2 (Text expectation):
```python
total_runs = df['Runs'].sum()
answer = f"The total runs scored is {{total_runs}}"
```

Now, write the Python code for the user's query:
"""

prompt = PromptTemplate(
    input_variables=["schema", "query"],
    template=prompt_template
)

st.markdown("---")

# --- Query Input ---
st.subheader("Query Your Data")
user_query = st.text_input("Ask a question about your cricket data in plain english:", placeholder="e.g. Show me the total runs scored in the first 5 overs by each batting team")

if user_query:
    with st.spinner("🧠 Analyzing data and generating code..."):
        try:
            # 1. Generate code using Langchain
            chain = prompt | llm
            response = chain.invoke({"schema": df_schema, "query": user_query})
            llm_output = response.content
            
            # 2. Extract python code block safely via regex
            code_match = re.search(r"```python\n(.*?)\n```", llm_output, re.DOTALL)
            if code_match:
                python_code = code_match.group(1)
            else:
                # If the LLM forgot backticks, assume the whole response is code
                python_code = llm_output.strip()
            
            # Let the user peek at the generated code for transparency/debugging
            with st.expander("🛠️ View Generated Code", expanded=False):
                st.code(python_code, language="python")
                
            # 3. Dynamic Execution
            # Create a restricted local dict for execution to pass state back
            local_env = {"df": df, "pd": pd, "px": px}
            
            # Safely execute the python code block generated by the LLM
            exec(python_code, globals(), local_env)
            
            # 4. Render final output dynamically
            st.markdown("### Result")
            if 'fig' in local_env:
                st.plotly_chart(local_env['fig'], use_container_width=True)
            elif 'answer' in local_env:
                st.success(local_env['answer'])
            else:
                st.error("⚠️ The generated code ran successfully, but did not populate a `fig` or `answer` variable as instructed. Please try rephrasing your question.")
                
        except Exception as e:
            st.error("🚨 An error occurred while interpreting the query or building the visualization. Please review the generated code or try rephrasing your question slightly.")
            with st.expander("Show Technical details"):
                st.error(traceback.format_exc())
