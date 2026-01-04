import React, { useState } from 'react';
import './App.css';

function App() {
  const [formData, setFormData] = useState({
    experience: '',
    education_level: 'Bachelors',
    job_title: '',
    industry: 'Tech',
    location: 'NY'
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [nlpLoading, setNlpLoading] = useState(false);
  const [nlpResult, setNlpResult] = useState(null);
  const [jobDescription, setJobDescription] = useState('');

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleJobDescChange = (e) => {
    setJobDescription(e.target.value);
  };

  // NLP Analysis Function
  const handleAnalyzeJobDesc = async () => {
    if (!jobDescription.trim()) {
      alert('Please enter a job description in Hindi or other Indian language.');
      return;
    }

    setNlpLoading(true);
    setNlpResult(null);

    try {
      const response = await fetch("http://localhost:5000/analyze_job_desc", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ job_description: jobDescription })
      });
      
      const result = await response.json();
      
      if (response.ok) {
        setNlpResult(result);
        // Auto-fill the job title if suggestion is available
        if (result.suggested_job_title && result.suggested_job_title !== "Professional") {
          setFormData(prev => ({
            ...prev,
            job_title: result.suggested_job_title
          }));
        }
      } else {
        setNlpResult({ error: result.error });
      }
    } catch (error) {
      setNlpResult({ error: 'Failed to connect to server. Please try again.' });
    } finally {
      setNlpLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.job_title) {
      alert('Please enter or analyze a job title first.');
      return;
    }

    if (!formData.experience || formData.experience < 0) {
      alert('Please enter valid years of experience.');
      return;
    }

    setLoading(true);
    setPrediction(null); // Reset previous prediction
    
    try {
      const response = await fetch("http://localhost:5000/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          experience: parseFloat(formData.experience),
          education_level: formData.education_level,
          job_title: formData.job_title,
          industry: formData.industry,
          location: formData.location
        })
      });
      
      const result = await response.json();
      
      if (response.ok) {
        setPrediction(result.predicted_salary);
      } else {
        alert(result.error || 'Prediction failed. Please try again.');
      }
    } catch (error) {
      alert('Failed to connect to server. Please check if backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const clearNlpResults = () => {
    setNlpResult(null);
    setJobDescription('');
  };

  const clearPrediction = () => {
    setPrediction(null);
  };

  return (
    <div className="App">
      {/* Header Section */}
      <header className="app-header">
        <div className="header-content">
          <h1>🚀 AI Salary Predictor</h1>
          <p>Smart Salary Prediction with NLP Technology</p>
        </div>
      </header>

      <div className="container">
        {/* NLP Section - Smart Job Helper */}
        <div className="nlp-section">
          <div className="section-header">
            <h2>🔍 Smart Job Description Analyzer</h2>
            <p>Describe your role in Hindi or any Indian language</p>
          </div>
          
          <div className="job-desc-input">
            <textarea
              value={jobDescription}
              onChange={handleJobDescChange}
              placeholder="उदाहरण: मैं एक सॉफ्टवेयर डेवलपर हूं जो पायथन और जावास्क्रिप्ट में वेबसाइट बनाता है"
              rows="4"
            />
            <div className="button-group">
              <button 
                onClick={handleAnalyzeJobDesc} 
                disabled={nlpLoading}
                className="analyze-btn"
              >
                {nlpLoading ? '🔄 Analyzing...' : '🔍 Analyze Description'}
              </button>
              {nlpResult && (
                <button onClick={clearNlpResults} className="clear-btn">
                  ❌ Clear
                </button>
              )}
            </div>
          </div>

          {/* NLP Results */}
          {nlpResult && (
            <div className={`nlp-results ${nlpResult.error ? 'error' : 'success'}`}>
              {nlpResult.error ? (
                <div className="error-message">
                  <h4>❌ Error</h4>
                  <p>{nlpResult.error}</p>
                </div>
              ) : (
                <div className="success-results">
                  <h4>✅ Analysis Complete!</h4>
                  <div className="result-grid">
                    <div className="result-item">
                      <span className="label">Detected Language:</span>
                      <span className="value">{nlpResult.detected_language}</span>
                    </div>
                    <div className="result-item">
                      <span className="label">Translated Text:</span>
                      <span className="value">{nlpResult.translated_text}</span>
                    </div>
                    <div className="result-item">
                      <span className="label">Extracted Skills:</span>
                      <span className="value skills">
                        {nlpResult.extracted_skills && nlpResult.extracted_skills.length > 0 
                          ? nlpResult.extracted_skills.join(', ') 
                          : 'No specific skills detected'}
                      </span>
                    </div>
                    <div className="result-item highlight">
                      <span className="label">Suggested Job Title:</span>
                      <span className="value job-title">{nlpResult.suggested_job_title}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Salary Prediction Form */}
        <div className="prediction-section">
          <div className="section-header">
            <h2>💰 Salary Prediction</h2>
            <p>Fill your details for accurate salary prediction</p>
          </div>

          <form onSubmit={handleSubmit} className="prediction-form">
            <div className="form-grid">
              <div className="form-group">
                <label>Years of Experience</label>
                <input 
                  name="experience" 
                  type="number" 
                  placeholder="e.g., 5" 
                  value={formData.experience} 
                  onChange={handleChange} 
                  required 
                  min="0"
                  max="50"
                  step="0.5"
                />
              </div>

              <div className="form-group">
                <label>Education Level</label>
                <select name="education_level" value={formData.education_level} onChange={handleChange}>
                  <option value="Bachelors">🎓 Bachelor's</option>
                  <option value="Masters">🎓 Master's</option>
                  <option value="PhD">🎓 PhD</option>
                </select>
              </div>

              <div className="form-group">
                <label>Job Title</label>
                <input
                  name="job_title"
                  type="text"
                  placeholder="e.g., Software Engineer"
                  value={formData.job_title}
                  onChange={handleChange}
                  required
                />
                <small>Or use the analyzer above to auto-fill</small>
              </div>

              <div className="form-group">
                <label>Industry</label>
                <select name="industry" value={formData.industry} onChange={handleChange}>
                  <option value="Tech">💻 Technology</option>
                  <option value="Finance">💰 Finance</option>
                  <option value="Health">🏥 Healthcare</option>
                  <option value="Education">📚 Education</option>
                  <option value="Manufacturing">🏭 Manufacturing</option>
                </select>
              </div>

              <div className="form-group">
                <label>Location</label>
                <select name="location" value={formData.location} onChange={handleChange}>
                  <option value="NY">🗽 New York</option>
                  <option value="CA">🌴 California</option>
                  <option value="TX">🤠 Texas</option>
                  <option value="IL">🏙️ Illinois</option>
                  <option value="WA">🌲 Washington</option>
                </select>
              </div>
            </div>

            <div className="form-actions">
              <button type="submit" disabled={loading} className="predict-btn">
                {loading ? '🔄 Predicting...' : '💰 Predict Salary'}
              </button>
              {prediction !== null && (
                <button type="button" onClick={clearPrediction} className="clear-btn">
                  ❌ Clear Result
                </button>
              )}
            </div>
          </form>

          {/* Prediction Result - FIXED VERSION */}
          {prediction !== null && (
            <div className="prediction-result">
              <div className="result-card">
                <h3>🎯 Predicted Salary</h3>
                <div className="salary-amount">
                  ${typeof prediction === 'number' ? prediction.toLocaleString() : 'N/A'}
                </div>
                <p>Based on your profile and market trends</p>
                <div className="salary-breakdown">
                  <span>📊 AI-Powered Prediction</span>
                  <span>🤖 Machine Learning Model</span>
                  <span>🔍 Real-time Analysis</span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <footer className="app-footer">
        <p>🚀 Built with React + Flask + NLP | Open Source Software Lab Project</p>
      </footer>
    </div>
  );
}

export default App;