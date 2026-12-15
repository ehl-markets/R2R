from unittest.mock import MagicMock

import pytest

from core.parsers.text.md_parser import MDParser


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "image_markup",
    [
        "![diagram](https://example.com/diagram.png)",
        '<img alt="diagram" src="https://example.com/diagram.png">',
    ],
)
async def test_ingest_preserves_image_alt_text_and_source(image_markup):
    parser = MDParser(
        config=MagicMock(),
        database_provider=MagicMock(),
        llm_provider=MagicMock(),
    )

    chunks = [
        chunk async for chunk in parser.ingest(f"Before {image_markup} after")
    ]

    assert chunks == [
        "Before [Image: diagram] (https://example.com/diagram.png) after"
    ]


@pytest.mark.asyncio
async def test_ingest_preserves_image_source_without_alt_text():
    parser = MDParser(
        config=MagicMock(),
        database_provider=MagicMock(),
        llm_provider=MagicMock(),
    )

    chunks = [
        chunk
        async for chunk in parser.ingest(
            '<img src="https://example.com/diagram.png">'
        )
    ]

    assert chunks == ["[Image] (https://example.com/diagram.png)"]
