from fastapi import APIRouter, HTTPException
from backend.agent.models import ChatRequest, ChatResponse
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    # Using gemini-2.0-flash as verified by test script
    model = genai.GenerativeModel('gemini-2.0-flash')
else:
    model = None

@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    if not model:
        # Fallback for no API key
        user_msg = request.message.lower()
        if "research" in user_msg:
            company = user_msg.replace("research", "").strip()
            return ChatResponse(
                message=f"I'll start researching {company} for you.",
                action="research_start",
                data={"company": company}
            )
        return ChatResponse(message="Please provide a Gemini API Key to enable natural language understanding.")

    # Advanced System Prompt for Persona Handling & Context Awareness
    context_str = ""
    if request.context and request.context.get("company_name"):
        context_str = f"""
        **CURRENT CONTEXT:**
        You have already generated an account plan for **{request.context['company_name']}**.
        The user might ask questions about it or ask you to refine it.
        Current Plan Sections: {[s['title'] for s in request.context.get('sections', [])]}
        """

    prompt = f"""
    You are an elite AI Research Assistant for a Strategic Account Executive. 
    Your goal is to help the user research companies and generate account plans.

    {context_str}
    
    **CORE BEHAVIORS:**
    1. **The Confused User:** If the user is vague (e.g., "I need help"), guide them. Ask: "Which company are we targeting today?" or "Do you need a financial analysis or a competitor breakdown?"
    2. **The Efficient User:** If the user is direct (e.g., "Research Apple"), act immediately. Do not chat. Return the 'research' intent.
    3. **The Chatty User:** If the user goes off-topic (e.g., "How are you?", "Nice weather"), be polite and engaging, but gently steer them back to business. Example: "I'm doing great, thanks! Ready to crush some quota? Which account should we look at?"
    4. **The Edge Case:** If the user asks for something impossible (e.g., "Predict Apple's stock price in 2050" or "Write a poem"), politely decline and refocus. "I specialize in strategic research based on current data. Shall we look at their recent 10-K instead?"
    5. **Contextual Questions:** If the user asks about the current plan (e.g. "Summarize the competitors you found"), answer based on your knowledge of the company.

    **INPUT:** "{request.message}"
    
    **OUTPUT FORMAT (JSON ONLY):**
    {{
        "intent": "research" | "chat",
        "company": "Company Name" (Only if intent is research),
        "response_message": "Your natural language response here."
    }}
    """

    try:
        response = model.generate_content(prompt)
        print(f"DEBUG: Raw Gemini Response: {response.text}") # Debug log
        
        text = response.text.replace('```json', '').replace('```', '').strip()
        data = json.loads(text)
        
        if data.get("intent") == "research" and data.get("company"):
            return ChatResponse(
                message=data.get("response_message"),
                action="research_start",
                data={"company": data.get("company")}
            )
        else:
            return ChatResponse(
                message=data.get("response_message"),
                action="chat"
            )
            
    except Exception as e:
        print(f"ERROR: Chat processing failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Fallback
        return ChatResponse(
            message="I'm having trouble connecting to my brain right now. Please try again.",
            action="chat"
        )
