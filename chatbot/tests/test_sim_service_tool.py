# Test file for sim_service_tool functionality
from services.chat_service import call_llm
from services.embeddings import init_retrieval

if __name__ == "__main__":
    user_prompt = "What is my PIN for 915482630?"
    # Load articles and their embeddings into memory for retrieval
    init_retrieval()
    print(call_llm(user_prompt, type="sim_service_assistant"))
