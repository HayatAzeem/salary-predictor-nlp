import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import OneHotEncoder
import joblib
import os

# Load dataset (synthetic example)
data = pd.DataFrame({
    'experience': [1, 3, 5, 7, 9, 2, 4, 6, 8, 10],
    'education_level': ['Bachelors', 'Masters', 'PhD', 'Bachelors', 'Masters',
                        'PhD', 'Bachelors', 'Masters', 'PhD', 'Bachelors'],
    'job_title': ['Engineer', 'Manager', 'Scientist', 'Engineer', 'Manager',
                  'Scientist', 'Engineer', 'Manager', 'Scientist', 'Engineer'],
    'industry': ['Tech', 'Finance', 'Health', 'Tech', 'Finance',
                 'Health', 'Tech', 'Finance', 'Health', 'Tech'],
    'location': ['NY', 'CA', 'TX', 'TX', 'CA', 'NY', 'TX', 'CA', 'NY', 'TX'],
    'salary': [60000, 80000, 120000, 65000, 85000, 125000, 70000, 88000, 130000, 75000]
})

X = data.drop('salary', axis=1)
y = data['salary']

categorical_cols = ['education_level', 'job_title', 'industry', 'location']
ohe = OneHotEncoder(sparse_output=False)
X_encoded = pd.DataFrame(ohe.fit_transform(X[categorical_cols]))
X_encoded.columns = ohe.get_feature_names_out(categorical_cols)
X_final = pd.concat([X[['experience']], X_encoded], axis=1)

X_train, X_test, y_train, y_test = train_test_split(X_final, y, test_size=0.2, random_state=42)

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print("R^2:", r2_score(y_test, y_pred))
print("MAE:", mean_absolute_error(y_test, y_pred))
print("MSE:", mean_squared_error(y_test, y_pred))

os.makedirs("model", exist_ok=True)
joblib.dump(model, "salary_model.pkl")
joblib.dump(ohe, "encoder.pkl")

X_test['salary'] = y_test
X_test.to_csv("test.csv", index=False)