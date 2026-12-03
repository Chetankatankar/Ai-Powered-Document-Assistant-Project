from app.services.llm_service import generate_answer

answer = generate_answer("Tell python defination?")

print("\nGemini Response:")
print(answer)
