import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OUT_OF_SCOPE_MESSAGE = (
    "I'm only able to answer questions based on the content from the provided source. "
    "Your question appears to be outside that scope."
)

client = Groq(api_key=GROQ_API_KEY)


def enhance_query(query: str, context_info: str = "") -> str:
    prompt = (
        "You are a search query enhancement assistant. The user wants to query a vector database containing scraped website data. "
        f"The user is currently browsing/chatting about the website: {context_info}\n"
        "Your task is to take the user's raw query and expand it with relevant keywords, intent, and alternative phrasing to improve semantic search matching. "
        "CRITICAL INSTRUCTION: If the user's query contains pronouns like 'it', 'they', 'your' or completely lacks the entity/company name, YOU MUST PREPEND OR INJECT the website name into the enhanced query so the embedding search knows what entity the user is referring to.\n"
        "For example, if the query is 'did it provide a demo?', expand it to 'did [Website Name] provide a demo? demonstration, trial'. "
        "If the query is 'use cases', expand it to 'use cases of [Website Name], applications, solutions'.\n"
        "Output ONLY the enhanced query text. Do not include introductory text, explanations, or quotes.\n\n"
        f"Raw User Query: {query}"
    )
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.1,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error enhancing query: {e}")
        return query


def build_prompt(original_query: str, enhanced_query: str, context_chunks: list[str]) -> str:
    context = "\n\n".join(context_chunks)
    return (
        "You are an expert AI assistant that provides detailed, comprehensive, and well-structured answers "
        "based strictly on the provided context.\n\n"
        "### INSTRUCTIONS:\n"
        "1. Carefully analyze the provided context to answer the user's question.\n"
        "2. Provide a detailed, full-context answer rather than a short or one-line response. If the context contains a list of items or use cases, detail each one clearly.\n"
        "3. Use Markdown formatting (e.g., bullet points, bold text) to structure your answer beautifully and make it easy to read.\n"
        "4. If the provided context does not contain enough information to fully answer the question, clearly state that the information is not available in the context instead of guessing.\n"
        "5. Do NOT hallucinate or include outside knowledge.\n"
        "6. Keep the tone professional, helpful, and insightful.\n"
        "7. Output ONLY the answer directly. Do NOT include conversational filler, introductory phrases (e.g., 'Based on the provided context...'), or summary conclusions.\n\n"
        "### CONTEXT:\n"
        f"{context}\n\n"
        "### USER QUESTION:\n"
        f"{original_query}\n\n"
        "### ENHANCED QUERY (For your context of the user's intent):\n"
        f"{enhanced_query}\n\n"
        "### ANSWER:\n"
    )


def get_llm_response(query: str, enhanced_query: str, context_chunks: list[str]) -> str:
    if not context_chunks:
        return OUT_OF_SCOPE_MESSAGE

    prompt = build_prompt(query, enhanced_query, context_chunks)

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a senior-level technical AI assistant focused on accuracy and detailed explanations."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1024,
            temperature=0.2,
        )
        answer = response.choices[0].message.content.strip()
        return answer
    except Exception as e:
        print(f"Error getting LLM response: {e}")
        return "An error occurred while generating the response."
