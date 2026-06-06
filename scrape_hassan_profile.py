import http.client
import json
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST")

def extract_profile_id(url: str):
    """Extract profile ID from LinkedIn URL."""
    # Matches linkedin.com/in/profile-id or linkedin.com/company/profile-id
    match = re.search(r'linkedin\.com/(?:in|company)/([^/?#]+)', url)
    if match:
        return match.group(1)
    return None

def fetch_and_save_profile(linkedin_url: str, output_file: str):
    """
    Fetch LinkedIn profile data and save to a JSON file.
    """
    profile_id = extract_profile_id(linkedin_url)
    if not profile_id:
        print(f"Error: Could not extract profile ID from URL: {linkedin_url}")
        return

    if not RAPIDAPI_KEY or not RAPIDAPI_HOST:
        print("Error: RAPIDAPI_KEY or RAPIDAPI_HOST not found in environment.")
        return

    conn = http.client.HTTPSConnection(RAPIDAPI_HOST)

    headers = {
        'x-rapidapi-key': RAPIDAPI_KEY,
        'x-rapidapi-host': RAPIDAPI_HOST
    }

    try:
        # Using the activities endpoint as used in the project
        path = f"/activities/people?profile_id={profile_id}&bypass_cache=false&page=1&content_type=all&count=10"
        print(f"Requesting data for profile: {profile_id}...")
        conn.request("GET", path, headers=headers)

        res = conn.getresponse()
        print(f"Response Status: {res.status} {res.reason}")
        data = res.read()
        
        decoded_data = data.decode("utf-8")
        raw_json = json.loads(decoded_data)
        
        # Save to JSON file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(raw_json, f, indent=4)
        
        print(f"Successfully saved profile data to: {output_file}")
        return raw_json

    except Exception as e:
        print(f"Error fetching LinkedIn data: {str(e)}")
        return None
    finally:
        conn.close()

if __name__ == "__main__":
    target_url = "https://pk.linkedin.com/in/hassanmehmood6195"
    output_filename = "hassan_profile.json"
    
    fetch_and_save_profile(target_url, output_filename)
