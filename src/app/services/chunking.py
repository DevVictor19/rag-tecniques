from io import BytesIO

from fastapi import UploadFile
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader


class ChunkingService:
    __splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=200, add_start_index=True
    )

    async def with_recursive_char_text_split(self, file: UploadFile) -> list[Document]:
        content = await file.read()
        reader = PdfReader(BytesIO(content))
        documents = []

        for page_number, page in enumerate(reader.pages):
            text = page.extract_text() or ""

            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={"source": file.filename, "page": page_number + 1},
                    )
                )

        return self.__splitter.split_documents(documents)


chunking = ChunkingService()
