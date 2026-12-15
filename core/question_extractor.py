"""Detect questions inside pasted conversations and build a compact prompt."""
import re

EXTRACTION_MIN_CHARS = 30
QUESTION_WORDS = {
    "what", "why", "how", "when", "where", "who", "whom", "which", "whose", "is", "are",
    "can", "could", "should", "would", "will", "do", "does", "did", "explain", "define",
    "describe", "compare", "list", "name",
}
STOPWORDS = QUESTION_WORDS | {
    "a", "an", "the", "of", "to", "in", "on", "for", "and", "or", "me", "you", "i", "we",
    "it", "this", "that", "with", "about", "between", "difference", "please", "tell", "my",
    "your", "be", "was", "were", "there", "us", "teach", "work", "works", "mean", "means",
}

_SENT_SPLIT = re.compile(r"(?<=[.?!])\s+|\n+")
_SPEAKER = re.compile(r"^\s*[\w .'-]{1,24}:\s+")       # "Interviewer: ..."
_TEACH = re.compile(r"^\s*teach\s+me(?:\s+about)?\s+(.+?)[\s.?!]*$", re.I | re.S)


def is_extraction_mode(text):
    """Spec rule: longer than 30 chars OR contains a question mark."""
    text = text.strip()
    return len(text) > EXTRACTION_MIN_CHARS or "?" in text


def extract_questions(text, limit=5):
    """Return up to `limit` question sentences found in the text."""
    found = []
    for raw in _SENT_SPLIT.split(text):
        sentence = _SPEAKER.sub("", raw).strip()
        if not sentence:
            continue
        words = sentence.lower().split()
        is_question = sentence.endswith("?") or (
            len(words) >= 3 and (words[0].strip(",") in QUESTION_WORDS or sentence.lower().startswith("tell me")))
        if is_question and sentence not in found:
            found.append(sentence)
    return found[:limit]


def build_user_prompt(text):
    """Return (prompt, mode, questions).

    Short / single questions are sent as-is (fewest tokens). Long pasted
    conversations get a hint listing the detected questions.
    """
    text = text.strip()
    if not is_extraction_mode(text):
        return text, "quick", []
    questions = extract_questions(text)
    if len(questions) > 1 or (questions and len(text) > 120):
        listed = "\n".join(f"{i}. {q}" for i, q in enumerate(questions, 1))
        prompt = (f"Conversation:\n\"\"\"\n{text}\n\"\"\"\n\nDetected questions:\n{listed}\n\n"
                  "Answer each detected question in the required format (one ❓ block per question).")
        return prompt, "extraction", questions
    return text, "quick" if questions else "extraction", questions


FILLERS = {"so", "and", "okay", "ok", "um", "uh", "well", "now", "alright", "right", "then",
           "but", "also", "just", "hey", "next", "actually", "and"}
ASK_PHRASES = {"tell me", "walk me", "give me", "help me", "talk about", "take me"}


def looks_like_question(text):
    """Live speech has no punctuation, so detect questions from the opening words."""
    text = text.strip()
    if text.endswith("?"):
        return True
    words = [w.strip(",.!").lower() for w in text.split()]
    while words and words[0] in FILLERS:
        words.pop(0)
    if len(words) < 3:
        return False
    head = " ".join(words[:5])
    return (words[0] in QUESTION_WORDS or " ".join(words[:2]) in ASK_PHRASES
            or "can you" in head or "could you" in head or "do you know" in head)


def parse_teach_request(text):
    """'Teach me about X' -> 'X', else None."""
    match = _TEACH.match(text)
    return match.group(1).strip() if match else None


def extract_topic(text, max_words=3):
    """Cheap local topic guess for learning stats (no model call)."""
    teach = parse_teach_request(text)
    if teach:
        return teach[:60]
    questions = extract_questions(text)
    source = questions[0] if questions else text
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z0-9+#.-]*", source)
             if w.lower() not in STOPWORDS and len(w) > 1]
    return " ".join(words[:max_words]).strip(".-") or None
