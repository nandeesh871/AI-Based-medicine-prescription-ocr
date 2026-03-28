from google import genai
from google.genai import types
import json
import os
import re
import base64
import time
from config import GEMINI_API_KEY

def extract_medicines_from_image(image_path):
    """
    Uses the new Google Gen AI SDK to extract medicine names from an image.
    Returns a list of medicine names.
    """
    if not GEMINI_API_KEY:
        print("Error: GEMINI_API_KEY is not set.")
        return ["API Key not configured"]

    # Read image as bytes
    try:
        with open(image_path, "rb") as f:
            image_bytes = f.read()
    except Exception as e:
        print(f"Error reading image: {e}")
        return []

    # Get MIME type
    ext = os.path.splitext(image_path)[1].lower()
    mime_type = "image/jpeg"
    if ext == ".png":
        mime_type = "image/png"
    elif ext == ".webp":
        mime_type = "image/webp"

    # Updated prompt for more robust extraction
    prompt = (
        "You are a medical data extraction expert. Examine the provided prescription or medical bill image.\n"
        "Extract ONLY the names of the medicines. \n"
        "RULES:\n"
        "1. Extract FULL brand or generic names (e.g., 'Pan 40', 'Telma AM', 'Amoxicillin 500mg').\n"
        "2. Avoid splitting a single medicine name into multiple list items.\n"
        "3. Ignore dosage instructions (e.g., '1-0-1'), quantities (e.g., '10 tabs'), and prices unless they are part of the name.\n"
        "4. Return strictly a JSON list of strings. If no medicines are found, return [].\n"
        "5. Correct obvious OCR artifacts if possible.\n"
        "Example output: [\"DOLO 650\", \"COMBIFLAM\", \"AZITHRAL 500\"]"
    )

    content = ""
    max_retries = 2
    for attempt in range(max_retries + 1):
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
            print(f"Sending image to Gemini (Attempt {attempt+1}/{max_retries+1})...")
            
            response = client.models.generate_content(
                model='gemini-2.0-flash',
                contents=[
                    prompt,
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
                ]
            )
            
            content = response.text.strip()
            break
        except Exception as e:
            if attempt < max_retries:
                print(f"Gemini API call failed, retrying... Error: {e}")
                time.sleep(2)
                continue
            else:
                print(f"Error calling Gemini API after {max_retries+1} attempts: {e}")
                return []

    if not content:
        return []

    print(f"RAW GEMINI RESPONSE: {content}")
    
    try:
        # Strip potential markdown code blocks
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
            
        if content.endswith("```"):
            content = content[:-3]
        
        content = content.strip()
        
        medicines = json.loads(content)
        
        if isinstance(medicines, list):
            # Post-process: Remove parentheses and content within them
            cleaned_medicines = []
            for m in medicines:
                # Remove anything inside () including the brackets
                m_clean = re.sub(r'\(.*?\)', '', m).strip()
                # Remove anything inside [] including the brackets
                m_clean = re.sub(r'\[.*?\]', '', m_clean).strip()
                if m_clean:
                    cleaned_medicines.append(m_clean)
            return cleaned_medicines
        else:
            print(f"Warning: Expected a JSON list, got {type(medicines)}")
            return []
            
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON from Gemini response: {e}")
        # Fallback: simple split if it looks like a list but failed parsing
        return []
    except Exception as e:
        print(f"Unexpected error processing Gemini response: {e}")
        return []
