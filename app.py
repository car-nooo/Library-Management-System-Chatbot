import os
import sqlite3
from google import genai

# Use Gemini API as your Core AI Engine 
os.environ["GEMINI_API_KEY"] = "AIzaSyDdS7l2pHG0jFklMLEWr7V5giqLPSiEfi4"
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def query_lms_db():
    """Fetches real-time item status from the LMS Database[cite: 45]."""
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    data = cursor.fetchall()
    conn.close()
    return str(data)

def lib_assist_response(user_input):
    # Context for Retrieval-Augmented Generation (RAG) 
    catalog = query_lms_db()
    
    # System instruction defines the LibAssist Persona [cite: 5]
    prompt = f"You are LibAssist, a friendly AI Library Avatar. Use this catalog to help: {catalog}"
    
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=f"{prompt}\nUser Question: {user_input}"
    )
    return response.text

# Run the conversational interface [cite: 6]
print("LibAssist: How can I help you with our catalog today?")
while True:
    user_query = input("You: ")
    if user_query.lower() in ['exit', 'quit']: break
    print(f"LibAssist: {lib_assist_response(user_query)}")