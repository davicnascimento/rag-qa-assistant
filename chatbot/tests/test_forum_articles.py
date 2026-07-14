# Test file for forum articles retrieval and context building
from services.chat_service import call_llm
from services.embeddings import init_retrieval

if __name__ == "__main__":
    user_prompt = "How do I fix my Wi-Fi connection?"
    # Load articles and their embeddings into memory for retrieval
    init_retrieval()
    print(call_llm(user_prompt, type="faq_assistant"))
