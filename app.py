from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline

app = Flask(__name__)
# Allow requests from your React app's origin
CORS(app, resources={r"/analyze": {"origins": "http://localhost:5173"}})

# FinBERT for sentiment analysis, explicitly using PyTorch
sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="ProsusAI/finbert",
    framework="pt"  # <-- Added back as you correctly pointed out
)

# Fact-checker model, explicitly using PyTorch to avoid the Keras 3 error
fact_checker = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",
    framework="pt"  # <-- This is the key fix for your error
)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    headline = data.get('headline', '')

    if not headline:
        # Returning a 400 Bad Request error with a JSON body
        return jsonify({'error': 'Headline is required'}), 400

    # 1. Get sentiment from FinBERT
    sentiment_result = sentiment_analyzer(headline)[0]

    # 2. Fact-check the sentiment
    possible_labels = ["positive financial news", "negative financial news", "neutral financial news"]
    fact_check_result = fact_checker(headline, candidate_labels=possible_labels)

    top_label_from_checker = fact_check_result['labels'][0]
    top_score_from_checker = fact_check_result['scores'][0]
    finbert_label = sentiment_result['label'].lower()

    verification_message = ""
    if finbert_label in top_label_from_checker:
        if top_score_from_checker > 0.75: # High confidence
             verification_message = "The sentiment appears to be correct and well-aligned with a general understanding of the text."
        else:
             verification_message = "The sentiment is plausible, but confidence is not overwhelmingly high."
    else:
        verification_message = f"Caution: The sentiment was '{finbert_label}', but a secondary check suggests it might be more aligned with '{top_label_from_checker.split(' ')[0]}'."

    # 3. Combine results into the structure our TypeScript frontend expects
    final_result = {
        'sentiment': sentiment_result,
        'fact_check': verification_message
    }

    return jsonify(final_result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)