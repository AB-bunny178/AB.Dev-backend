from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
from datetime import datetime
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# ✅ Allow your deployed frontend domain (replace with your actual Vercel URL)
CORS(app, origins=["https://your-frontend.vercel.app"])

# ✅ Load API Key from environment (Render → Environment Variables)
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("❌ Missing API_KEY environment variable")
genai.configure(api_key=API_KEY)

chat_sessions = {}

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        session_id = data.get('session_id', 'default')

        if not message:
            return jsonify({'error': 'Message is required'}), 400

        if session_id not in chat_sessions:
            model = genai.GenerativeModel("gemini-2.0-flash")
            chat_sessions[session_id] = model.start_chat()
            logger.info(f"Created new chat session: {session_id}")

        chat_session = chat_sessions[session_id]
        response = chat_session.send_message(message)

        return jsonify({
            'response': response.text,
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id
        })

    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({'error': f'Failed to get response from Gemini: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
