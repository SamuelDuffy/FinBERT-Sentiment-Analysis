import { useState } from 'react';
import './App.css';

// --- TYPE DEFINITIONS ---
// These interfaces describe the exact "shape" of the data we expect.

// The shape of the data on a successful API call
interface AnalysisResult {
  sentiment: {
    label: 'positive' | 'negative' | 'neutral';
    score: number;
  };
  fact_check: string;
}

// The shape of the data on a failed API call
interface ErrorResponse {
  error: string;
}

// A "union type" that says our data can be EITHER a success OR an error
type ApiResponse = AnalysisResult | ErrorResponse;


function App() {
  const [headline, setHeadline] = useState<string>('');
  // The state holds either the API response, or null before any call is made
  const [result, setResult] = useState<ApiResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const analyzeSentiment = async () => {
    if (!headline) return;
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch('http://127.0.0.1:5000/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ headline }),
      });

      const data: ApiResponse = await response.json();
      setResult(data);

    } catch (error) {
      setResult({ error: 'An error occurred while connecting to the server.' });
    } finally {
      setLoading(false);
    }
  };

  // --- HELPER FUNCTION FOR RENDERING ---
  // This function contains the logic to safely render our result.
  const renderResult = () => {
    if (!result) {
      return null; // Don't render anything if there's no result yet
    }

    // THIS IS THE TYPE GUARD:
    // We check if the 'error' property exists in the result object.
    // If it does, TypeScript now knows this object is of type `ErrorResponse`.
    if ('error' in result) {
      return <p className="error">{result.error}</p>;
    }

    // If the 'error' property does NOT exist, TypeScript is smart enough to know
    // the object must be of type `AnalysisResult`, so we can safely access
    // `result.sentiment` and `result.fact_check` without errors.
    return (
      <>
        <p><strong>Sentiment:</strong> {result.sentiment.label} (Score: {result.sentiment.score.toFixed(4)})</p>
        <p><strong>Fact Check:</strong> {result.fact_check}</p>
      </>
    );
  };


  return (
    <div className="App">
      <h1>Financial News Sentiment Analyzer</h1>
      <div className="input-container">
        <input
          type="text"
          value={headline}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) => setHeadline(e.target.value)}
          placeholder="Enter a news headline..."
        />
        <button onClick={analyzeSentiment} disabled={loading}>
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </div>
      <div className="result">
        {renderResult()}
      </div>
    </div>
  );
}

export default App;