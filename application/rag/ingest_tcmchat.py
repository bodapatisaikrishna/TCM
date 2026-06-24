import os
import shutil
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("TCMChat-Ingester")

def ingest_tcmchat_data(source_dir: str, dest_dir: str = "application/rag/knowledge"):
    """
    Parses the downloaded TCMChat-600k dataset and securely copies 
    the highest-value clinical textbooks and medical cases into our RAG engine.
    """
    source_path = Path(source_dir)
    dest_path = Path(dest_dir)
    
    if not source_path.exists():
        logger.error(f"❌ Source directory {source_dir} not found. Please run download_tcmchat.py first.")
        return

    # Ensure destination RAG knowledge folder exists
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # 1. High-Value Clinical Textbooks
    books_dir = source_path / "pretrain" / "train" / "books" / "textbook"
    if books_dir.exists():
        logger.info(f"📚 Found {len(list(books_dir.glob('**/*.txt')))} clinical textbooks...")
        for txt_file in books_dir.glob("**/*.txt"):
            try:
                # Give it a unique prefix so it doesn't overwrite existing
                new_name = f"TCMChat_Book_{txt_file.name}"
                shutil.copy2(txt_file, dest_path / new_name)
                logger.debug(f"Copied {txt_file.name}")
            except Exception as e:
                logger.error(f"Failed to copy {txt_file.name}: {e}")
                
    # 2. Historical Medical Cases (Mimics Expert Doctors)
    cases_dir = source_path / "pretrain" / "train" / "books" / "medical_case"
    if cases_dir.exists():
        logger.info(f"🩺 Found {len(list(cases_dir.glob('**/*.txt')))} historical medical cases...")
        for txt_file in cases_dir.glob("**/*.txt"):
            try:
                new_name = f"TCMChat_Case_{txt_file.name}"
                shutil.copy2(txt_file, dest_path / new_name)
                logger.debug(f"Copied {txt_file.name}")
            except Exception as e:
                logger.error(f"Failed to copy {txt_file.name}: {e}")

    # 3. National Standards (Diagnostic Precision)
    standards_dir = source_path / "pretrain" / "train" / "books" / "national_standard"
    if standards_dir.exists():
        logger.info(f"🏛️ Found {len(list(standards_dir.glob('**/*.txt')))} national standard documents...")
        for txt_file in standards_dir.glob("**/*.txt"):
            try:
                new_name = f"TCMChat_Standard_{txt_file.name}"
                shutil.copy2(txt_file, dest_path / new_name)
                logger.debug(f"Copied {txt_file.name}")
            except Exception as e:
                logger.error(f"Failed to copy {txt_file.name}: {e}")

    logger.info("✅ Ingestion Complete!")
    logger.info("Next Step: Ensure the backend is running, then trigger the POST /api/rag/rebuild endpoint (or reload RAGEngine) to embed these massive files into ChromaDB.")

if __name__ == "__main__":
    # Default to the folder created by download_tcmchat.py
    ingest_tcmchat_data("./tcmchat_dataset")
