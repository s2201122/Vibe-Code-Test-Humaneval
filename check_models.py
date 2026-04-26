import os
from google import genai

# Connect using your API key
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

print("Fetching exact API model strings from Google...\n")

# Just print everything to avoid any missing attribute errors!
for m in client.models.list():
    # Safely get the display name and the exact API string
    display = getattr(m, 'display_name', 'Unknown')
    api_string = getattr(m, 'name', 'Unknown').replace('models/', '')
    
    print(f"Dashboard Name: {display}")
    print(f" -> EXACT API STRING: '{api_string}'\n")