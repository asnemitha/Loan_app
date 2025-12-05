from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import requests

app = Flask(__name__)
# Enable CORS for the frontend running on a different port/origin
CORS(app)

# The model to use for chat generation
GEMINI_MODEL = "gemini-2.5-flash-preview-09-2025"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# NOTE: In a production environment, you would load the API key from a secure environment variable.
# For this example, we assume the environment (like Canvas) handles the key or you will define it.
# Replace "" with your actual API key if running locally.
API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyBKvDfhUv3bYjxII2aRBE-F9mOwZ9lC8fc")

# The System Instruction guides the AI's behavior
SYSTEM_INSTRUCTION = "You are a helpful and friendly financial assistant chatbot. Keep your responses concise. Do not answer questions outside of loan applications, financial advice, or general finance topics."


@app.route('/chat', methods=['POST'])
def chat():
    """Receives a user message, calls the Gemini API, and returns the response."""
    try:
        data = request.json
        user_message = data.get('message')

        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        # Construct the payload for the Gemini API call
        payload = {
            "contents": [
                {"role": "user", "parts": [{"text": user_message}]}
            ],
            "systemInstruction": {
                "parts": [{"text": SYSTEM_INSTRUCTION}]
            }
        }

        headers = {
            'Content-Type': 'application/json'
        }

        # Making the POST request to the Gemini API
        response = requests.post(
            f"{API_URL}?key={API_KEY}",
            headers=headers,
            data=json.dumps(payload)
        )
        response.raise_for_status()

        # Parse the JSON response from the API
        gemini_response = response.json()

        # Extract the generated text
        generated_text = gemini_response['candidates'][0]['content']['parts'][0]['text']

        return jsonify({"response": generated_text})

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        return jsonify({"error": "AI Service error: Cannot connect to model."}), 500
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return jsonify({"error": f"Internal Server Error: {e}"}), 500


if __name__ == '__main__':
    # Run the Flask app on http://127.0.0.1:5000/
    # This address is hardcoded in the frontend's fetch call.
    app.run(debug=True, port=5000)
