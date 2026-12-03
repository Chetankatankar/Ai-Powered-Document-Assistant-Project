# import os
# from dotenv import load_dotenv
# from google import genai

# load_dotenv()

# api_key = os.getenv("GEMINI_API_KEY")

# if not api_key:
#     raise ValueError("GEMINI_API_KEY not found in .env file")

# client = genai.Client(api_key=api_key)


# def generate_answer(prompt: str):
#     response = client.models.generate_content(
#         model="gemini-3.5-flash-lite",
#         contents=prompt
#     )

#     return response.text


# import os
# from dotenv import load_dotenv
# from google import genai

# load_dotenv()

# api_key = os.getenv("GEMINI_API_KEY")

# if not api_key:
#     raise ValueError("GEMINI_API_KEY not found in .env file")

# client = genai.Client(api_key=api_key)


# def generate_answer(question: str, context: str):

#     prompt = f"""
#     You are a helpful AI document assistant.

#     Answer the user's question using ONLY the
#     information provided in the document context.

#     Instructions:
#     1. Give clear and simple answers.
#     2. Use the document context as your primary source.
#     3. Understand synonyms and related words when matching
#     the user's question with document content.
#     4. If the user asks for a synonym, use the meaning of
#     the matching word available in the document.
#     5. Do not invent information that is not supported
#     by the document.
#     6. If the answer is genuinely unavailable in the context,
#     say: "The answer is not available in the uploaded document."
#     7. Keep the answer relevant to the question.
    
#     DOCUMENT CONTEXT:
#     {context}

#     USER QUESTION:
#     {question}

#     ANSWER:
#     """

#     response = client.models.generate_content(
#         model="gemini-3.5-flash-lite",
#         contents=prompt
#     )

#     return response.text



import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def generate_answer(question: str, context: str):

    # prompt = f"""
    # You are a helpful AI document assistant.

    # Answer the user's question using ONLY the
    # information provided in the document context.

    # Instructions:
    # 1. Give clear and simple answers.
    # 2. Use the document context as your primary source.
    # 3. Understand synonyms and related words when matching
    #    the user's question with document content.
    # 4. If the user asks for a synonym, use the meaning of
    #    the matching word available in the document.
    # 5. Do not invent information that is not supported
    #    by the document.
    # 6. If the answer is genuinely unavailable in the context,
    #    say: "The answer is not available in the uploaded document."
    # 7. Keep the answer relevant to the question.

    # DOCUMENT CONTEXT:
    # {context}

    # USER QUESTION:
    # {question}

    # ANSWER:
    # """

    prompt = f"""
    You are an intelligent AI document assistant.

    Your task is to answer questions accurately using the
    uploaded document context and your general knowledge.

    Instructions:

    1. First, check whether the answer is available in the
    provided document context.

    2. If sufficient information is available, answer using
    the document.

    3. If a word or topic is mentioned but its explanation
    is missing, use your general knowledge to explain it.
    Clearly mention that the explanation is not provided
    in the uploaded document.

    4. If the document provides partial information,
    combine it with relevant general knowledge when needed.
    Clearly distinguish both sources.

    5. Never invent document content or claim that information
    came from the document when it did not.

    6. Give clear, accurate and simple answers.

    7. Avoid unnecessary explanations.

    DOCUMENT CONTEXT:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """

    # Retry Gemini API up to 3 times
    max_retries = 3

    for attempt in range(max_retries):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except errors.ServerError as e:

            if e.code == 503 and attempt < max_retries - 1:

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise

        except Exception as e:

            print(f"Gemini API error: {e}")
            raise
