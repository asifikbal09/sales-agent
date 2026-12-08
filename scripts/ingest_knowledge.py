import asyncio
from cmath import e
import logging
from pathlib import Path

from certifi import where
from sqlalchemy import delete, select
from app.db.session import SessionLocal, engine
from app.integrations.embeddings.dependencies import get_embedding_client
from app.modules.knowledge.models import KnowledgeChunk
from app.modules.catalog.models import Product

POLICIES_FILE = Path(__file__).parent / "data" / "policies.md"


def policy_sections(text: str)-> list[tuple[str, str]]:
    """Split the policy text into sections based on headings."""
    sections = []
    for block in text.split("\n##"):
        title, _, body = block.partition("\n")
        sections.append((title.strip(), body.strip()))
    return sections


def product_text(p:Product)->str:
    specs= ",".join(f"{k.replace('_',' ')}: {v}" for k,v in p.specs.items())
    return f"{p.brand} {p.category.value}, {p.description}. Specs: {specs}"


async def main()-> None:
    embedder = get_embedding_client()
    chunks: list[KnowledgeChunk]=[]

    async with SessionLocal() as session:
        policies = POLICIES_FILE.read_text(encoding="utf-8")
        for title, body in policy_sections(policies):
            vector = await embedder.embed_document(title, body)
            chunks.append(
                KnowledgeChunk(
                    source = "policies",
                    title = title,
                    content = body,
                    embedding = vector
                )
            )

        products = await session.scalars(select(Product).where(Product.is_active==True))
        for p in products:
            text = product_text(p)
            vector = await embedder.embed_document(p.name,text)
            chunks.append(
                KnowledgeChunk(
                    source = "products",
                    title = p.name,
                    content = text,
                    embedding = vector
                )
            )

        await session.execute(delete(KnowledgeChunk))
        session.add_all(chunks)
        await session.commit()

    print(f"stored {len(chunks)} knowledge chunks in the database.")
    await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    asyncio.run(main())