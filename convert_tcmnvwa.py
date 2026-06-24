import json
import os

def convert_tcmnvwa():
    output_file = "application/rag/knowledge/tcmnvwa_qa.jsonl"
    valid_count = 0
    
    with open(output_file, 'w', encoding='utf-8') as out:
        # Convert TCM-QR.json
        qr_file = "TCMNvwa_tmp/data/finetune/TCM-QR.json"
        if os.path.exists(qr_file):
            print(f"Reading {qr_file}...")
            # It might be an array or JSON-lines. Let's handle both.
            try:
                with open(qr_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                if content.strip().startswith('['):
                    data = json.loads(content)
                else:
                    data = [json.loads(line) for line in content.strip().split('\n') if line.strip()]
                    
                for idx, item in enumerate(data):
                    instruction = item.get("instruction", "").strip()
                    output_text = item.get("output", "").strip()
                    
                    text_parts = []
                    if instruction: text_parts.append(f"Question/Patient: {instruction}")
                    if output_text: text_parts.append(f"TCM Doctor Analysis: {output_text}")
                    
                    text = "\n".join(text_parts).strip()
                    if text:
                        record = {
                            "chunk_id": f"tcmnvwa_qr_{idx}",
                            "text": text,
                            "metadata": {
                                "source": "TCMNvwa_QR",
                                "type": "qa_reasoning"
                            }
                        }
                        out.write(json.dumps(record, ensure_ascii=False) + "\n")
                        valid_count += 1
            except Exception as e:
                print(f"Error parsing TCM-QR.json: {e}")

        # Convert RLAIF.json
        rlaif_file = "TCMNvwa_tmp/data/reward/RLAIF.json"
        if os.path.exists(rlaif_file):
            print(f"Reading {rlaif_file}...")
            try:
                with open(rlaif_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                if content.strip().startswith('['):
                    data = json.loads(content)
                else:
                    data = [json.loads(line) for line in content.strip().split('\n') if line.strip()]
                    
                for idx, item in enumerate(data):
                    question = item.get("question", "").strip()
                    response_chosen = item.get("response_chosen", "").strip()
                    
                    text_parts = []
                    if question: text_parts.append(f"Question/Patient: {question}")
                    if response_chosen: text_parts.append(f"Doctor response: {response_chosen}")
                    
                    text = "\n".join(text_parts).strip()
                    if text:
                        record = {
                            "chunk_id": f"tcmnvwa_rlaif_{idx}",
                            "text": text,
                            "metadata": {
                                "source": "TCMNvwa_RLAIF",
                                "type": "qa_knowledge"
                            }
                        }
                        out.write(json.dumps(record, ensure_ascii=False) + "\n")
                        valid_count += 1
            except Exception as e:
                print(f"Error parsing RLAIF.json: {e}")
                
    print(f"Successfully converted and saved {valid_count} chunks to {output_file}.")

if __name__ == "__main__":
    convert_tcmnvwa()
