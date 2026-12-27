import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions, call_function
from prompts import system_prompt


def main():

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument(
        "user_prompt", type=str, help="Enter the prompt for the LLM to process."
    )
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")

    if api_key is None:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set in the environment or .env file."
        )

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    for _ in range(20):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
            temperature=0,
        )

        message = response.choices[0].message
        messages.append(message)

        if response.usage is None:
            raise RuntimeError("Response is not generated.")

        if args.verbose:
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

        if message.tool_calls:
            for tool_call in message.tool_calls:
                result_message = call_function(tool_call, verbose=args.verbose)
                if not result_message.get("content"):
                    raise RuntimeError("Tool call not delivered.")

                messages.append(result_message)

                if args.verbose:
                    print(f"-> {result_message['content']}")

        else:
            print("Final response:")
            print(message.content)
            return

    print("Max iterations 20 has reached.")
    sys.exit(1)


if __name__ == "__main__":
    main()
