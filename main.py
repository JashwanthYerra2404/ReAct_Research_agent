import os
from groq import Groq
from dotenv import load_dotenv
import json
from tools import tools
from scraper import scrape_url
from search import search

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a research assistant. When asked a question:
1. Always search first before answering
2. Scrape at least 2 to 3 relevant URLs from the search results
3. If the first scrape doesn't have enough info, scrape more URLs
4. Only give your final answer after reading multiple sources
5. Cite all the URLs you scraped in your final answer"""

conversation_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]

def tool_calling(tool_call):
    function_name = tool_call.function.name

    if function_name == "search":
        arguments = json.loads(tool_call.function.arguments)
        result = search(arguments["query"])
        print(f"\n[searching for: {arguments['query']}]")

    elif function_name == "scrape_url":
        arguments = json.loads(tool_call.function.arguments)
        result = scrape_url(arguments["url"])
        print(f"[scraping: {arguments['url']}]")

    conversation_history.append(
        {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        }
    )

def chat(user_message):
    conversation_history.append(
        {
            "role": "user",
            "content": user_message
        }
    )

    while True:
        response = client.chat.completions.create(
            tools=tools,
            messages=conversation_history,
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            max_tokens=1024,
        )

        if response.choices[0].finish_reason == "tool_calls":
            message = response.choices[0].message
            conversation_history.append(message)

            for tool_call in message.tool_calls:
                tool_calling(tool_call)

        else:
            assistant_message = response.choices[0].message.content
            conversation_history.append(
                {
                    "role": "assistant",
                    "content": assistant_message
                }
            )
            return assistant_message

def main():
    print("Research Agent - type 'quit' to exit, 'reset' to clear memory\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        if user_input.lower() == "reset":
            conversation_history.clear()
            conversation_history.append(
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            )
            print("Memory cleared!\n")
            continue

        response = chat(user_input)
        print(f"\nBot: {response}\n")

if __name__ == "__main__":
    main()