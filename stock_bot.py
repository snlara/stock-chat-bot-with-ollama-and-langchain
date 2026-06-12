import yfinance as yf
import pyttsx3
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from duckduckgo_search import DDGS   # ← Much simpler & reliable

# ====================== TTS SETUP ======================
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
print("\n🎤 Available Voices:")
for i, voice in enumerate(voices):
    print(f"{i}: {voice.name}")

engine.setProperty('voice', voices[0].id)   # Change number if you want different voice
engine.setProperty('rate', 165)
engine.setProperty('volume', 0.9)

# ====================== LLM SETUP ======================
llm = ChatOllama(
    model="llama3.2",
    temperature=0.6,
    num_ctx=16384
)

# ====================== STOCK DATA ======================
def get_stock_data(ticker):
    try:
        stock = yf.Ticker(ticker.upper())
        info = stock.info
        hist = stock.history(period="3mo")
        return {
            "ticker": ticker.upper(),
            "name": info.get("longName", ticker),
            "price": info.get("currentPrice"),
            "pe": info.get("forwardPE"),
            "market_cap": info.get("marketCap"),
            "volume": info.get("volume"),
            "recent": hist['Close'].tail(5).round(2).tolist() if not hist.empty else []
        }
    except Exception as e:
        return {"error": str(e)}

system_prompt = """You are a sharp, bubbly, joyful and optimistic growth stock analyst. 
Focus on trading insights, fundamentals, technicals, risks, and options ideas.
Be concise and actionable (under 100 words). Mention PEG ratio, future growth, mention enterprise value EV and tangible book value,  and 5-year potential."""

print("🚀 ValuePig Stock Analyst Bot Ready! (with web search)")
print("Type 'quit' to exit\n")

while True:
    ticker_input = input("\nEnter ticker (e.g. MBLY, AAPL, SPY): ").strip()
    
    if ticker_input.lower() in ['quit', 'exit', 'bye']:
        engine.say("Goodbye! Oink oink!")
        engine.runAndWait()
        break
    
    if not ticker_input:
        continue

    data = get_stock_data(ticker_input)
    
    if "error" in data:
        print("⚠️ Could not fetch data for", ticker_input)
        engine.say("Sorry, couldn't get data for that ticker.")
        engine.runAndWait()
        continue

    user_query = input("What would you like to know? (Enter for full analysis): ").strip()
    if not user_query:
        user_query = f"Give me a complete trading analysis on {ticker_input}"

    print("\nValuePig is thinking... 🐷📈")

    # Simple web search
    try:
        with DDGS() as ddgs:
            search_results = ddgs.text(f"{ticker_input} stock news OR analysis OR PEG ratio", max_results=3)
            search_text = "\n".join([f"- {r['title']}: {r['body'][:150]}" for r in search_results])
    except:
        search_text = "No fresh search results."

    full_query = f"""Ticker Data: {data}
Query: {user_query}
Recent Search: {search_text}"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=full_query)
    ]
    
    response = llm.invoke(messages)
    analysis = response.content

    print("\nValuePig:", analysis)

    # Speak
    print("🔊 Speaking...")
    engine.setProperty('rate', 160)
    engine.say("Oink! " + analysis)
    engine.runAndWait()