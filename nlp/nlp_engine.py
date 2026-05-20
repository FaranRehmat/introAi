"""
CGD Help Desk - NLP Engine
============================
Handles intent classification, preprocessing, and response generation.
"""

import pickle
import json
import random
import re
import os


class CGDChatbotEngine:
    def __init__(self, models_dir='models/'):
        self.models_dir = models_dir
        self.model = None
        self.preprocessor = None
        self.intents_data = None
        self.context = {}
        self.load_model()

    def load_model(self):
        try:
            with open(f'{self.models_dir}chatbot_model.pkl', 'rb') as f:
                self.model = pickle.load(f)
            with open(f'{self.models_dir}preprocessor.pkl', 'rb') as f:
                self.preprocessor = pickle.load(f)
            with open(f'{self.models_dir}intents.pkl', 'rb') as f:
                self.intents_data = pickle.load(f)
            print("✅ Chatbot AI model loaded successfully")
        except FileNotFoundError:
            print("⚠️  Model not found. Run train_model.py first!")
            self._load_fallback()

    def _load_fallback(self):
        """Fallback: load intents directly for keyword matching"""
        try:
            with open('datasets/intents.json', 'r', encoding='utf-8') as f:
                self.intents_data = json.load(f)
            print("✅ Fallback mode: keyword matching enabled")
        except:
            self.intents_data = {"intents": []}

    def preprocess(self, text):
        if self.preprocessor:
            return self.preprocessor.preprocess(text)
        return text.lower()

    def classify_intent(self, text):
        """Classify user intent using trained ML model"""
        processed = self.preprocess(text)
        
        if self.model:
            intent = self.model.predict([processed])[0]
            try:
                confidence = self.model.predict_proba([processed]).max()
            except:
                confidence = 0.8
            return intent, float(confidence)
        
        # Fallback keyword matching
        return self._keyword_match(text)

    def _keyword_match(self, text):
        """Simple keyword-based fallback matching"""
        text_lower = text.lower()
        best_tag = 'help'
        best_score = 0

        for intent in self.intents_data.get('intents', []):
            score = 0
            for pattern in intent['patterns']:
                pattern_words = set(pattern.lower().split())
                text_words = set(text_lower.split())
                overlap = len(pattern_words & text_words)
                if overlap > score:
                    score = overlap
            if score > best_score:
                best_score = score
                best_tag = intent['tag']

        confidence = min(0.9, 0.4 + (best_score * 0.1))
        return best_tag, confidence

    def get_response(self, intent_tag):
        """Get a random response for the given intent"""
        for intent in self.intents_data.get('intents', []):
            if intent['tag'] == intent_tag:
                return random.choice(intent['responses'])
        return "I'm not sure about that. Please contact the CGD department directly at cgd@mail.au.edu.pk or call +92-51-9262705 😊"

    def chat(self, user_message, session_id='default'):
        """Main chat function - process message and return response"""
        if not user_message or not user_message.strip():
            return {
                'response': "Please type a message! I'm here to help 😊",
                'intent': 'empty',
                'confidence': 0.0
            }

        # Classify intent
        intent, confidence = self.classify_intent(user_message)

        # Low confidence fallback
        if confidence < 0.25:
            response = (
                "Hmm, I'm not quite sure what you're asking 🤔\n\n"
                "Try asking about:\n"
                "• **Exams** (midterm/final schedule)\n"
                "• **Faculty** (teachers, HOD, office hours)\n"
                "• **Labs** (timings, equipment)\n"
                "• **Courses** (curriculum, timetable)\n"
                "• **Scholarships, Fees, Admissions**\n\n"
                "Or type **'help'** to see all options!"
            )
            return {'response': response, 'intent': 'unknown', 'confidence': confidence}

        # Get response
        response = self.get_response(intent)

        return {
            'response': response,
            'intent': intent,
            'confidence': confidence
        }


# =============================================
# RECOMMENDATION ENGINE
# =============================================
class CGDRecommendationEngine:
    def __init__(self):
        self.interests_map = {
            'graphics': {
                'engines': ['Unity (with URP/HDRP)', 'Unreal Engine 5'],
                'languages': ['C#', 'HLSL', 'C++'],
                'resources': ['Learn Shader Graph', 'GPU Gems (NVIDIA)', 'Catlike Coding (Unity Shaders)'],
                'courses': ['Computer Graphics', 'Shader Programming', 'VR/AR Development']
            },
            'ai': {
                'engines': ['Unity ML-Agents', 'Godot (GDScript AI)'],
                'languages': ['Python', 'C#', 'C++'],
                'resources': ['Unity ML-Agents Toolkit', 'GameAIPro.com', 'AI for Games book'],
                'courses': ['AI for Games', 'Machine Learning', 'Algorithms']
            },
            'mobile': {
                'engines': ['Unity', 'Godot'],
                'languages': ['C#', 'Java', 'Kotlin'],
                'resources': ['Unity Mobile Dev', 'Google Play Academy', 'Udemy Mobile Games'],
                'courses': ['Mobile Game Development', 'UI/UX Design']
            },
            'multiplayer': {
                'engines': ['Unity (Photon SDK)', 'Unreal Engine 5'],
                'languages': ['C#', 'C++', 'Python (backend)'],
                'resources': ['Photon Engine docs', 'Mirror Networking', 'Fish-Net'],
                'courses': ['Multiplayer Game Systems', 'Network Programming']
            },
            'vr': {
                'engines': ['Unity (XR Toolkit)', 'Unreal Engine (VR Template)'],
                'languages': ['C#', 'C++', 'Python'],
                'resources': ['Meta Quest Developer Hub', 'OpenXR SDK', 'XR Interaction Toolkit'],
                'courses': ['VR/AR Development', 'Computer Graphics', '3D Modeling']
            },
            '2d': {
                'engines': ['Godot', 'Unity 2D', 'GameMaker Studio 2'],
                'languages': ['GDScript', 'C#', 'GML'],
                'resources': ['GDQuest (Godot)', 'Brackeys 2D Unity', 'HeartBeast (GameMaker)'],
                'courses': ['Game Design Fundamentals', 'Game Mechanics']
            }
        }

    def recommend(self, interest_keyword):
        interest_keyword = interest_keyword.lower()
        for key, data in self.interests_map.items():
            if key in interest_keyword:
                return self._format_recommendation(key, data)
        return self._general_recommendation()

    def _format_recommendation(self, interest, data):
        result = f"🎯 **Recommendations for {interest.upper()} Development:**\n\n"
        result += f"**🎮 Game Engines:**\n"
        for e in data['engines']:
            result += f"• {e}\n"
        result += f"\n**💻 Languages:**\n"
        for l in data['languages']:
            result += f"• {l}\n"
        result += f"\n**📚 Resources:**\n"
        for r in data['resources']:
            result += f"• {r}\n"
        result += f"\n**📖 Relevant CGD Courses:**\n"
        for c in data['courses']:
            result += f"• {c}\n"
        return result

    def _general_recommendation(self):
        return (
            "🎮 **General CGD Recommendations:**\n\n"
            "Tell me your interest area for personalized recommendations!\n"
            "Try: graphics, AI, mobile, multiplayer, VR/AR, or 2D games\n\n"
            "**Starting Out? Follow This Path:**\n"
            "1️⃣ Learn C# basics\n"
            "2️⃣ Start with Unity (beginner friendly)\n"
            "3️⃣ Build 2-3 small games\n"
            "4️⃣ Move to Unreal Engine for AAA-style projects\n"
            "5️⃣ Specialize (AI, VR, Multiplayer, etc.)"
        )

    def suggest_fyp_ideas(self):
        ideas = [
            "🎮 **AI-Powered NPC Behavior System** - NPCs that adapt to player behavior using ML",
            "🥽 **VR Heritage Tour of Lahore** - Virtual reality historical experience",
            "📱 **Urdu Educational Game for Kids** - Language learning through gameplay",
            "🌍 **Procedural World Generator** - Infinite terrain using noise algorithms",
            "🤖 **Reinforcement Learning Racing AI** - Self-driving car that learns from track",
            "🏥 **VR Medical Training Simulator** - Surgery practice in virtual reality",
            "🎯 **Multiplayer Battle Royale (Mobile)** - Mobile-optimized battle royale",
            "🧩 **Adaptive Difficulty Engine** - Game that adjusts difficulty to player skill",
            "🎭 **Emotion-Driven NPC System** - NPCs with emotional states and memory",
            "🌐 **Pakistan Virtual History Game** - Educational game about Pakistani history"
        ]
        response = "💡 **FYP Ideas for CGD Students:**\n\n"
        for idea in random.sample(ideas, min(5, len(ideas))):
            response += f"{idea}\n"
        response += "\n📧 Discuss with your FYP supervisor for approval!"
        return response
