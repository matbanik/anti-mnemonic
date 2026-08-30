from __future__ import annotations

from antimnemonic.kenlm_train import strip_project_gutenberg, tokenize_prose


def test_strip_project_gutenberg_keeps_book_body() -> None:
    raw = (
        "header junk\n"
        "*** START OF THE PROJECT GUTENBERG EBOOK THE TIME MACHINE ***\n"
        "The Time Traveller smiled.\n"
        "*** END OF THE PROJECT GUTENBERG EBOOK THE TIME MACHINE ***\n"
        "footer junk\n"
    )
    body = strip_project_gutenberg(raw)
    assert "Time Traveller" in body
    assert "header junk" not in body
    assert "footer junk" not in body


def test_tokenize_prose_is_space_separated_uppercase_chars() -> None:
    text = "The time-machine (1895) ran."
    tokenized = tokenize_prose(text)
    assert "T H E" in tokenized
    assert "T I M E M A C H I N E" in tokenized
    assert "1 8 9 5" in tokenized
    assert "(" not in tokenized
    assert tokenized == tokenized.upper()
