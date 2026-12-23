
import torch
from transformers import pipeline

print("Loading MailPilot AI model...")

classifier = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-0.5B-Instruct",
    torch_dtype=torch.float32,
    device="cpu"
)

messages = [
    {
        "role": "system",
        "content": "You are MailPilot, an email analysis assistant."
    },
    {
        "role": "user",
        "content": "Classify this email: Your interview is scheduled for tomorrow at 10 AM. Please confirm your availability today."
    }
]

result = classifier(
    messages,
    max_new_tokens=120,
    do_sample=False
)

print("\nMailPilot AI response:")
print(result[0]["generated_text"][-1]["content"])
