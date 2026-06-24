import queue
import re
import tempfile
import base64
import json
import time
import requests
import torch
import cv2
from PIL import Image
from io import BytesIO
import numpy as np
import torch.hub
from ultralytics import YOLO
from segment_anything import sam_model_registry, SamPredictor


import pathlib
temp = pathlib.PosixPath
pathlib.WindowsPath = pathlib.PosixPath

# ─────────────────────────────────────────────────────────────────────
# TCM Class Mapping (YOLO11m - The Specialist)
# Maps the 20 TCM pathological classes to English descriptions
# with clinical significance for accurate disease prediction
# ─────────────────────────────────────────────────────────────────────
TMC_CLASSES = {
    0: "Healthy tongue",
    1: "Thin coating",
    2: "Red tongue",
    3: "Purple tongue",
    4: "Fat/Swollen tongue",
    5: "Thin/Shrunken tongue",
    6: "Red prickles/spots",
    7: "Cracked/fissured tongue",
    8: "Tooth marked tongue",
    9: "White coating",
    10: "Yellow coating",
    11: "Black coating",
    12: "Slippery/peeled coating",
    13: "Kidney area depression",
    14: "Kidney area protrusion",
    15: "Liver/Gallbladder area depression",
    16: "Liver/Gallbladder area protrusion",
    17: "Spleen/Stomach area depression",
    18: "Heart/Lung area protrusion",
    19: "Heart/Lung area depression"
}

# Clinical significance for each YOLO11m class — fed to the LLM
TCM_CLINICAL_SIGNIFICANCE = {
    0: "Normal organ function, balanced Qi and Blood",
    1: "Normal or early-stage Qi/Yin Deficiency; mild exterior condition",
    2: "Heat syndrome (Excess Heat or Yin Deficiency) — irritability, thirst, constipation",
    3: "Blood Stasis or severe Cold — poor circulation, sharp pain, cyanosis risk",
    4: "Spleen Qi Deficiency with Dampness — fluid retention, bloating, heavy limbs",
    5: "Qi and Blood Deficiency or Yin Deficiency — fatigue, dryness, emaciation",
    6: "Blood Heat or Toxic Heat — bleeding tendency, skin eruptions, inflammation",
    7: "Yin Deficiency with Fluid Depletion — chronic dryness, night sweats, hot flashes",
    8: "Spleen Qi Deficiency with poor fluid metabolism — loose stools, fatigue after meals",
    9: "Cold syndrome or normal (if thin) — chills, bloating, phlegm-dampness if thick",
    10: "Heat syndrome — infection, inflammation, bad breath, bitter taste, thirst",
    11: "Extreme Heat or severe Cold (critical) — severe dehydration, organ stress",
    12: "Stomach Qi/Yin Deficiency — poor appetite, dry mouth, stomach discomfort",
    13: "Kidney Qi Deficiency — lower back pain, fatigue, urinary issues, aging",
    14: "Kidney Yang Excess or Damp-Heat in lower Jiao — urinary tract inflammation",
    15: "Liver Qi Stagnation / Liver Blood Deficiency — stress, irritability, vision issues",
    16: "Liver Fire Rising / Liver Yang Hyperactivity — headaches, hypertension, anger",
    17: "Spleen/Stomach Qi Deficiency — poor digestion, malabsorption, chronic fatigue",
    18: "Heart Fire / Lung Heat — anxiety, insomnia, cough, respiratory inflammation",
    19: "Heart Qi/Yang Deficiency or Lung Qi Deficiency — shortness of breath, palpitations"
}

# Clinically significant co-occurrence patterns
TCM_COOCCURRENCE_RULES = {
    frozenset([4, 8]): "Strong Spleen Qi Deficiency signal — swollen tongue + tooth marks",
    frozenset([2, 6]): "Heat in Blood level — red tongue + red prickles suggests acute inflammation",
    frozenset([3, 7]): "Chronic Yin Deficiency with Blood Stasis — purple + cracked",
    frozenset([2, 10]): "Damp-Heat syndrome — red tongue + yellow coating suggests infection/inflammation",
    frozenset([9, 4]): "Cold-Dampness pattern — white coating + swollen tongue",
    frozenset([7, 12]): "Stomach Yin Deficiency — cracked + peeled coating suggests chronic gastritis",
    frozenset([5, 7]): "Severe Yin/Fluid Deficiency — thin tongue + cracks",
    frozenset([11, 7]): "Critical Heat damaging Yin — black coating + cracks (urgent)",
    frozenset([10, 1]): "Early-stage Damp-Heat — yellow coating over thin base",
    frozenset([8, 9]): "Spleen Yang Deficiency — tooth marks + white coating (cold-damp)",
}



class TonguePredictor:
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self,
                 yolov5_path='application/net/weights/yolov5.pt',
                 yolo11_path='application/net/weights/yolo11_tmc_tongue.pt',
                 sam_path='application/net/weights/sam_vit_b_01ec64.pth',
                 ollama_url='http://localhost:11434',
                 vision_model='llava'
                 ):
        if self._initialized:
            return
        self.device = torch.device('cpu')

        # ── Expert 1: YOLOv5 Scout (Tongue Localization) ──
        print("📦 Loading YOLOv5 Scout (Tongue Localization)...")
        self.yolov5 = torch.hub.load('ultralytics/yolov5', 'custom',
                                     path=yolov5_path, force_reload=False)

        # ── Expert 2: YOLO11m Specialist (Pathological Feature Detection) ──
        print("📦 Loading YOLO11m Specialist (20-Class TCM Pathology)...")
        self.yolo11 = YOLO(yolo11_path)

        # ── Expert 3: SAM (Precision Segmentation) ──
        print("📦 Loading SAM (Precision Segmentation)...")
        self.sam = sam_model_registry["vit_b"](checkpoint=sam_path)
        # Cache the SamPredictor wrapper — only set_image() needs to be called per request
        self.sam_predictor = SamPredictor(sam_model=self.sam)

        # ── Expert 4: LLaVA Vision AI (Nuanced Analysis) ──
        self.ollama_url = ollama_url
        self.vision_model = vision_model

        self.queue = queue.Queue()
        # Thread-safe dict to store results per record_id
        self._results = {}
        self._results_lock = __import__('threading').Lock()

        TonguePredictor._initialized = True
        print("✅ All 4 Expert Models loaded successfully!")

    # ─────────────────────────────────────────────────────────────────
    # Thread-safe result store
    # ─────────────────────────────────────────────────────────────────
    def store_result(self, record_id, result):
        """Thread-safe storage of prediction results keyed by record_id."""
        with self._results_lock:
            self._results[record_id] = result
            # Also store as _last_result for backward compat
            self._last_result = result

    def get_result(self, record_id):
        """Thread-safe retrieval of prediction results."""
        with self._results_lock:
            return self._results.pop(record_id, None)

    # ─────────────────────────────────────────────────────────────────
    # Helper: Image to Base64
    # ─────────────────────────────────────────────────────────────────
    def _image_to_base64(self, pil_image):
        """Convert a PIL Image to a base64-encoded string for the Ollama API."""
        buffer = BytesIO()
        pil_image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    # ─────────────────────────────────────────────────────────────────
    # Helper: Robust JSON Repair
    # ─────────────────────────────────────────────────────────────────
    @staticmethod
    def _repair_json(text):
        """
        Attempt to repair common LLaVA JSON formatting errors:
        - Missing commas between key-value pairs
        - Trailing commas before closing braces
        - Unescaped quotes inside string values
        """
        # Remove trailing commas before } or ]
        text = re.sub(r',\s*([}\]])', r'\1', text)

        # Attempt to add missing commas between lines like:
        #   "key": "value"
        #   "next_key": ...
        # by inserting a comma after a quoted value followed by a newline then a quote
        text = re.sub(r'"\s*\n(\s*")', r'",\n\1', text)

        # Fix missing commas between } and " (nested dict end followed by a new key)
        text = re.sub(r'}\s*\n(\s*")', r'},\n\1', text)

        return text

    # ─────────────────────────────────────────────────────────────────
    # Expert 4: LLaVA Vision AI — Anchored Prompt Injection
    # ─────────────────────────────────────────────────────────────────
    def _build_anchored_vision_prompt(self, yolo_features):
        """
        Build a LLaVA prompt that is "anchored" by the deterministic facts
        from YOLO11m. This eliminates hallucinations by forcing LLaVA to
        accept the classifier outputs as ground truth and focus on
        comprehensive tongue analysis including color, texture, spatial
        mapping, and topographical distribution.
        """
        anchor_facts = "VERIFIED OBJECTIVE FINDINGS (treat as absolute ground truth):\n"

        # YOLO11m structural pathology findings
        if yolo_features:
            anchor_facts += "\n[YOLO11m Structural Pathology Detection]:\n"
            for feat in yolo_features:
                anchor_facts += f"  - CONFIRMED: {feat}\n"
        else:
            anchor_facts += "\n[YOLO11m]: No specific structural pathologies detected.\n"

        prompt = f"""You are a board-certified Traditional Chinese Medicine (TCM) tongue diagnostician with 20+ years of clinical experience. You are analyzing a cropped, background-removed tongue image processed through a precision segmentation pipeline.

{anchor_facts}

ABSOLUTE RULES:
1. The above classifier findings are from high-precision deep learning models. You MUST accept them as ground truth. Do NOT contradict any confirmed finding.
2. Your role is to provide comprehensive tongue analysis including color classification, texture assessment, spatial mapping, and topographical distribution.
3. Calibrate your confidence: use "clearly visible", "likely", or "subtle/uncertain" qualifiers appropriately.

Analyze this tongue image and return ONLY a valid JSON object. Do NOT include any text outside the JSON. Do NOT wrap in markdown code blocks.

{{
  "body_color": {{
    "overall": "<pale_white | light_red | red | deep_red | purple>",
    "regional_variations": "<describe any color differences between tip, center, sides, root>",
    "description": "<spatial distribution of color — is it uniform or patchy? Any darker or paler zones?>"
  }},
  "body_shape": {{
    "shape": "<normal | swollen | thin | pointed | short>",
    "tooth_marks": "<none | mild_scalloping | moderate_indentations | severe_deep_marks>",
    "cracks": "<none | few_shallow | multiple_deep | central_fissure | geographic_pattern>",
    "prickles": "<none | few_scattered | many_concentrated | tip_only>",
    "sublingual_view": "<if visible: describe any engorgement or distension of sublingual veins>",
    "description": "<describe overall shape features, cross-referencing YOLO detections. Note any asymmetry.>"
  }},
  "coating_color": {{
    "overall": "<white | yellow | gray | black>",
    "zonal_distribution": "<describe where the coating is thickest and its color variation across zones>",
    "description": "<is the coating uniform or does it transition between colors in different areas?>"
  }},
  "coating_texture": {{
    "thickness": "<thin | thick>",
    "texture": "<normal | greasy | sticky | curdy | peeled | mirror_like | geographic>",
    "distribution": "<even | patchy | rootless | center_only | edges_only | stripped>",
    "root_status": "<rooted — coating adheres firmly | rootless — coating appears to float | partially_rooted>",
    "description": "<describe where coating is thickest vs thinnest, any areas of peeling or absence>"
  }},
  "moisture": {{
    "level": "<dry_cracked | dry | slightly_dry | normal | moist | wet_slippery | drooling>",
    "saliva_quality": "<clear | foamy | sticky | absent>",
    "description": "<describe moisture distribution and any visible saliva pooling or dryness patterns>"
  }},
  "sublingual_veins": {{
    "visibility": "<not_visible | normal | mildly_distended | moderately_engorged | severely_engorged>",
    "color": "<normal_bluish | dark_purple | blackish>",
    "description": "<if sublingual area is visible, describe vein engorgement — a key blood stasis indicator in TCM>"
  }},
  "qi_blood_indicators": {{
    "vitality": "<vibrant_and_alive | slightly_dull | pale_and_lifeless | dark_and_stagnant>",
    "spirit": "<tongue appears lively with good muscle tone | tongue appears flaccid or stiff>",
    "description": "<overall impression of the tongue's 'spirit' (Shen) — does it look vital or depleted?>"
  }},
  "topography": {{
    "tip": "<Heart/Lung zone: describe color, coating, and any prickles or redness at the anterior 1/5>",
    "center": "<Spleen/Stomach zone: describe coating thickness, color, and texture at the middle 1/3>",
    "sides": "<Liver/Gallbladder zone: describe color, swelling, tooth marks, or redness at lateral edges>",
    "root": "<Kidney/Bladder/Intestine zone: describe coating, color, and moisture at the posterior 1/3>",
    "description": "<synthesize the above — which organ system shows the most pathological signs? Link specific YOLO detections to their anatomical zones.>"
  }}
}}"""
        return prompt

    def _extract_features_with_vision(self, cropped_tongue_image, prompt):
        """
        Send the cropped tongue image to local LLaVA (Ollama) for
        advanced TCM feature extraction using the anchored prompt.
        Includes robust JSON parsing with repair fallback.
        """
        img_b64 = self._image_to_base64(cropped_tongue_image)

        payload = {
            "model": self.vision_model,
            "prompt": prompt,
            "images": [img_b64],
            "stream": False
        }

        try:
            print("📸 Sending tongue image to LLaVA Vision AI (with anchored prompt)...")
            max_retries = 2
            response = None

            for attempt in range(max_retries + 1):
                try:
                    response = requests.post(
                        f"{self.ollama_url}/api/generate",
                        json={
                            **payload,
                            "options": {"temperature": 0.1}  # Low temp for determinism
                        },
                        timeout=120
                    )
                    response.raise_for_status()
                    break
                except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                    if attempt < max_retries:
                        wait = 2 * (attempt + 1)
                        print(f"   ⚠️ LLaVA attempt {attempt+1} failed, retrying in {wait}s...")
                        time.sleep(wait)
                    else:
                        raise e

            result = response.json()
            raw_text = result.get("response", "")

            # ── Robust JSON extraction ──
            json_text = raw_text

            # Strip markdown code fences
            if "```json" in json_text:
                json_text = json_text.split("```json")[1].split("```")[0]
            elif "```" in json_text:
                parts = json_text.split("```")
                if len(parts) >= 3:
                    json_text = parts[1]

            # Extract the outermost JSON object
            start = json_text.find("{")
            end = json_text.rfind("}") + 1
            if start != -1 and end > start:
                json_text = json_text[start:end]

            # Attempt 1: Parse as-is
            try:
                features = json.loads(json_text)
                print("✅ LLaVA anchored feature extraction successful!")
                return features
            except json.JSONDecodeError:
                pass

            # Attempt 2: Repair common formatting errors and retry
            repaired = self._repair_json(json_text)
            try:
                features = json.loads(repaired)
                print("✅ LLaVA feature extraction successful (after JSON repair).")
                return features
            except json.JSONDecodeError:
                pass

            # Attempt 3: Return raw text as fallback
            print(f"⚠️ LLaVA returned non-parseable JSON. Using raw text fallback.")
            print(f"   Raw response (first 300 chars): {raw_text[:300]}")
            return {"raw_description": raw_text}

        except requests.exceptions.ConnectionError:
            print("❌ LLaVA connection failed. Is Ollama running?")
            return None
        except Exception as e:
            print(f"❌ Vision extraction error: {e}")
            return None

    # ─────────────────────────────────────────────────────────────────
    # Final: 2-Layer Expert Report Formatter
    # ─────────────────────────────────────────────────────────────────
    def _format_features_text(self, llava_features, yolo_features):
        """
        Build the final synthesized report combining all expert outputs
        in a structured, hierarchical format for the Chat LLM.
        Gracefully handles all failure modes (missing layers, raw text).
        """
        sections = []

        # ═══════════════════════════════════════════════════════════
        # Layer 1: YOLO11m Structural Pathology (Deterministic)
        # ═══════════════════════════════════════════════════════════
        sections.append("🎯 **LAYER 1 — Deterministic Structural Pathology (YOLO11m):**")
        if yolo_features:
            for feat in yolo_features:
                sections.append(f"  - ✅ {feat}")
        else:
            sections.append("  - No specific structural pathologies detected.")

        # ═══════════════════════════════════════════════════════════
        # Layer 2: LLaVA Spatial & Topographical Analysis
        # ═══════════════════════════════════════════════════════════
        sections.append("\n🗺️ **LAYER 2 — Comprehensive Tongue Analysis (Vision AI):**")

        if llava_features is None:
            sections.append("  - Vision AI analysis unavailable.")
        elif "raw_description" in llava_features:
            # LLaVA returned unparseable text — still include it
            sections.append("  (Vision AI returned unstructured text — included below)")
            raw = llava_features['raw_description']
            # Strip markdown fences for cleaner output
            raw = re.sub(r'```json?\s*', '', raw)
            raw = raw.replace('```', '')
            for line in raw.strip().split('\n'):
                stripped = line.strip()
                if stripped:
                    sections.append(f"  {stripped}")
        else:
            # ── Structured LLaVA output (normal path) ──

            # Body Color
            bc = llava_features.get("body_color", {})
            sections.append(f"  🔴 Body Color: {bc.get('overall', 'unknown')}")
            if bc.get('description'):
                sections.append(f"      {bc['description']}")

            # Body Shape
            bs = llava_features.get("body_shape", {})
            sections.append(f"  📐 Body Shape: {bs.get('shape', 'unknown')}")
            parts = []
            if bs.get('tooth_marks', 'unknown') != 'unknown':
                parts.append(f"Tooth Marks: {bs['tooth_marks']}")
            if bs.get('cracks', 'unknown') != 'unknown':
                parts.append(f"Cracks: {bs['cracks']}")
            if bs.get('prickles', 'unknown') != 'unknown':
                parts.append(f"Prickles: {bs['prickles']}")
            if parts:
                sections.append(f"      {' | '.join(parts)}")
            if bs.get('description'):
                sections.append(f"      {bs['description']}")

            # Coating Color
            cc = llava_features.get("coating_color", {})
            sections.append(f"  🎨 Coating Color: {cc.get('overall', 'unknown')}")
            if cc.get('description'):
                sections.append(f"      {cc['description']}")

            # Coating Texture
            ct = llava_features.get("coating_texture", {})
            sections.append(f"  🧱 Coating Thickness: {ct.get('thickness', 'unknown')}")
            tex_parts = []
            if ct.get('texture', 'unknown') != 'unknown':
                tex_parts.append(f"Texture: {ct['texture']}")
            if ct.get('distribution', 'unknown') != 'unknown':
                tex_parts.append(f"Distribution: {ct['distribution']}")
            if tex_parts:
                sections.append(f"      {' | '.join(tex_parts)}")
            if ct.get('description'):
                sections.append(f"      {ct['description']}")

            # Moisture
            m = llava_features.get("moisture", {})
            sections.append(f"  💧 Moisture: {m.get('level', 'unknown')}")
            if m.get('saliva_quality') and m.get('saliva_quality') != 'unknown':
                sections.append(f"      Saliva Quality: {m['saliva_quality']}")
            if m.get('description'):
                sections.append(f"      {m['description']}")

            # Sublingual Veins (blood stasis indicator)
            sv = llava_features.get("sublingual_veins", {})
            if sv and sv.get('visibility', 'not_visible') != 'not_visible':
                sections.append(f"  🩸 Sublingual Veins: {sv.get('visibility', 'not assessed')}")
                if sv.get('color') and sv.get('color') != 'unknown':
                    sections.append(f"      Color: {sv['color']}")
                if sv.get('description'):
                    sections.append(f"      {sv['description']}")

            # Qi & Blood Indicators (vitality assessment)
            qb = llava_features.get("qi_blood_indicators", {})
            if qb:
                sections.append(f"  ⚡ Qi/Blood Vitality: {qb.get('vitality', 'unknown')}")
                if qb.get('spirit') and qb.get('spirit') != 'unknown':
                    sections.append(f"      Spirit (Shen): {qb['spirit']}")
                if qb.get('description'):
                    sections.append(f"      {qb['description']}")

            # Topography (spatial organ zone mapping)
            t = llava_features.get("topography", {})
            sections.append("  🗺️ Topographical Mapping:")
            sections.append(f"      Tip (Heart/Lungs): {t.get('tip', 'N/A')}")
            sections.append(f"      Center (Spleen/Stomach): {t.get('center', 'N/A')}")
            sections.append(f"      Sides (Liver/Gallbladder): {t.get('sides', 'N/A')}")
            sections.append(f"      Root (Kidney/Bladder/Intestines): {t.get('root', 'N/A')}")
            if t.get('description'):
                sections.append(f"      Summary: {t['description']}")

        return "\n".join(sections)

    # ─────────────────────────────────────────────────────────────────
    # Master Prediction Pipeline (Steps 1-7)
    # ─────────────────────────────────────────────────────────────────
    def __predict(self, img_file, record_id, fun):

        # ════════════════════════════════════════════════════════════
        # STEP 1: Image Preprocessing (OpenCV) — OPTIMIZED
        # Adaptive white balance, CLAHE, bilateral denoising,
        # unsharp masking for fine texture preservation
        # ════════════════════════════════════════════════════════════
        print("🖼️ Step 1: Image Preprocessing...")
        predict_img_pil = Image.open(img_file).convert('RGB')

        # Normalize image to consistent working resolution
        MAX_DIM = 1024
        w, h = predict_img_pil.size
        if max(w, h) > MAX_DIM:
            scale = MAX_DIM / max(w, h)
            predict_img_pil = predict_img_pil.resize(
                (int(w * scale), int(h * scale)), Image.LANCZOS)
            print(f"   📐 Resized from {w}x{h} → {predict_img_pil.size[0]}x{predict_img_pil.size[1]}")

        img_np = np.array(predict_img_pil)
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        # Adaptive Gray World White Balance
        # Only apply if image has significant color imbalance
        b, g, r = cv2.split(img_bgr)
        b_avg, g_avg, r_avg = np.mean(b), np.mean(g), np.mean(r)
        K = (b_avg + g_avg + r_avg) / 3
        # Check if color channels are imbalanced (>15% deviation from mean)
        max_dev = max(abs(b_avg - K), abs(g_avg - K), abs(r_avg - K))
        if max_dev / max(K, 1e-6) > 0.15:
            b = cv2.multiply(b, K / max(b_avg, 1e-6))
            g = cv2.multiply(g, K / max(g_avg, 1e-6))
            r = cv2.multiply(r, K / max(r_avg, 1e-6))
            img_bgr = np.clip(cv2.merge([b, g, r]), 0, 255).astype(np.uint8)
            print("   🎨 Applied white balance correction (imbalance detected)")
        else:
            print("   🎨 White balance OK — skipping correction")

        # CLAHE (Contrast Limited Adaptive Histogram Equalization)
        img_lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
        l, a, b_channel = cv2.split(img_lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_clahe = clahe.apply(l)
        img_bgr = cv2.cvtColor(cv2.merge([l_clahe, a, b_channel]), cv2.COLOR_LAB2BGR)

        # Bilateral Filter (edge-preserving denoising — better than Gaussian
        # for preserving crack and tooth-mark edges)
        img_denoised = cv2.bilateralFilter(img_bgr, d=7, sigmaColor=50, sigmaSpace=50)

        # Unsharp Masking (enhance fine textures for coating analysis)
        gaussian = cv2.GaussianBlur(img_denoised, (0, 0), sigmaX=2.0)
        img_sharpened = cv2.addWeighted(img_denoised, 1.3, gaussian, -0.3, 0)

        img_rgb_final = cv2.cvtColor(img_sharpened, cv2.COLOR_BGR2RGB)
        predict_img = Image.fromarray(img_rgb_final)
        print("   ✅ Preprocessing complete (CLAHE + bilateral filter + unsharp mask)")

        # ════════════════════════════════════════════════════════════
        # STEP 2: Primary Localization (YOLOv5 - The Scout) — OPTIMIZED
        # Added: confidence threshold, bbox padding, aspect ratio check
        # ════════════════════════════════════════════════════════════
        self.yolov5.eval()
        print("🔍 Step 2: YOLOv5 Scout — Locating tongue bounding box...")
        with torch.no_grad():
            v5_pred = self.yolov5(predict_img)

        if len(v5_pred.xyxy[0]) < 1:
            fun(event_id=record_id,
                tongue_color=None, coating_color=None,
                tongue_thickness=None, rot_greasy=None, code=201)
            print("❌ YOLOv5 Scout: No tongue detected in image.")
            return None

        # Filter by minimum confidence threshold
        MIN_CONF = 0.25
        valid_detections = v5_pred.xyxy[0][v5_pred.xyxy[0][:, 4] >= MIN_CONF]
        if len(valid_detections) < 1:
            fun(event_id=record_id,
                tongue_color=None, coating_color=None,
                tongue_thickness=None, rot_greasy=None, code=201)
            print(f"❌ YOLOv5 Scout: No detections above {MIN_CONF} confidence.")
            return None

        # Pick the highest confidence detection
        if len(valid_detections) > 1:
            best_idx = torch.argmax(valid_detections[:, 4]).item()
            print(f"   ⚠️ {len(valid_detections)} detections (conf≥{MIN_CONF}), using best (idx={best_idx})")
        else:
            best_idx = 0

        x1, y1, x2, y2 = (
            valid_detections[best_idx, 0].item(),
            valid_detections[best_idx, 1].item(),
            valid_detections[best_idx, 2].item(),
            valid_detections[best_idx, 3].item()
        )
        det_conf = valid_detections[best_idx, 4].item()

        # Aspect ratio validation (tongues are roughly 1:1 to 1:2)
        box_w, box_h = x2 - x1, y2 - y1
        aspect = max(box_w, box_h) / max(min(box_w, box_h), 1)
        if aspect > 4.0:
            print(f"   ⚠️ Unusual aspect ratio ({aspect:.1f}:1) — detection may be unreliable")

        # Add 10% padding to capture tongue edges (tooth marks, sublingual)
        img_w, img_h = predict_img.size
        pad_x = (x2 - x1) * 0.10
        pad_y = (y2 - y1) * 0.10
        x1 = max(0, x1 - pad_x)
        y1 = max(0, y1 - pad_y)
        x2 = min(img_w, x2 + pad_x)
        y2 = min(img_h, y2 + pad_y)

        print(f"   ✅ Tongue located at [{x1:.0f}, {y1:.0f}, {x2:.0f}, {y2:.0f}] "
              f"(conf={det_conf:.2f}, padded 10%)")

        # ════════════════════════════════════════════════════════════
        # STEP 3: Precision Segmentation (SAM) — OPTIMIZED
        # Added: multi-mask scoring, morphological closing,
        # edge smoothing, consistent resize
        # ════════════════════════════════════════════════════════════
        print("✂️ Step 3: SAM — Precision tongue segmentation...")
        with torch.no_grad():
            # Reuse the cached SamPredictor — only set the new image
            self.sam_predictor.set_image(np.array(predict_img))

            # Request multiple masks and pick the one with highest IoU score
            masks, iou_scores, _ = self.sam_predictor.predict(
                box=np.array([x1, y1, x2, y2]),
                multimask_output=True
            )
            original_img = np.array(predict_img)

            # Select best mask by predicted IoU score
            best_mask_idx = int(np.argmax(iou_scores))
            best_mask = masks[best_mask_idx]
            best_iou = float(iou_scores[best_mask_idx])
            print(f"   📊 Selected mask {best_mask_idx + 1}/{len(masks)} "
                  f"(IoU score={best_iou:.3f})")

            # Morphological closing to fill small holes in the mask
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            mask_uint8 = best_mask.astype(np.uint8) * 255
            mask_closed = cv2.morphologyEx(mask_uint8, cv2.MORPH_CLOSE, kernel)

            # Edge smoothing via Gaussian blur on mask boundary
            mask_smooth = cv2.GaussianBlur(mask_closed, (5, 5), 0)
            mask_final = (mask_smooth > 127).astype(np.uint8)

            # Apply mask to remove background
            mask_3ch = np.stack([mask_final] * 3, axis=-1)
            pred_mask = original_img * mask_3ch
            cropped_tongue = Image.fromarray(pred_mask.astype(np.uint8)).crop(
                (int(x1), int(y1), int(x2), int(y2))).convert("RGB")


        print("   ✅ Tongue segmented (morphological closing + edge smoothing)")

        # ════════════════════════════════════════════════════════════
        # STEP 4: Macro-Pathology Detection (YOLO11m) — OPTIMIZED
        # Added: confidence threshold, multi-scale inference,
        # co-occurrence rules, clinical significance mapping
        # ════════════════════════════════════════════════════════════
        print("🔬 Step 4: YOLO11m Specialist — Detecting pathological features on segmented tongue...")

        YOLO_CONF_THRESHOLD = 0.20
        yolo_confidences = {}  # class_id -> max_confidence

        # Multi-scale inference on the segmented, background-free tongue
        for scale_size in [640, 448]:
            tongue_resized = cropped_tongue.resize(
                (scale_size, scale_size), Image.LANCZOS)
            v11_pred = self.yolo11(tongue_resized, verbose=False)[0]

            if len(v11_pred.boxes) > 0:
                for box in v11_pred.boxes:
                    cls_id = int(box.cls.cpu().item())
                    conf = float(box.conf.cpu().item())
                    if conf < YOLO_CONF_THRESHOLD:
                        continue
                    # Keep highest confidence per class across scales
                    if cls_id not in yolo_confidences or conf > yolo_confidences[cls_id]:
                        yolo_confidences[cls_id] = conf

        # Build detected features list with clinical significance
        detected_tcm_features = []
        detected_class_ids = set()
        if yolo_confidences:
            for cls_id, conf in sorted(
                yolo_confidences.items(), key=lambda x: -x[1]
            ):
                cls_name = TMC_CLASSES.get(cls_id, f"Unknown({cls_id})")
                clinical = TCM_CLINICAL_SIGNIFICANCE.get(cls_id, "")
                detected_tcm_features.append(
                    f"{cls_name} [{conf*100:.1f}%] — {clinical}"
                )
                detected_class_ids.add(cls_id)

            print(f"   ✅ Detected {len(detected_tcm_features)} pathologies (conf≥{YOLO_CONF_THRESHOLD}):")
            for feat in detected_tcm_features:
                print(f"       - {feat}")
        else:
            print("   ⚠️ No pathological features detected above threshold.")

        # Clinical co-occurrence analysis
        cooccurrence_notes = []
        for pattern_set, significance in TCM_COOCCURRENCE_RULES.items():
            if pattern_set.issubset(detected_class_ids):
                cooccurrence_notes.append(f"⚡ CO-OCCURRENCE: {significance}")
                print(f"   🔗 {significance}")

        # ════════════════════════════════════════════════════════════
        # STEP 5: Nuanced Feature Analysis (LLaVA) — OPTIMIZED
        # Added: temperature=0.1, retry logic
        # ════════════════════════════════════════════════════════════
        print("🧠 Step 5: LLaVA Vision AI — Anchored spatial analysis...")
        anchored_prompt = self._build_anchored_vision_prompt(
            detected_tcm_features)
        llava_features = self._extract_features_with_vision(
            cropped_tongue, anchored_prompt)

        # ════════════════════════════════════════════════════════════
        # STEP 6: Synthesis — Build Final Expert Report — OPTIMIZED
        # Added: co-occurrence notes, confidence score,
        # TCM pattern suggestions
        # ════════════════════════════════════════════════════════════
        print("📊 Step 6: Synthesizing enhanced expert report...")
        features_text = self._format_features_text(
            llava_features, detected_tcm_features)

        # ── Calculate Overall Diagnostic Confidence ──
        confidence_scores = []
        if yolo_confidences:
            confidence_scores.extend(yolo_confidences.values())

        overall_confidence = (
            sum(confidence_scores) / len(confidence_scores) * 100
        ) if confidence_scores else 0

        # ── Build TCM Pattern Suggestions from LLaVA features ──
        pattern_suggestions = []
        if llava_features and isinstance(llava_features, dict) and "raw_description" not in llava_features:
            bc_label = llava_features.get("body_color", {}).get("overall", "").lower()
            cc_label = llava_features.get("coating_color", {}).get("overall", "").lower()
            th_label = llava_features.get("coating_texture", {}).get("thickness", "").lower()

            # Evidence-based TCM pattern matching
            if 'pale' in bc_label and 'white' in cc_label:
                pattern_suggestions.append(
                    "Yang Deficiency / Cold-Dampness (pale body + white coating)")
            if 'red' in bc_label and 'yellow' in cc_label:
                pattern_suggestions.append(
                    "Damp-Heat Syndrome (red body + yellow coating)")
            if 'deep' in bc_label and 'red' in bc_label:
                pattern_suggestions.append(
                    "Yin Deficiency with Empty Fire (deep red body)")
            if 'purple' in bc_label:
                pattern_suggestions.append(
                    "Blood Stasis (purple body — investigate circulation)")
            if 'thick' in th_label and 'yellow' in cc_label:
                pattern_suggestions.append(
                    "Excess Damp-Heat / Food Stagnation (thick yellow coating)")
            if 'thick' in th_label and 'white' in cc_label:
                pattern_suggestions.append(
                    "Cold-Dampness / Phlegm Retention (thick white coating)")

        # ── Append enrichment to features_text ──
        enrichment = []

        if cooccurrence_notes:
            enrichment.append("\n🔗 **LAYER 3 — Clinical Co-occurrence Analysis:**")
            for note in cooccurrence_notes:
                enrichment.append(f"  - {note}")

        if pattern_suggestions:
            enrichment.append("\n🎯 **LAYER 4 — Pre-computed TCM Pattern Suggestions:**")
            for ps in pattern_suggestions:
                enrichment.append(f"  - 🧩 {ps}")

        enrichment.append(f"\n📊 **Overall Diagnostic Confidence: {overall_confidence:.0f}%**")

        features_text += "\n" + "\n".join(enrichment)

        print("✅ Full MoE Tongue Analysis Complete!")
        print(f"{'='*60}")
        print(features_text)
        print(f"{'='*60}")

        # Store default values for backward DB compatibility
        fun(event_id=record_id,
            tongue_color=0, coating_color=0,
            tongue_thickness=0, rot_greasy=0, code=1)

        predict_result = {
            "code": 0,
            "features_text": features_text,
            "features_json": llava_features,
            "yolo_features": detected_tcm_features,
            "cooccurrence_notes": cooccurrence_notes,
            "pattern_suggestions": pattern_suggestions,
            "overall_confidence": overall_confidence
        }
        return predict_result

    def predict(self, img, record_id, fun):
        try:
            img.seek(0)
            tmpfile = tempfile.SpooledTemporaryFile()
            content = img.read()
            tmpfile.write(content)
            self.queue.put((tmpfile, record_id, fun))
            img.seek(0)
            return {"code": 0}
        except Exception as e:
            return {"code": 3}

    def main(self):
        while True:
            # queue.get() blocks efficiently — no CPU spinning when idle
            img, record_id, fun = self.queue.get()
            try:
                result = self.__predict(img, record_id, fun)
                if result and result.get("features_text"):
                    self.store_result(record_id, result)
            except Exception as e:
                import traceback
                print(f"❌ Prediction pipeline error: {e}")
                traceback.print_exc()
                fun(event_id=record_id,
                    tongue_color=None, coating_color=None,
                    tongue_thickness=None, rot_greasy=None,
                    code=203)
            finally:
                img.close()
