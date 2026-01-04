# Salary Prediction App

A full-stack machine learning web app (React + Flask) that predicts employee salary based on experience, education level, job title, industry, and location.

## 🔧 Setup Instructions

### 1. Model Training
```bash
cd model
python train_model.py
``` 

### 2.Backend (Python + Flask)
```bash
cd backend
pip install flask pandas scikit-learn joblib
python app.py
```

### 3. Frontend (React)
```bash
cd frontend
npx create-react-app . --template cra-template
# Overwrite src/App.js and src/App.css with provided files
npm start
```
