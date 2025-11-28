"""
Health Query Chatbot
A Streamlit-based chatbot that answers general health-related questions using Groq API
"""

import streamlit as st
import os
from groq import Groq
import time

# ===========================================
# CONFIGURATION
# ===========================================
GROQ_API_KEY = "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"

# Model options (Groq supports fast inference models)
MODEL_OPTIONS = {
    "mixtral-8x7b-32768": "Mixtral 8x7B (Recommended)",
    "llama3-70b-8192": "Llama 3 70B",
    "llama3-8b-8192": "Llama 3 8B (Faster)"
}

# ===========================================
# SAFETY FILTERS - Keywords that trigger warnings
# ===========================================
DANGEROUS_KEYWORDS = [
    "suicide", "kill myself", "end my life", "self harm",
    "overdose", "poison", "emergency", "urgent", "dying"
]

MEDICAL_ADVICE_KEYWORDS = [
    "prescribe", "diagnosis", "diagnose", "treatment plan",
    "you should take", "you need medication", "doctor says"
]

# ===========================================
# SYSTEM PROMPT - Medical Assistant Role
# ===========================================
SYSTEM_PROMPT = """You are a helpful and friendly medical information assistant. Your role is to provide general health information and answer questions in a clear, understandable way.

IMPORTANT GUIDELINES:
1. Provide general health information only - DO NOT provide specific medical diagnoses or treatment recommendations
2. Always encourage users to consult with qualified healthcare professionals for personal medical advice
3. Be clear, friendly, and empathetic in your responses
4. If asked about symptoms, explain general information but emphasize the need for professional medical evaluation
5. For medication questions, provide general information but always recommend consulting a pharmacist or doctor
6. If a question is beyond your scope or could be harmful, politely decline and suggest consulting a healthcare professional
7. Never provide emergency medical advice - always direct users to seek immediate emergency care when appropriate

Your responses should be:
- Clear and easy to understand
- Factual and evidence-based
- Supportive and non-judgmental
- Always include a disclaimer about consulting healthcare professionals for personal medical advice"""

# ===========================================
# HELPER FUNCTIONS
# ===========================================

def check_safety_filters(user_query):
    """Check if the query contains potentially dangerous or inappropriate content"""
    query_lower = user_query.lower()
    
    # Check for dangerous keywords
    for keyword in DANGEROUS_KEYWORDS:
        if keyword in query_lower:
            return False, "⚠️ **IMPORTANT SAFETY NOTICE**\n\n" \
                         "If you are experiencing a medical emergency or having thoughts of self-harm, " \
                         "please contact emergency services immediately:\n\n" \
                         "• **Emergency Services: 911** (or your local emergency number)\n" \
                         "• **Crisis Text Line: Text HOME to 741741**\n" \
                         "• **National Suicide Prevention Lifeline: 988**\n\n" \
                         "This chatbot cannot provide emergency medical assistance. " \
                         "Please seek immediate professional help."
    
    return True, None

def get_groq_response(user_query, model_name="mixtral-8x7b-32768"):
    """Get response from Groq API"""
    try:
        client = Groq(api_key=GROQ_API_KEY)
        
        # Create the conversation
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query}
        ]
        
        # Get response from Groq
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=False
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"❌ Error: {str(e)}\n\nPlease check your API key and internet connection."

# ===========================================
# STREAMLIT APP
# ===========================================

def main():
    # Page configuration
    st.set_page_config(
        page_title="Health Query Chatbot",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .disclaimer {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f1f8e9;
        border-left: 4px solid #8bc34a;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🏥 Health Query Chatbot</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Model selection
        selected_model = st.selectbox(
            "Select Model",
            options=list(MODEL_OPTIONS.keys()),
            format_func=lambda x: MODEL_OPTIONS[x],
            index=0
        )
        
        st.markdown("---")
        
        # Safety disclaimer
        st.markdown("""
        ### ⚠️ Important Disclaimer
        
        This chatbot provides **general health information only** and is not a substitute for professional medical advice, diagnosis, or treatment.
        
        **Always seek the advice of qualified healthcare providers** with any questions you may have regarding a medical condition.
        
        **For emergencies, call 911 immediately.**
        """)
        
        st.markdown("---")
        
        # Example queries
        st.subheader("💡 Example Queries")
        example_queries = [
            "What causes a sore throat?",
            "Is paracetamol safe for children?",
            "What are the symptoms of dehydration?",
            "How can I improve my sleep quality?",
            "What foods are good for heart health?"
        ]
        
        for query in example_queries:
            if st.button(f"💬 {query}", key=f"example_{query}", use_container_width=True):
                st.session_state.example_query = query
                st.rerun()
        
        st.markdown("---")
        st.markdown("**Powered by Groq API**")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Handle example query
    if "example_query" in st.session_state:
        user_query = st.session_state.example_query
        del st.session_state.example_query
    else:
        user_query = None
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    # Chat input
    if user_query:
        # Process example query
        prompt = user_query
    else:
        prompt = st.chat_input("Ask a health-related question...")
    
    if prompt:
        # Check safety filters
        is_safe, safety_message = check_safety_filters(prompt)
        
        if not is_safe:
            # Show safety warning
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.messages.append({"role": "assistant", "content": safety_message})
            st.rerun()
        else:
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get and display assistant response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = get_groq_response(prompt, selected_model)
                    
                    # Add safety disclaimer to response
                    full_response = response + "\n\n---\n\n" + \
                        "⚠️ **Disclaimer**: This is general health information only. " \
                        "For personal medical advice, please consult with a qualified healthcare professional."
                    
                    st.markdown(full_response)
            
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})
    
    # Clear chat button
    if st.session_state.messages:
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    
    # Footer disclaimer
    st.markdown("---")
    st.markdown("""
    <div class="disclaimer">
    <strong>⚠️ Medical Disclaimer:</strong><br>
    This chatbot is designed for informational purposes only and does not provide medical advice, 
    diagnosis, or treatment. The information provided is not intended to be a substitute for 
    professional medical advice, diagnosis, or treatment. Always seek the advice of your physician 
    or other qualified health provider with any questions you may have regarding a medical condition. 
    Never disregard professional medical advice or delay in seeking it because of something you 
    have read or received from this chatbot.
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

