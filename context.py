import os
try:
    from groq import Groq
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "groq"])
    from groq import Groq

client = Groq(api_key="API_KEY")

active_model = None
print("Fetching available models from Groq...")

try:
    available_models = [m.id for m in client.models.list().data]
    print(f"Found available models: {available_models}")
except Exception as e:
    print(f"Failed to fetch model list: {e}")
    available_models = []

candidate_models = available_models + [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "gemma2-9b-it"
]

for model in candidate_models:
    try:
        test_completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "ping"}],
            max_tokens=10
        )
        active_model = model
        print(f"Success: Using model '{active_model}'")
        break
    except Exception as e:
        print(f"Warning: '{model}' failed. Reason: {e}")

if not active_model:
    raise RuntimeError("Error: None of the candidate models are currently accessible with this API key.")

messages = [{"role": "system", "content": "You are a helpful, friendly assistant."}]

print("\n=== Groq Chatbot Terminal ===")
print("Type 'exit' or 'quit' to end the chat.\n")

while True:
    try:
        user_input = input("You: ")
    except KeyboardInterrupt:
        print("\nGoodbye!")
        break

    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break
    if not user_input.strip():
        continue

    messages.append({"role": "user", "content": user_input})

    try:
        completion = client.chat.completions.create(
            model=active_model,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=False
        )
        response = completion.choices[0].message.content
        print(f"\nAI: {response}\n")
        messages.append({"role": "assistant", "content": response})
    except Exception as e:
        print(f"\nError during generation: {e}\n")