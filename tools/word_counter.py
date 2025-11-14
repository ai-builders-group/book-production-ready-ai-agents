# file: tools/word_counter.py
from langchain_core.tools import tool


@tool
def count_words(text: str) -> int:
    """
    Counts the number of words in a given text.
    This is useful when you need to know the length of a document or a sentence.
    Input should be the text whose words you want to count.
    """
    return len(text.split())
