import json
import os

def convert_tcmbench_json():
    input_file = "TCMBench_tmp/HumanTrue.json"
    output_file = "application/rag/knowledge/tcmbench_qa.jsonl"
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading {input_file}: {e}")
        return
        
    examples = data.get("example", [])
    print(f"Loaded {len(examples)} Q&A pairs from TCMBench.")
    
    valid_count = 0
    with open(output_file, 'w', encoding='utf-8') as out:
        for item in examples:
            query = item.get("query", "").strip()
            qwa = item.get("QWA", "").strip()
            analysis = item.get("analysis", "").strip()
            category = item.get("KN", "General TCM")
            
            # Combine the question-with-answer and the detailed analysis as a solid knowledge chunk
            text_parts = []
            if qwa:
                text_parts.append(f"Fact: {qwa}")
            elif query:
                text_parts.append(f"Question: {query}")
                
            if analysis:
                text_parts.append(f"Analysis: {analysis}")
                
            text = "\n".join(text_parts).strip()
            if not text:
                continue
                
            record = {
                "chunk_id": f"tcmbench_{item.get('index', valid_count)}",
                "text": text,
                "metadata": {
                    "source": "TCMBench_HumanTrue",
                    "type": "qa_reasoning",
                    "category": category
                }
            }
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            valid_count += 1
            
    print(f"Successfully converted and saved {valid_count} chunks to {output_file}.")

if __name__ == "__main__":
    convert_tcmbench_json()
