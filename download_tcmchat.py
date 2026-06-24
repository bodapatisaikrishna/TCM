import os
import argparse
from huggingface_hub import snapshot_download

def download_tcmchat_dataset(destination_dir: str):
    """
    Downloads the entire TCMChat-dataset-600k repository from HuggingFace.
    This includes ~2.2GB of Pre-training Textbooks, Medical Cases, 
    and Supervised Fine-Tuning (SFT) data.
    """
    repo_id = "ZJUFanLab/TCMChat-dataset-600k"
    
    print(f"🚀 Initializing download of {repo_id}...")
    print(f"📂 Destination: {destination_dir}")
    print("⏳ This may take several minutes depending on your internet connection (Total Size: ~2.2 GB).")
    
    try:
        # Download the snapshot of the entire repo
        # Note: repo_type="dataset" tells it to look in the datasets repository, not models.
        local_dir = snapshot_download(
            repo_id=repo_id,
            repo_type="dataset",
            local_dir=destination_dir,
            local_dir_use_symlinks=False,  # Download actual files, not symlinks
            resume_download=True          # Allow resuming if interrupted
        )
        print(f"✅ Success! Dataset successfully downloaded to: {local_dir}")
        print("Next Step: Run 'application/rag/ingest_tcmchat.py' to process the textbooks and medical cases into the RAG engine.")
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure you have internet access.")
        print("2. If you get an authentication error, you may need to log in via CLI: 'huggingface-cli login'")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download the TCMChat-600k Dataset")
    parser.add_argument(
        "--dest", 
        type=str, 
        default="./tcmchat_dataset", 
        help="Destination directory for the downloaded dataset"
    )
    args = parser.parse_args()
    
    # Ensure destination directory exists
    os.makedirs(args.dest, exist_ok=True)
    
    download_tcmchat_dataset(args.dest)
