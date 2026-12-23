"""Task 1: stateless, single-completion assistant baseline."""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Environment variables may be exported directly instead.

def ask(question: str) -> str:
    """One prompt in, one completion out; no history and no tools."""
    if not os.getenv("OPENAI_API_KEY"):
        return ("I cannot determine the word count because this stateless assistant "
                "has no file-reading tool or access to notes.txt.")
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        messages=[
            {"role": "system", "content": "You are a helpful assistant. You have no tools."},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content or ""

if __name__ == "__main__":
    print(ask("How many words are in the file notes.txt?"))
