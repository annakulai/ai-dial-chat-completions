import asyncio

from task.clients.client import DialClient
from task.constants import DEFAULT_SYSTEM_PROMPT, MODEL_NAME
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    dial_client = DialClient(MODEL_NAME)
    custom_dial_client = DialClient(MODEL_NAME)

    conversation = Conversation()

    system_prompt = input(f"Enter system prompt (or press Enter for default): ").strip()
    if not system_prompt:
        system_prompt = DEFAULT_SYSTEM_PROMPT

    system_message = Message(role=Role.SYSTEM, content=system_prompt)
    conversation.add_message(system_message)

    print(f"\n✅ System prompt set: {system_prompt}")
    print("=" * 50)
    print("Chat started! Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye! 👋")
            break

        if not user_input:
            continue

        user_message = Message(role=Role.USER, content=user_input)
        conversation.add_message(user_message)

        print("Assistant: ", end="", flush=True)

        if stream:
            assistant_message = await custom_dial_client.stream_completion(
                conversation.get_messages()
            )
        else:
            assistant_message = dial_client.get_completion(
                conversation.get_messages()
            )

        conversation.add_message(assistant_message)
        print()

asyncio.run(
    start(True)
)
