import os
from groq import Groq
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY was not found. Check your .env file."
    )

print("Groq API key detected (value hidden).")
print()

client = Groq(api_key=api_key)

# --------------------------------------------------
# STEP 1: Show models available to THIS API key
# --------------------------------------------------

print("=" * 60)
print("AVAILABLE GROQ MODELS")
print("=" * 60)

models = client.models.list()

available_models = []

for model in models.data:
    available_models.append(model.id)
    print(model.id)

print()

# --------------------------------------------------
# STEP 2: Choose preferred model automatically
# --------------------------------------------------

preferred_models = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
]

selected_model = None

for model_name in preferred_models:
    if model_name in available_models:
        selected_model = model_name
        break

if selected_model is None:
    raise RuntimeError(
        "No preferred chat model was found in your Groq account."
    )

print("=" * 60)
print("SELECTED MODEL")
print("=" * 60)
print(selected_model)
print()

# --------------------------------------------------
# STEP 3: Test chat completion
# --------------------------------------------------

response = client.chat.completions.create(
    model=selected_model,
    messages=[
        {
            "role": "system",
            "content": (
                "You are a scientific AI assistant specializing "
                "in physics, materials science, and nanotechnology."
            ),
        },
        {
            "role": "user",
            "content": (
                "In one sentence, explain what retrieval-augmented "
                "generation is."
            ),
        },
    ],
    temperature=0.2,
    max_tokens=200,
)

print("=" * 60)
print("GROQ RESPONSE")
print("=" * 60)

print(response.choices[0].message.content)

print()
print("=" * 60)
print("SUCCESS")
print("=" * 60)
print(
    f"Groq API is working correctly using model: {selected_model}"
)