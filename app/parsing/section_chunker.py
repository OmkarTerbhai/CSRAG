from chonkie import MarkdownChef, RecursiveChunker, OverlapRefinery, RecursiveRules, RecursiveLevel;
from app.config.settings import Settings;
from langchain_core.documents import Document;
from app.schemas.pdf import PDFSection;

_WHOLE_SECTION_WORD_COUNT = 800;
_RULES = RecursiveRules(
    levels=[
        RecursiveLevel(delimiters=["\n\n", "\n"]),
        RecursiveLevel(delimiters=[". ", "! ", "?"]),
        RecursiveLevel(whitespace=True),
        RecursiveLevel()
    ]
);

class SectionChunker :

    def __init__(self, *, chunk_size: int, overlap: int) -> None :
        if chunk_size < 1 or overlap < 1 :
            raise ValueError("Chunk Size and Overlap must be greater than 0");

        if overlap >= chunk_size :
            raise ValueError("Overlap must be less than Chunk Size");

        self.chunk_size = chunk_size;
        self.chunk_overlap = overlap;
        self.chef = MarkdownChef(tokenizer="word");
        self.text = RecursiveChunker(
            tokenizer="word",
            chunk_size=chunk_size,
            rules=_RULES
        )
        self.overlap_refinery = OverlapRefinery(
            tokenizer="word",
            context_size=overlap,
            method="prefix",
            merge=False,
            inplace=False
        );

    @classmethod
    def from_settings(cls, settings:Settings) -> "SectionChunker" :
        # static method to create object
        return cls(
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap
        );

    def _document(self, text: str, title: str, source: str) -> Document :
        return Document(
            page_content=text,
            metadata={
                "section_title": title,
                "source": source
            }
        );

    def _collapse_padding(self, text: str) -> str :
        return "\n".join(" ".join(line.split())
                         for line in text.splitlines() if line.strip());

    def _with_title(self, part: str, title: str) -> str :
        prefix = f"Section : {title}";
        if part.startswith(prefix) :
            return part;

        return f"{prefix}\n\n{part}";

    @staticmethod
    def _word_count(text: str) -> int:
        return len(text.split());

    def _split_text(self, text: str) -> list[str]:
        collapsed = self._collapse_padding(text=text);

        if not collapsed :
            return [];
        if self._word_count(collapsed) <= self.chunk_size :
            return [collapsed];

        chunks = self.overlap_refinery.refine(self.text.chunk(collapsed));
        parts:list[str] = [];

        for chunk in chunks :
            piece = chunk.text;
            context = getattr(chunk, "context", None);
            if context :
                piece = f"{context} \t {piece}";

            parts.append(piece.strip());
        return parts;

    def _split(self, content: str) -> list[str] :
        parsed = self.chef.parse(content);
        blocks = [(chunk.start_index, False, chunk.text) for chunk in parsed.chunks];

        blocks.sort(key=lambda block: block[0]);

        parts: list[str] = [];

        for _, _, block in blocks :
            parts.extend(self._split_text(block));

        return parts;

    def _doc_creator(self, content: str, title: str, source: str) -> list[Document]:
        section_context = f"Section: {title} \n\n {content}"
        if self._word_count(section_context) <= _WHOLE_SECTION_WORD_COUNT:
            return [self._document(section_context, title, source)]

        return [
            self._document(self._with_title(part, title), f"{title} (Part {index})", source)
            for index, part in enumerate(self._split(section_context), 1)
        ];

    def chunk_sections(self, sections: list[PDFSection], source: str) -> list[Document]:
        chunks: list[Document] = []
        for section in sections:
            content = section.content.strip()
            if content:
                chunks.extend(self._doc_creator(content, section.title, source))
        return chunks



