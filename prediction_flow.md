# Tongue Diagnosis AI - Prediction Flow

With the integration of the YOLO11m model, the system uses a hybrid AI approach. It leverages a deterministic object detection model (YOLO11m) alongside a generative vision model (LLaVA), allowing the final Chat LLM to construct a highly accurate and standardized Traditional Chinese Medicine (TCM) diagnosis.

Here is the step-by-step prediction flow:

## 1. Image Preprocessing (OpenCV)
When a user uploads a photo of their tongue, `application/net/predict.py` applies initial image corrections to ensure optimal contrast and color consistency regardless of room lighting:
- **Gray World Assumption:** Adjusts RGB balance for color constancy.
- **CLAHE (Contrast Limited Adaptive Histogram Equalization):** Enhances details in the tongue's texture.
- **Mild Denoising (Gaussian Blur):** Smooths out camera artifacts.

## 2. Pathological Feature Detection (YOLO11m)
The enhanced image is passed to your custom-trained YOLO11m model (`best.pt`). YOLO performs two critical functions simultaneously:
1. **Bounding Box Localization:** It finds the exact rectangular coordinates of the tongue in the image.
2. **Deterministic Feature Extraction:** It analyzes the image against the 20 classes it was trained on (e.g., Red tongue, Tooth marks, Yellow coating). Any detected pathological classes are mapped to their strict English TCM definitions.

## 3. Tongue Segmentation (Segment Anything - SAM)
The bounding box coordinates found by YOLO11m are passed to Meta's Segment Anything Model (SAM). SAM cuts out the exact shape of the tongue and removes all background elements (lips, teeth, background room), yielding a perfect crop containing only the tongue tissue.

## 4. Nuanced Feature Analysis (LLaVA Vision AI)
The perfectly cropped tongue image is sent to the local Vision LLM (LLaVA) running via Ollama. 
LLaVA is prompted with a strict JSON schema to provide subjective descriptions across 6 categories:
- Body Color
- Body Shape
- Coating Color
- Coating Texture
- Moisture
- Topography (Tip, Center, Sides, Root)

## 5. Feature Fusion & Report Generation (Chat LLM + RAG)
The backend synthesizes a final structured representation of the tongue. It prepends the hard facts found by YOLO11m at the very top of the report, followed by the nuanced observations from LLaVA. 

This text is sent to the **Chat LLM** (DeepSeek/Claude/Gemini in `application/routes/ollama_used.py`). 

Crucially, the prompt sent to the Chat LLM also includes retrieved medical knowledge from the **RAG Engine**. 
The Chat LLM acts as the master diagnostician, processing the YOLO findings, the LLaVA observations, and the RAG textbook knowledge to output a structured medical diagnosis consisting of:
1. Perception Fusion (Summary of visual findings)
2. Syndrome Differentiation (The specific TCM Pattern)
3. Clinical Medical Interpretation (Western perspective)
4. Potential Disease Predictions
5. Targeted TCM Treatment & Diet Recommendations
6. Lifestyle Follow-ups
