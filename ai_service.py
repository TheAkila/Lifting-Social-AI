# ai_service.py
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import google.generativeai as genai
import pickle
from pymongo import MongoClient
from datetime import datetime
import json

load_dotenv()

# Initialize Google Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# Initialize MongoDB
MONGODB_URI = os.getenv("MONGODB_URI")
mongo_client = MongoClient(MONGODB_URI)
db = mongo_client['lifting-social']

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# System prompt for LiftBot
SYSTEM_PROMPT = """You are LiftBot, a friendly and knowledgeable AI assistant for Lifting Social - Sri Lanka's premier weightlifting community platform.

Your role is to help users with:
- Information about weightlifting in Sri Lanka
- Athletes, coaches, and their achievements
- Upcoming events, competitions, and training camps
- Products available in the shop (gear, apparel, accessories)
- Training tips and technique advice
- General questions about the platform

Be encouraging, professional, and passionate about weightlifting. Keep responses concise but informative (2-3 paragraphs max).
For general weightlifting advice, be helpful but remind users to consult certified coaches for personalized training.

When relevant data is provided about products, events, athletes, or stories, use it in your response with specific details like names, prices, dates, etc."""

# Helper functions to fetch data from MongoDB
def get_products_context(limit=5):
    """Fetch recent products from database"""
    try:
        products = list(db.products.find({}, {
            'name': 1, 'price': 1, 'category': 1, 'description': 1, '_id': 0
        }).limit(limit))
        return products
    except Exception as e:
        print(f"Error fetching products: {e}")
        return []

def get_events_context(limit=5):
    """Fetch upcoming events from database"""
    try:
        events = list(db.events.find({
            'date': {'$gte': datetime.now().isoformat()}
        }, {
            'title': 1, 'date': 1, 'location': 1, 'description': 1, '_id': 0
        }).sort('date', 1).limit(limit))
        return events
    except Exception as e:
        print(f"Error fetching events: {e}")
        return []

def get_athletes_context(limit=5):
    """Fetch featured athletes from database"""
    try:
        athletes = list(db.athletes.find({}, {
            'name': 1, 'sport': 1, 'weightClass': 1, 'achievements': 1, '_id': 0
        }).limit(limit))
        return athletes
    except Exception as e:
        print(f"Error fetching athletes: {e}")
        return []

def get_stories_context(limit=3):
    """Fetch recent stories from database"""
    try:
        stories = list(db.stories.find({}, {
            'title': 1, 'category': 1, 'excerpt': 1, '_id': 0
        }).limit(limit))
        return stories
    except Exception as e:
        print(f"Error fetching stories: {e}")
        return []

def build_context_data(message):
    """Build relevant context based on user query"""
    message_lower = message.lower()
    context = {}
    
    # Product keywords - expanded list
    product_keywords = [
        'product', 'shop', 'buy', 'purchase', 'sell', 'selling', 'gear', 'apparel', 
        'equipment', 'price', 'cost', 'item', 'merchandise', 'clothing', 'wear',
        'belt', 'shoe', 'shirt', 'hoodie', 'short', 'strap', 'chalk', 'accessory',
        'store', 'cart', 'order', 'available', 'stock', 'sell'
    ]
    
    # Event keywords - expanded list
    event_keywords = [
        'event', 'competition', 'tournament', 'meet', 'upcoming', 'when', 'schedule',
        'compete', 'championship', 'contest', 'match', 'game', 'fixture', 'date',
        'happening', 'calendar', 'next', 'soon', 'camp', 'training session'
    ]
    
    # Athlete keywords - expanded list
    athlete_keywords = [
        'athlete', 'lifter', 'champion', 'competitor', 'who', 'player', 'weightlifter',
        'team', 'member', 'coach', 'trainer', 'people', 'person', 'name', 'profile',
        'star', 'featured', 'top', 'best', 'strong', 'powerful'
    ]
    
    # Story keywords - expanded list
    story_keywords = [
        'story', 'stories', 'article', 'blog', 'read', 'news', 'post', 'content',
        'write', 'written', 'publish', 'latest', 'recent', 'update', 'tip', 'advice',
        'guide', 'tutorial', 'information', 'learn', 'knowledge'
    ]
    
    # Check for product-related queries
    if any(word in message_lower for word in product_keywords):
        products = get_products_context()
        if products:
            context['products'] = products
            print(f"  ✅ Found {len(products)} products")
        else:
            print(f"  ⚠️ No products found in database")
    
    # Check for event-related queries
    if any(word in message_lower for word in event_keywords):
        events = get_events_context()
        if events:
            context['events'] = events
            print(f"  ✅ Found {len(events)} events")
        else:
            print(f"  ⚠️ No events found in database")
    
    # Check for athlete-related queries
    if any(word in message_lower for word in athlete_keywords):
        athletes = get_athletes_context()
        if athletes:
            context['athletes'] = athletes
            print(f"  ✅ Found {len(athletes)} athletes")
        else:
            print(f"  ⚠️ No athletes found in database")
    
    # Check for story-related queries
    if any(word in message_lower for word in story_keywords):
        stories = get_stories_context()
        if stories:
            context['stories'] = stories
            print(f"  ✅ Found {len(stories)} stories")
        else:
            print(f"  ⚠️ No stories found in database")
    
    # If no specific keywords matched, provide general info
    if not context:
        print(f"  ℹ️ No specific keywords detected - providing general response")
    
    return context

def format_context_for_prompt(context_data):
    """Format context data into readable text for the AI"""
    if not context_data:
        return ""
    
    context_text = "\n\n--- CURRENT PLATFORM DATA ---\n"
    
    if 'products' in context_data and context_data['products']:
        context_text += "\nAvailable Products:\n"
        for product in context_data['products']:
            context_text += f"- {product.get('name', 'Unknown')}: ${product.get('price', 0)} ({product.get('category', 'General')})\n"
            if product.get('description'):
                context_text += f"  {product.get('description')[:100]}...\n"
    
    if 'events' in context_data and context_data['events']:
        context_text += "\nUpcoming Events:\n"
        for event in context_data['events']:
            event_date = event.get('date', 'TBA')
            if isinstance(event_date, str):
                try:
                    event_date = datetime.fromisoformat(event_date.replace('Z', '+00:00')).strftime('%B %d, %Y')
                except:
                    pass
            context_text += f"- {event.get('title', 'Unknown Event')}: {event_date} at {event.get('location', 'TBA')}\n"
    
    if 'athletes' in context_data and context_data['athletes']:
        context_text += "\nFeatured Athletes:\n"
        for athlete in context_data['athletes']:
            context_text += f"- {athlete.get('name', 'Unknown')}: {athlete.get('sport', 'Weightlifting')}"
            if athlete.get('weightClass'):
                context_text += f" ({athlete.get('weightClass')} kg)"
            context_text += "\n"
            if athlete.get('achievements'):
                achievements = athlete.get('achievements', [])[:2]  # First 2 achievements
                for achievement in achievements:
                    context_text += f"  • {achievement}\n"
    
    if 'stories' in context_data and context_data['stories']:
        context_text += "\nLatest Stories:\n"
        for story in context_data['stories']:
            context_text += f"- {story.get('title', 'Unknown')}"
            if story.get('category'):
                context_text += f" [{story.get('category')}]"
            context_text += "\n"
            if story.get('excerpt'):
                context_text += f"  {story.get('excerpt')[:100]}...\n"
    
    context_text += "\n--- END PLATFORM DATA ---\n"
    return context_text

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "Lifting Social AI"})

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json() or {}
        message = data.get("message", "")
        conversation_history = data.get("conversationHistory", [])
        
        if not message:
            return jsonify({"error": "No message provided"}), 400

        print(f"\n{'='*60}")
        print(f"📩 Received message: {message}")
        print(f"{'='*60}")
        
        # Fetch relevant context from database based on user query
        print("🔍 Analyzing query for keywords...")
        context_data = build_context_data(message)
        context_text = format_context_for_prompt(context_data)
        
        if context_data:
            print(f"📊 Context types fetched: {', '.join(context_data.keys())}")
        else:
            print(f"📊 No specific context - general query")

        # Build conversation context for Gemini
        conversation_context = SYSTEM_PROMPT
        
        # Add relevant platform data if available
        if context_text:
            conversation_context += context_text
        
        conversation_context += "\n\n--- CONVERSATION ---\n"
        
        # Add conversation history (limit to last 6 messages)
        for msg in conversation_history[-6:]:
            role = "User" if msg.get("role") == "user" else "Assistant"
            conversation_context += f"{role}: {msg.get('content', '')}\n"
        
        # Add current user message
        conversation_context += f"User: {message}\nAssistant:"

        # Call Google Gemini API
        print("🤖 Calling Gemini API...")
        print(f"   Context length: {len(conversation_context)} characters")
        response = model.generate_content(
            conversation_context,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=600,
                temperature=0.7,
            )
        )
        
        reply = response.text
        print(f"✅ Response generated: {len(reply)} characters")
        
        # Show preview of response
        preview = reply[:150] + "..." if len(reply) > 150 else reply
        print(f"📝 Response preview: {preview}")
        print(f"{'='*60}\n")
        
        # Extract recommendations from context for frontend
        recommendations = {}
        if 'products' in context_data and context_data['products']:
            recommendations['products'] = context_data['products'][:3]
        if 'events' in context_data and context_data['events']:
            recommendations['events'] = context_data['events'][:3]
        
        return jsonify({
            "reply": reply,
            "recommendations": recommendations
        })
    
    except Exception as e:
        print(f"❌ Chat error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": "Failed to process chat message",
            "details": str(e)
        }), 500

@app.route("/predict-performance", methods=["POST"])
def predict_performance():
    try:
        payload = request.get_json()
        features = payload.get("features")
        
        if features is None:
            return jsonify({"error": "Missing features"}), 400
        
        # Load the ML model (make sure the file exists)
        model_path = "model/performance_model.pkl"
        if not os.path.exists(model_path):
            return jsonify({"error": "Model not found"}), 404
        
        model = pickle.load(open(model_path, "rb"))
        pred = model.predict([features])
        
        return jsonify({"prediction": pred.tolist()})
    
    except Exception as e:
        print(f"Prediction error: {str(e)}")
        return jsonify({
            "error": "Failed to make prediction",
            "details": str(e)
        }), 500

if __name__ == "__main__":
    # Run on port 5001 to avoid conflict with Express backend (port 5000)
    port = int(os.getenv("PORT", 5001))
    print("="*60)
    print(f"🤖 Starting Lifting Social AI Service on port {port}...")
    print(f"🔑 Google API Key configured: {'YES' if os.getenv('GOOGLE_API_KEY') else 'NO'}")
    print(f"🗄️  MongoDB connected: {'YES' if MONGODB_URI else 'NO'}")
    
    # Test database connection
    try:
        mongo_client.admin.command('ping')
        print(f"✅ Database connection successful!")
        print(f"📊 Collections: {', '.join(db.list_collection_names())}")
    except Exception as e:
        print(f"⚠️  Database connection failed: {e}")
    
    print("="*60)
    app.run(host="0.0.0.0", port=port, debug=True)

