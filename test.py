from google.genai import Client
import os
from sqlalchemy import create_engine, text

# -----------------------------
# 🔹 CONFIGURE GEMINI
# -----------------------------

client = Client(api_key=os.getenv("GOOGLE_API_KEY"))
model = "models/gemini-2.5-flash"

# -----------------------------
# 🔹 CONNECT TO DATABASE
# -----------------------------

engine = create_engine("sqlite:///expenses.db")


# -----------------------------
# 🔹 FUNCTION: Generate SQL
# -----------------------------

def generate_sql(question):

    prompt = f"""
    You are an expert SQL assistant.

    Convert the user's natural language question into a valid SQLite SELECT query.

    Database schema:
    expenses(id, date, amount, category, description)

    Rules:
    - Only SELECT queries
    - No DELETE, UPDATE, DROP
    - Return ONLY raw SQL
    - No explanation
    - No markdown
    - No backticks

    User question:
    {question}
    """

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )
    sql_query = response.text.strip()

    return sql_query


# -----------------------------
# 🔹 FUNCTION: Execute SQL
# -----------------------------

def run_query(sql_query):

    # Safety check
    if not sql_query.lower().startswith("select"):
        return "Unsafe query blocked."

    try:
        with engine.connect() as connection:
            result = connection.execute(text(sql_query))
            rows = result.fetchall()
            return rows

    except Exception as e:
        return f"SQL Error: {e}"


# -----------------------------
# 🔹 FUNCTION: Summarize Result
# -----------------------------

def summarize_result(question, rows):

    prompt = f"""
    User question:
    {question}

    SQL result:
    {rows}

    Explain the answer clearly in simple natural language.
    """

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )
    return response.text.strip()


# -----------------------------
# 🔹 MAIN CHAT LOOP
# -----------------------------

if __name__ == "__main__":

    print("💬 Expense AI Chatbot (type 'exit' to quit)\n")

    while True:

        question = input("Ask: ")

        if question.lower() == "exit":
            break

        # 1️⃣ Generate SQL
        sql_query = generate_sql(question)

        print("\nGenerated SQL:")
        print(sql_query)

        # 2️⃣ Run Query
        rows = run_query(sql_query)

        if isinstance(rows, str):
            print("\nError:", rows)
            continue

        # 3️⃣ Summarize Result
        answer = summarize_result(question, rows)

        print("\nAnswer:")
        print(answer)
        print("\n-----------------------------\n")
