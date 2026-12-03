from app.services.llm_service import generate_answer

context = """
Definitely नशचत रप स
"""

question = "What is the Hindi meaning of Certainly?"

answer = generate_answer(question, context)

print("\nQuestion:", question)
print("\nContext:", context)
print("\nGemini Answer:", answer)
