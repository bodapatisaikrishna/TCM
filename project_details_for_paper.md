# Comprehensive System Architecture and Methodology for Journal Paper: TongueDiagnosis.AI

## 1. Title and Abstract Proposals
**Suggested Titles:**
- *A Multimodal AI Framework for Traditional Chinese Medicine Tongue Diagnosis Integrating Mixture of Experts and Graph-Augmented RAG*
- *TongueDiagnosis.AI: An Interpretable Deep Learning Pipeline for 4-Dimensional TCM Tongue Feature Extraction and LLM-Driven Diagnostic Reasoning*
- *Fusing Deterministic Object Detection with Vision-Language Models for Robust Clinical Reasoning in TCM Tongue Diagnosis*

**Abstract (Draft Outline):**
Traditional Chinese Medicine (TCM) tongue diagnosis relies on the subjective visual assessment of the tongue's body, color, shape, and coating. However, variations in lighting, practitioner experience, and lack of standardized categorization limit its clinical consistency. This paper introduces a highly interpretable, multimodal artificial intelligence framework designed to automate and standardize TCM tongue diagnosis. Our system employs a novel Mixture of Experts (MoE) vision pipeline encompassing pre-processing, YOLOv5-based localization, YOLO11m for pathological structural detection (20-class classification), Segment Anything Model (SAM) for precision background removal, a ResNet50 ensemble with Squeeze-and-Excitation (SE) blocks for probabilistic micro-feature classification, and LLaVA Vision AI for high-level spatial and topographical analysis. To ensure the reliability of the final diagnostic reasoning, we developed an "anchored prompt constraint" mechanism resolving conflicts between deterministic classifiers and generative vision models. Furthermore, the system integrates a Graph-Augmented Retrieval-Augmented Generation (GraphRAG) engine utilizing ChromaDB and NetworkX to ground a Large Language Model (e.g., DeepSeek, Claude, Gemini) in verified TCM clinical rules. The master LLM evaluates the fused visual findings against the retrieved deterministic knowledge to generate a structured 3-part clinical report, encompassing disease prediction in Western terms, targeted TCM/dietary treatments, and lifestyle recommendations. 

---

## 2. Introduction to the Problem
- **Subjectivity in TCM:** Diagnosis heavily depends on the individual practitioner's experience.
- **Environmental Variables:** Different room lighting and camera sensors introduce massive color variability, leading to misdiagnosis (e.g., misclassifying a pale tongue as healthy red due to warm lighting).
- **The "Black Box" Problem in AI Healthcare:** End-to-end deep learning models fail to explain *why* they produced a diagnosis, significantly lowering clinical trust.
- **The LLM Hallucination Problem:** Generative Vision Language Models (VLMs) like LLaVA are excellent at describing spatial relationships but struggle with absolute color constancy and tend to hallucinate precise medical textures.
- **Proposed Solution:** A hybrid pipeline combining deterministic deep learning models (YOLO, ResNet) with generative models (LLaVA, Chat LLMs) constrained by verified medical knowledge graphs (GraphRAG).

---

## 3. The 7-Step Multimodal Feature Extraction Pipeline
The core of the predicting engine (`application/net/predict.py`) executes a 7-step sequential pipeline to extract visual characteristics definitively.

### Step 1: Image Preprocessing for Color Constancy
To normalize variations in different smartphone cameras and lighting conditions, the raw image undergoes OpenCV processing:
- **Gray World Assumption:** Adjusts RGB balance based on the assumption that the average reflectance in a scene is achromatic.
- **Contrast Limited Adaptive Histogram Equalization (CLAHE):** Enhances details and texture boundaries in the LAB color space.
- **Mild Gaussian Denoising:** Smooths out camera grain artifacts without blurring structural tongue borders.

### Step 2: Primary Localization (YOLOv5 Scout)
- A YOLOv5 model trained specifically on tongue localization finds the exact physical bounding box coordinates `[x1, y1, x2, y2]`. 
- If multiple boundaries are detected, the system intelligently selects the one with the highest confidence score, ensuring the subsequent pipeline receives a perfectly framed region of interest.

### Step 3: Deterministic Macro-Pathology Detection (YOLO11m)
- The localized geographical crop is fed into a highly optimized YOLO11m model.
- YOLO11m functions as the "Specialist", trained to detect 20 precise TCM pathological classes (e.g., Red tongue, Tooth marks, Yellow coating, specific organ zone depressions like Spleen/Stomach area depression).
- Outputs bounded pathologies with their exact confidence percentages.

### Step 4: Precision Segmentation (Segment Anything Model - SAM)
- The bounding box from Step 2 is inherently rectangular, capturing unwanted background elements such as teeth and lips, which skew color analysis.
- Meta's Segment Anything Model (SAM) takes the YOLOv5 bounding box prompt and cuts out the precise organic shape of the tongue tissue, generating an image with zero background noise.

### Step 5: Probabilistic Micro-Feature Extraction (ResNet50 Ensemble + SE-Net)
- The segmented tongue is passed into an ensemble of four specialized ResNet50 neural networks augmented with Squeeze-and-Excitation (SENet) attention mechanisms (`application/net/model/resnet.py`).
- Each neural network model classifies a specific dimension:
  1. Tongue Body Color (Pale white, Light red, Red, Deep red, Purple)
  2. Coating Color (White, Yellow, Black)
  3. Coating Thickness (Thin, Thick)
  4. Texture Quality (Putrefaction, Greasy)
- The output includes the dominant predicted class and the full softmax probability distribution, allowing the system to gauge classification certainty.

### Step 6: Nuanced Spatial Analysis (LLaVA VLM via Anchored Prompting)
- To map the topography of the pathologies (e.g., is the yellow coating localized to the Spleen/Stomach center, or the Kidney/Intestines root?), a generative Vision-Language Model (LLaVA) via Ollama is employed.
- **The "Anchored Prompt" Mechanism (Critical innovation):** Rather than letting the VLM guess features, the system injects the deterministic findings from YOLO11m and ResNet50 into the prompt as "Absolute Truths." 
- The VLM is instructed to accept these facts without contradiction, solely focusing its neural attention on describing spatial distributions and mapping them to specific TCM energetic zones (Tip, Center, Sides, Root).
- Robust JSON repair algorithms ensure structural integrity in the VLM's output.

### Step 7: Conflict Resolution Algorithm
- Generative AI and classification AI might disagree. The system utilizes a Weighted Decision Matrix. 
- Deep learning classifiers (ResNet50) hold higher empirical authority (e.g., 70% weight) for color and texture, overriding the VLM.
- The VLM holds higher authority (e.g., 90% weight) for shape and biological topography.
- The outcome is a fused, hierarchal, highly structured "Expert Assessment Report."

---

## 4. Intelligent Diagnostic Reasoning (RAG + Chat LLM)
The system transcends simple feature extraction by generating expert-level medical reports, handled by a unified backend router (`application/routes/ollama_used.py`).

### 4.1 Multi-Provider Abstraction
The system dynamically scales reasoning tasks across different LLM providers through a UnifiedChatter interface:
- **Local Privacy Mode:** Fully local execution via DeepSeek integrated through Ollama.
- **Cloud Scale Mode:** Support for high-tier biological reasoning via Google Gemini API and Anthropic Claude APIs.

### 4.2 Graph-Augmented RAG Engine (GraphRAG)
To prevent the LLM from hallucinating clinical interpretations, the system leverages a dual Retrieval-Augmented Generation approach (`application/rag/engine.py` and `build_graph.py`):
- **Vector Document Indexing:** Clinical manuals and literature (e.g., Shennong Bencao Jing, Chinese Pharmacopoeia) are parsed via section-aware chunking and stored in **ChromaDB**. The semantic search retrieves relevant textual contexts for the query using cosine similarity metrics.
- **TCM Knowledge Graph (GraphRAG):** The system maintains an absolute, mathematically deterministic knowledge graph (using `NetworkX`) comprised of ~140 interconnected core TCM triplets mapping visual traits to physiological syndromes (e.g., `(Red Tongue) -> [INDICATES] -> (Heat Syndrome)`).
- **Multi-Hop Traversal:** The graph traverses nodes from visual indicators -> clinical patterns -> specific herbal treatments, diet therapies, acupressure points, and Western medical correlates.
- **Prompt Injection:** Both the structural Graph logic chains and Vector semantic text chunks are fused and injected into the LLM context.

### 4.3 The "TCM-Prompt" Framework
With the patient's visual features and the grounded RAG medical rules inside its context window, the Chat LLM is strictly constrained via its system prompt to output a linear, 3-part English diagnostic report:
1. **Disease Prediction in Western Terms:** Assessing western-world clinical risks associated with the physiological state without utilizing esoteric TCM terminology.
2. **Targeted TCM Treatment & Diet:** Recommending specific, evidence-backed herbal configurations, formulaic prescriptions, and dietary shifts directly derived from the RAG database.
3. **Lifestyle Recommendations:** Actionable advice on subsequent behaviors and necessary Western medical bloodwork/tests.

*(In the event of network failure or LLM timeouts, the system gracefully degrades to a deterministic offline diagnosis using strict rule-based dictionary lookups inside `application/core/offline_diagnosis.py`).*

---

## 5. Software Engineering Architecture & Backend Design
Constructed for robust production deployment, the backend rests entirely on asynchronous principles:

- **Framework:** `FastAPI` acts as the ASGI foundation handling high-throughput parallel image processing requests.
- **Relational Database Management (RDBMS):** Database abstraction is managed by `SQLAlchemy` mapping models to an `SQLite3` store.
  - Entities tracked include `User` (Authentication), `TongueAnalysis` (Raw image references and deterministic scores), `ChatSession` (Grouping longitudinal chats), `ChatRecord` (Tracking conversational history), and `Feedback` (Capturing clinician corrections on LLM outputs).
- **Security & Authorization:** Role-based access and stateless session tracking are enforced using JWT (JSON Web Tokens) encoded via HMAC-SHA256. (Note: Current system allows seamless 'guest' creation).
- **Frontend Interaction:** The frontend interacts via standard RESTful endpoints (`application/routes/model_api.py`) combined with asynchronous data streaming (`StreamingResponse`, NDJSON formatted `yield` generators) specifically to transmit the LLM token predictions to the user in real-time, drastically reducing perceived latency.

## 6. Frontend Application Strategy
- Built utilizing **Vue.js 3** and served via the blazing-fast **Vite** bundler (`frontend/src/`).
- The application implements intuitive modern designs featuring comprehensive routing between `Home.vue` and the dashboard-centric `Check.vue` UI layouts.
- Dynamic data handling includes real-time file upload parsing (`UploadPicture.vue`) and asynchronous chat token stream rendering (`DiagnosisProcessor.vue` / `Result.vue`), delivering an interactive, app-like clinical experience.

---

## Conclusion Note for Paper
By strictly enforcing deterministic boundaries on generative capabilities (through Guided Vision VLMs and GraphRAG Knowledge Injection), TongueDiagnosis.AI closes the gap between opaque academic deep learning models and practical, interpretable clinical AI assistants. It represents a paradigm shift from pure object classification toward genuine multimodal clinical deduction.
