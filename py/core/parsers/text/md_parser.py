# type: ignore
from typing import AsyncGenerator

from bs4 import BeautifulSoup

from core.base.parsers.base_parser import AsyncParser
from core.base.providers import (
    CompletionProvider,
    DatabaseProvider,
    IngestionConfig,
)


class MDParser(AsyncParser[str | bytes]):
    """A parser for Markdown data."""

    def __init__(
        self,
        config: IngestionConfig,
        database_provider: DatabaseProvider,
        llm_provider: CompletionProvider,
    ):
        self.database_provider = database_provider
        self.llm_provider = llm_provider
        self.config = config

        import markdown

        self.markdown = markdown

    async def ingest(
        self, data: str | bytes, *args, **kwargs
    ) -> AsyncGenerator[str, None]:
        """Ingest Markdown data and yield text."""
        if isinstance(data, bytes):
            data = data.decode("utf-8")
        html = self.markdown.markdown(data)
        soup = BeautifulSoup(html, "html.parser")
        for image in soup.find_all("img"):
            src = image.get("src")
            alt = image.get("alt")
            if src:
                image_text = (
                    f"[Image: {alt}] ({src})" if alt else f"[Image] ({src})"
                )
                image.replace_with(image_text)
            elif alt:
                image.replace_with(f"[Image: {alt}]")
            else:
                image.decompose()
        yield soup.get_text()
