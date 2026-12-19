
from google import genai

# Connect to Gemini using your environment API key
client = genai.Client()

# Send a test question
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Create a simple 3-day Python study plan. Reply in simple English."
)

print(response.text)
