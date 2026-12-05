"""Select a checked reflection prompt from phrases, without grading prose."""

import re
import unicodedata


ROUTE_PROMPTS = [
    {
        "focus": "What a single route establishes",
        "phrases": ["one working route", "a feasible route", "a route of cost", "the route costs"],
        "question": (
            "The certificate lists a route from start to finish. What does this route show about the "
            "minimum cost? What separate evidence would rule out a cheaper route?"
        ),
        "worked_answer": (
            "A feasible route provides an upper bound: the minimum is at most that route’s cost. "
            "A matching lower bound is needed to establish the minimum."
        ),
        "certificate_pointer": "/route",
    },
    {
        "focus": "How the potentials give a lower bound",
        "phrases": ["edge inequalities", "the lower bound", "potential difference"],
        "question": (
            "Look at the terminal potential. How do the inequalities along a route turn the difference "
            "between its endpoint potentials into a bound on the route’s cost?"
        ),
        "worked_answer": (
            "Each edge cost is at least the increase in potential along that edge. Sum those "
            "inequalities: the intermediate potentials cancel. Every complete route then costs "
            "at least the terminal potential minus the starting potential."
        ),
        "certificate_pointer": "/labels/T",
    },
]


def tokens(text):
    """Ignore case and spacing while retaining punctuation and word boundaries."""
    return re.findall(r"[^\W_]+|[^\s]", unicodedata.normalize("NFC", text).casefold())


def rules(rows, certificate_value):
    """Accept a small, complete set of authored prompts anchored in the certificate."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= 12:
        return ()
    result = []
    for row in rows:
        if not isinstance(row, dict):
            return ()
        phrases = row.get("phrases")
        if not all(isinstance(row.get(key), str) and 0 < len(row[key].strip()) <= limit
                   for key, limit in (("focus", 120), ("question", 1000), ("worked_answer", 1000))):
            return ()
        if not isinstance(phrases, list) or not 1 <= len(phrases) <= 8:
            return ()
        for phrase in phrases:
            if not isinstance(phrase, str) or len(phrase) > 120:
                return ()
            words = sum(token.isalnum() for token in tokens(phrase))
            if not 2 <= words <= 12:
                return ()
        try:
            certificate_value(row.get("certificate_pointer"))
        except ValueError:
            return ()
        result.append(row)
    return result


def select(rows, response):
    """Choose a prompt only if the learner mentioned exactly one authored focus."""
    text = " " + " ".join(tokens(response)) + " "
    matches = []
    for index, row in enumerate(rows):
        for phrase in row["phrases"]:
            if " " + " ".join(tokens(phrase)) + " " in text:
                matches.append((index, phrase))
                break
    return matches[0] if len(matches) == 1 else None
