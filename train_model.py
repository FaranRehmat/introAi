"""
train_model.py - CGD Chatbot AI Model Training Script
"""
import json
import pickle
import numpy as np
import re
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import cross_val_score
from sklearn.metrics import accuracy_score
import warnings
warnings.filterwarnings('ignore')

STOPWORDS = {
    'i','me','my','we','our','you','your','he','him','his','she','her','it','its',
    'they','them','what','which','who','this','that','these','those','am','is','are',
    'was','were','be','been','being','have','has','had','do','does','did','a','an',
    'the','and','but','if','or','as','of','at','by','for','with','about','to','from',
    'in','out','on','off','not','only','so','than','too','very','can','will','just',
    'should','now','please','tell','give','kya','kab','kahan','konsa','konsi','mujhe',
    'batao','hai','hain','ka','ki','ke','ko','se','mein','par','aur','ya','bhi',
    'woh','ap','tum','hum','jo','jab','kyun','kaise','kuch','sab'
}

SYNONYMS = {
    'mids':'midterm','mid':'midterm','ustaz':'teacher','professor':'teacher',
    'hod':'head of department','chairman':'head of department',
    'labs':'laboratory','lab':'laboratory','fee':'fees','tuition':'fees',
    'cgpa':'gpa','grade':'gpa','marks':'gpa','fyp':'final year project',
    'thesis':'final year project','unity':'game engine','unreal':'game engine',
    'godot':'game engine','scholarship':'financial aid','wazifa':'scholarship',
    'timetable':'schedule','timing':'schedule','admission':'admissions',
    'apply':'admissions','finals':'final exam','final':'final exam',
}

def preprocess_text(text):
    text = text.lower().strip()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    tokens = text.split()
    tokens = [SYNONYMS.get(token, token) for token in tokens]
    text = ' '.join(tokens)
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    corrections = {
        'scehdule':'schedule','techer':'teacher','admision':'admission',
        'labortory':'laboratory','examn':'exam','schlarship':'scholarship',
    }
    tokens = [corrections.get(t, t) for t in tokens]
    return ' '.join(tokens)

def load_data():
    data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'intents.json')
    with open(data_path, 'r', encoding='utf-8') as f:
        intents_data = json.load(f)
    X, y = [], []
    for intent in intents_data['intents']:
        for pattern in intent['patterns']:
            X.append(preprocess_text(pattern))
            y.append(intent['tag'])
    return X, y, intents_data

def train_models(X, y):
    print("="*60)
    print("CGD CHATBOT - AI MODEL TRAINING")
    print("="*60)
    print(f"\nTraining data: {len(X)} samples, {len(set(y))} intent classes")
    
    lr_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1,2), max_features=5000, sublinear_tf=True)),
        ('clf', LogisticRegression(max_iter=1000, C=5.0, solver='lbfgs'))
    ])
    nb_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1,2), max_features=3000)),
        ('clf', MultinomialNB(alpha=0.5))
    ])
    dt_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1,2), max_features=3000)),
        ('clf', DecisionTreeClassifier(max_depth=50, random_state=42))
    ])
    
    models = {
        'Logistic Regression': lr_pipeline,
        'Naive Bayes': nb_pipeline,
        'Decision Tree': dt_pipeline
    }
    
    best_model, best_score, best_name = None, 0, ""
    print("\nTraining and evaluating models...\n")
    for name, model in models.items():
        cv = min(5, len(set(y)))
        scores = cross_val_score(model, X, y, cv=cv, scoring='accuracy')
        mean_score = scores.mean()
        print(f"  {name}: CV Accuracy = {mean_score:.4f} (+/-{scores.std():.4f})")
        if mean_score > best_score:
            best_score = mean_score
            best_model = model
            best_name = name
    
    print(f"\nBest Model: {best_name} (Accuracy: {best_score:.4f})")
    best_model.fit(X, y)
    y_pred = best_model.predict(X)
    print(f"Training Accuracy: {accuracy_score(y, y_pred):.4f}")
    return best_model, best_name

def save_model(model, intents_data):
    models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
    os.makedirs(models_dir, exist_ok=True)
    
    with open(os.path.join(models_dir, 'cgd_chatbot_model.pkl'), 'wb') as f:
        pickle.dump(model, f)
    with open(os.path.join(models_dir, 'intents_data.pkl'), 'wb') as f:
        pickle.dump(intents_data, f)
    print(f"\nModel saved to: {models_dir}/")

def main():
    print("\nCGD HELP DESK - NLP MODEL TRAINING PIPELINE")
    print("Department of Computer Games Development - Air University\n")
    X, y, intents_data = load_data()
    model, model_name = train_models(X, y)
    save_model(model, intents_data)
    print("\nTRAINING COMPLETE!")
    print("Run 'python app.py' to start the chatbot server!\n")

if __name__ == '__main__':
    main()
