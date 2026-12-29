
import re


def clean_text(text):
    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove unwanted control characters
    text = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f]",
        " ",
        text
    )

    cleaned_lines = []

    for line in text.split("\n"):

        # Normalize spaces
        line = re.sub(r"[ \t]+", " ", line).strip()

        if not line:
            cleaned_lines.append("")
            continue

        # Fix spaces before punctuation
        line = re.sub(r"\s+([,.;:!?])", r"\1", line)

        # Fix spaces around hyphens
        line = re.sub(r"\s*-\s*", "-", line)

        # Fix common PDF word-splitting issues
        line = re.sub(
            r"\bp\s+ractical\b",
            "practical",
            line,
            flags=re.IGNORECASE
        )

        line = re.sub(
            r"\bq\s+uality\b",
            "quality",
            line,
            flags=re.IGNORECASE
        )

        # Fix the duplicated partial phrase in CSP project
        line = re.sub(
            r"\bStudied\s+sustain\s+Studied\s+sustainable\b",
            "Studied sustainable",
            line,
            flags=re.IGNORECASE
        )

        # Remove immediately repeated words
        line = re.sub(
            r"\b(\w+)(\s+\1\b)+",
            r"\1",
            line,
            flags=re.IGNORECASE
        )

        # Remove repeated consecutive phrases
        words = line.split()

        if len(words) >= 4:
            for size in range(min(len(words) // 2, 8), 1, -1):
                first = words[:size]
                second = words[size:size * 2]

                if (
                    len(second) == size
                    and [word.lower() for word in first]
                    == [word.lower() for word in second]
                ):
                    words = first + words[size * 2:]
                    break

        line = " ".join(words)
        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)

    # Remove excessive empty lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
