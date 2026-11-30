import logging
import re

logger = logging.getLogger(__name__)


def parse_krillion_text(raw_text: str) -> dict:
    """
    Parses the raw Krillion share text to extract the game number, score, and positional emojis.

    Expected format:
    Krillion #113 🦐
    365

    🫧🦑🐟🦑🦑🏮🦑
    """
    if not raw_text:
        logger.warning("Attempted to parse empty Krillion raw_text")
        raise ValueError("No raw text provided.")

    logger.debug("Parsing Krillion raw text (length=%d)", len(raw_text))

    # 1. Extract Game Number
    # Looks for '#' followed by digits
    game_match = re.search(r'#(\d+)', raw_text)
    if not game_match:
        logger.warning("Krillion parse failed: missing game number in raw_text=%r", raw_text)
        raise ValueError("Could not find Krillion game number in text.")
    game_number = int(game_match.group(1))

    # 2. Extract any extra statuses
    # Looks for '⟲' to indicate a "Redive"
    redive = bool(re.search(r'⟲', raw_text))

    # Looks for '⟲' to indicate a "Redive"
    endless = bool(re.search(r'∞', raw_text))

    # 3. Extract Score
    # Looks for a standalone number on its own line (usually line 2)
    score_match = re.search(r'\n(\d+)\n', raw_text)
    if not score_match:
        logger.warning("Krillion parse failed for game #%d: missing score", game_number)
        raise ValueError("Could not find score in text.")
    score = int(score_match.group(1))

    # 4. Extract Emojis
    # Cleans empty lines and grabs the final line which contains the dive sequence
    lines = [line.strip() for line in raw_text.strip().split('\n') if line.strip()]
    if len(lines) < 3:
        logger.warning(
            "Krillion parse failed for game #%d: insufficient non-empty lines (%d)",
            game_number,
            len(lines),
        )
        raise ValueError("Raw text does not contain enough lines for a valid dive sequence.")

    emoji_string = lines[-1]
    # Convert string to list of characters to map positions 1 through 7
    emojis = list(emoji_string)

    if len(emojis) != 7:
        logger.warning(
            "Krillion parse failed for game #%d: expected 7 emojis, got %d (%r)",
            game_number,
            len(emojis),
            emoji_string,
        )
        raise ValueError(f"Expected exactly 7 emojis in the dive sequence, found {len(emojis)}.")

    
    # 5. Return structured dictionary
    parsed = {
        "game": game_number,
        "score": score,
        "redive": redive,
        "endless": endless,
        "positions": {
            "1": emojis[0],
            "2": emojis[1],
            "3": emojis[2],
            "4": emojis[3],
            "5": emojis[4],
            "6": emojis[5],
            "7": emojis[6],
        },
    }
    logger.debug(
        "Parsed Krillion #%d: score=%d, redive=%s, endless=%s, positions=%s",
        game_number,
        score,
        redive,
        endless,
        emojis,
    )
    return parsed


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    print(parse_krillion_text("""Krillion ⟲ #1 🦐
360

🫧🦑🐟🏮🐟🦑🏮"""))