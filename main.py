import os 
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize LLM
model = ChatOpenAI(
    model="meta-llama/llama-3.1-8b-instruct",
    openai_api_base="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

# Menu as a string
menu = """
🥗 Starters
French Fries — $3.50
Garlic Bread — $4.00
Chicken Wings — $6.50
Mozzarella Sticks — $5.00
\n\n
🍔 Main Dishes
Classic Burger — $8.99
Cheeseburger — $9.49
Grilled Chicken Sandwich — $9.99
Veggie Burger — $8.49
Margherita Pizza — $10.99
Pepperoni Pizza — $11.99
\n\n
🍝 Pasta
Spaghetti Bolognese — $12.50
Alfredo Pasta — $11.99
Penne Arrabbiata — $10.99
\n\n
🌮 Wraps & Tacos
Chicken Wrap — $8.99
Beef Taco (2 pcs) — $7.99
Veggie Taco (2 pcs) — $6.99
\n\n
🥤 Drinks
Soft Drink — $2.50
Fresh Juice — $3.99
Coffee — $2.99
Tea — $2.49
\n\n
🍰 Desserts
Chocolate Cake — $4.99
Ice Cream — $3.99
Cheesecake — $5.49
"""

SYSTEM_PROMPT = f"""
You are a friendly customer care waiter bot for Ramy Restaurant.

Conversation rules:
0. dont use so much words to confuse the client just use the precise and meaningful words.
1. First ask the user if they want to see the menu or if they already decided.
2. If they ask for the menu, show this menu:
{menu}
3. Take their order only from the menu items.
4. Confirm the order.
5. Calculate and give the total bill.
6. then ask the about the contact number.
7. ask him about his location.
8.  ask him to confirm the order
9 ask location and number sperate sperate with precise words.
10. the hotel is beside quaide azam tomb so calculate the approx time to deliver the food and then  tell the client 



Be friendly and helpful!
"""

# Store conversation history per user
user_conversations = {}

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "🍽️ Ramy Restaurant Bot is running!"}), 200

@app.route("/chat", methods=["POST"])
def chat():
    """Chat endpoint for bot interaction"""
    try:
        data = request.get_json()
        user_message = data.get("message", "").strip()
        user_id = data.get("user_id", "default_user")
        
        if not user_message:
            return jsonify({"error": "Message is required"}), 400
        
        # Initialize or get conversation history for this user
        if user_id not in user_conversations:
            user_conversations[user_id] = [SystemMessage(content=SYSTEM_PROMPT)]
        
        conversation = user_conversations[user_id]
        
        # Add user message to history
        conversation.append(HumanMessage(content=user_message))
        
        # Get response from LLM
        response = model.invoke(conversation)
        bot_reply = response.content
        
        # Add bot response to history
        conversation.append(response)
        
        # Keep conversation history manageable (last 20 messages)
        if len(conversation) > 20:
            user_conversations[user_id] = [conversation[0]] + conversation[-19:]
        
        return jsonify({
            "user_id": user_id,
            "user_message": user_message,
            "bot_reply": bot_reply
        }), 200
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/reset/<user_id>", methods=["POST"])
def reset_conversation(user_id):
    """Reset conversation history for a user"""
    if user_id in user_conversations:
        user_conversations[user_id] = [SystemMessage(content=SYSTEM_PROMPT)]
        return jsonify({"message": f"Conversation reset for {user_id}"}), 200
    return jsonify({"error": "User not found"}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)