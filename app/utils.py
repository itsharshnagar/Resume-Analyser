# import os
# from pathlib import Path
# from dotenv import load_dotenv
# from openai import OpenAI

# # load_dotenv(dotenv_path="../.env")  # 🔥 FORCE PATH
# # load_dotenv(dotenv_path="D:\data science\Harsh\ai-chatbot\.env")
# load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent /".env")

# print("API KEY:", os.getenv("OPENAI_API_KEY"))  # debug

# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# def get_llm_response(prompt):
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": "You are an AI assistant."},
#             {"role": "user", "content": prompt}
#         ]
#     )
#     return response.choices[0].message.content


import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_llm_response(prompt):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided context."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content