
from datasets import load_dataset #Huggingface datasets library
from transformers import pipeline #Huggingface transformers pipeline 
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

#Creates a pipeline for sentiment analysis - specifically a text classification model
#FinBERT is a BERT (Bidirectional Encoder Representations from Transformers) model fine tuned for financial text sentiment analysis
sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="ProsusAI/finbert",
    framework="pt"
)

#Home page
@app.route('/')
def home():
    #Stub html template until I can get some react set up
    return render_template('index.html')

#Route for analyzing a headline
@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    #JSON should have an key called headline with a string value
    headline = data.get('headline', '')

    if not headline:
        return jsonify({'error': 'Headline is required'}), 400
    
    #pass the headline string into the pipeline object, which will 
    result = sentiment_analyzer(headline)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)

# #phrase bank contains short sentences from financial news, each associated with a sentiment label
# #allagree means all financial experts that oversaw the labels agree
# dataset = load_dataset("financial_phrasebank", "sentences_allagree", trust_remote_code=True)



# headline = "Stocks are soaring after the new economic report."
# result = sentiment_analyzer(headline)
# print(result)