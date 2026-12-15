"""Detect questions inside pasted conversations and build a compact prompt."""
import difflib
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


_TERM = re.compile(r"[A-Za-z0-9][A-Za-z0-9+#./-]*")


def context_terms(context, limit=200):
    """Distinctive terms from the meeting context: acronyms (SD-WAN, BGP), product names (Fortinet).

    Plain words and words capitalised only because they start a sentence are skipped.
    """
    context = context or ""
    terms = []
    for match in _TERM.finditer(context):
        word = match.group(0).strip(".-/")
        if len(word) < 2 or word.lower() in STOPWORDS:
            continue
        before = context[:match.start()].rstrip()
        sentence_start = not before or before[-1] in ".:;!?\n—-"
        distinctive = (word.isupper() or "-" in word or any(c.isdigit() for c in word)
                       or any(c.isupper() for c in word[1:])
                       or (word[0].isupper() and not sentence_start))
        if distinctive and word not in terms:
            terms.append(word)
    return terms[:limit]


def _squash(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def autocorrect(text, terms):
    """Fix misheard terms locally using the meeting context ("SD VAN" -> "SD-WAN").

    Looks at 1-3 word windows, compares them with spaces/punctuation removed, and
    replaces close matches. Short acronym-like terms allow looser matches.
    """
    keys = {_squash(t): t for t in terms if len(_squash(t)) >= 3}
    if not keys:
        return text
    words, out, i = text.split(), [], 0
    while i < len(words):
        best = None
        for n in (3, 2, 1):
            if i + n > len(words):
                continue
            window = words[i:i + n]
            # multi-word windows must not swallow ordinary words ("is fortinet" -> keep "is")
            if n > 1 and any(_squash(w) in STOPWORDS or _squash(w) in FILLERS for w in window):
                continue
            chunk = _squash("".join(window))
            if len(chunk) < 3:
                continue
            for key, term in keys.items():
                cutoff = 0.75 if len(key) <= 6 else 0.86
                if abs(len(key) - len(chunk)) > 3:
                    continue
                score = difflib.SequenceMatcher(None, chunk, key).ratio()
                if score >= cutoff and (best is None or score > best[0]):
                    best = (score, n, term)
        if best:
            _, n, term = best
            tail = re.search(r"[?.!,]+$", words[i + n - 1])
            out.append(term + (tail.group(0) if tail else ""))
            i += n
        else:
            out.append(words[i])
            i += 1
    return " ".join(out)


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
