from app.core.config import HANDLER_CONFIG
from app.services.chat_service import ChatHandler

handler = ChatHandler(HANDLER_CONFIG)

for i in range(5):
    print(f"\n--- Test {i + 1} ---")

    result = handler.chat(
        "What is the capital of France?",
        chat_history=[]
    )

    answer = result["answer"]

    print(f"Answer: {repr(answer)}")
    print(f"Empty: {not bool(answer.strip())}")