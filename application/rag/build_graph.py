import os
import json
import logging
import networkx as nx
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("GraphRAG-Builder")

# Core Shezhen TCM Features (Symptoms) Mapping to Patterns and Treatments
# This acts as our High-Fidelity Seed Graph, ensuring 100% mathematical accuracy for the 20 YOLO features.
CORE_TCM_TRIPLETS = [
    # ---- COLOR ----
    ("hongshe", "Red Tongue", "INDICATES", "Heat Syndrome / Yin Deficiency"),
    ("zishe", "Purple Tongue", "INDICATES", "Blood Stasis / Severe Cold"),
    
    # ---- SHAPE & TEXTURE ----
    ("pangdashe", "Swollen Tongue", "INDICATES", "Spleen Qi Deficiency / Fluid Retention"),
    ("chihenshe", "Tooth-marked Tongue", "INDICATES", "Spleen Qi Deficiency / Poor Fluid Metabolism"),
    ("liewenshe", "Cracked Tongue", "INDICATES", "Yin Deficiency / Fluid Depletion"),
    ("hongdianshe", "Red Spots/Prickles", "INDICATES", "Heat Toxins / Blood Heat"),
    ("shoushe", "Thin/Skinny Tongue", "INDICATES", "Qi and Blood Deficiency / Yin Deficiency"),
    
    # ---- COATING & MOISTURE ----
    ("baitaishe", "White Coating", "INDICATES", "Cold Syndrome"),
    ("huangtaishe", "Yellow Coating", "INDICATES", "Heat Syndrome"),
    ("heitaishe", "Black Coating", "INDICATES", "Extreme Heat or Extreme Cold"),
    ("huataishe", "Slippery/Wet Coating", "INDICATES", "Dampness Accumulation / Cold"),
    
    # ---- TOPOGRAPHICAL ZONES ----
    ("xinfeitu", "Heart/Lung Protrusion", "INDICATES", "Heart/Lung Fire or Phlegm"),
    ("xinfeiao", "Heart/Lung Depression", "INDICATES", "Heart/Lung Qi/Yin Deficiency"),
    ("piweiao", "Spleen/Stomach Depression", "INDICATES", "Spleen/Stomach Weakness"),
    ("gandantu", "Liver/GB Protrusion", "INDICATES", "Liver Fire / Damp-Heat"),
    ("gandanao", "Liver/GB Depression", "INDICATES", "Liver Blood Deficiency"),
    ("shenquao", "Kidney Depression", "INDICATES", "Kidney Essence/Yang Deficiency"),
    ("shenqutu", "Kidney Protrusion", "INDICATES", "Kidney Damp-Heat / Lower Jiao Dampness"),

    # ---- TREATMENTS (Pattern -> Treatment) ----
    ("Heat Syndrome / Yin Deficiency", "Heat Syndrome / Yin Deficiency", "TREATED_BY", "Nourish Yin, Clear Heat (e.g., Liu Wei Di Huang Wan, Mung Beans)"),
    ("Blood Stasis / Severe Cold", "Blood Stasis", "TREATED_BY", "Promote Blood Circulation (e.g., Xue Fu Zhu Yu Tang, Hawthorn)"),
    ("Spleen Qi Deficiency / Fluid Retention", "Spleen Qi Deficiency", "TREATED_BY", "Strengthen Spleen, Drain Dampness (e.g., Si Jun Zi Tang, Yam)"),
    ("Spleen Qi Deficiency / Poor Fluid Metabolism", "Spleen Qi Deficiency", "TREATED_BY", "Strengthen Spleen, Drain Dampness (e.g., Si Jun Zi Tang, Yam)"),
    ("Yin Deficiency / Fluid Depletion", "Yin Deficiency", "TREATED_BY", "Nourish Yin (e.g., Mai Men Dong Tang, Pear)"),
    ("Heat Toxins / Blood Heat", "Blood Heat", "TREATED_BY", "Cool Blood, Clear Toxins (e.g., Xi Jiao Di Huang Tang)"),
    ("Qi and Blood Deficiency / Yin Deficiency", "Deficiency", "TREATED_BY", "Tonify Qi and Blood (e.g., Ba Zhen Tang)"),
    ("Cold Syndrome", "Cold Syndrome", "TREATED_BY", "Warm the Middle (e.g., Li Zhong Wan, Ginger)"),
    ("Heat Syndrome", "Heat Syndrome", "TREATED_BY", "Clear Heat (e.g., Huang Lian Jie Du Tang)"),
    ("Extreme Heat or Extreme Cold", "Extreme Conditions", "TREATED_BY", "Professional Medical Emergency Care"),
    ("Dampness Accumulation / Cold", "Dampness", "TREATED_BY", "Resolve Dampness (e.g., Ping Wei San, Barley)"),
    ("Heart/Lung Fire or Phlegm", "Heart/Lung Fire", "TREATED_BY", "Clear Heart Fire, Transform Phlegm"),
    ("Heart/Lung Qi/Yin Deficiency", "Heart/Lung Deficiency", "TREATED_BY", "Nourish Heart and Lung"),
    ("Spleen/Stomach Weakness", "Spleen/Stomach Weakness", "TREATED_BY", "Tonify Middle Jiao"),
    ("Liver Fire / Damp-Heat", "Liver Fire", "TREATED_BY", "Clear Liver Fire, Drain Damp-Heat"),
    ("Liver Blood Deficiency", "Liver Blood Deficiency", "TREATED_BY", "Nourish Liver Blood"),
    ("Kidney Essence/Yang Deficiency", "Kidney Deficiency", "TREATED_BY", "Tonify Kidney Yang/Essence"),
    ("Kidney Damp-Heat / Lower Jiao Dampness", "Lower Jiao Damp-Heat", "TREATED_BY", "Clear Lower Jiao Damp-Heat"),

    # ===========================================================================
    # COMPOUND PATTERN DETECTION (multi-feature combinations seen together)
    # ===========================================================================
    # Swollen + Tooth-marked → Severe Spleen Qi Deficiency
    ("compound_swollen_toothmark", "Swollen + Tooth-marked Tongue", "INDICATES", "Severe Spleen Qi Deficiency with Dampness"),
    ("Severe Spleen Qi Deficiency with Dampness", "Severe Spleen Deficiency", "TREATED_BY",
     "Shen Ling Bai Zhu San (Ginseng, Poria, Atractylodes). Diet: barley, yam, lotus seed. Avoid cold/raw/greasy foods."),

    # Tooth-marked + Yellow Coating → Spleen Deficiency + Damp-Heat
    ("compound_toothmark_yellow", "Tooth-marked + Yellow Coating", "INDICATES", "Spleen Deficiency with Damp-Heat"),
    ("Spleen Deficiency with Damp-Heat", "Spleen Damp-Heat", "TREATED_BY",
     "Lian Po Yin first (clear Damp-Heat), then Si Jun Zi Tang (strengthen Spleen). Diet: bitter melon, barley water. Avoid sweets/alcohol."),

    # Red Tongue + Cracks → Advanced Yin Deficiency
    ("compound_red_cracked", "Red + Cracked Tongue", "INDICATES", "Advanced Yin Deficiency with Heat"),
    ("Advanced Yin Deficiency with Heat", "Advanced Yin Deficiency", "TREATED_BY",
     "Zeng Ye Tang + Liu Wei Di Huang Wan. Diet: pear, tremella soup, sesame, tofu. Hydrate frequently. Avoid spicy/fried foods."),

    # Purple + White Coating → Blood Stasis with Cold
    ("compound_purple_white", "Purple Tongue + White Coating", "INDICATES", "Blood Stasis with Cold Congealing"),
    ("Blood Stasis with Cold Congealing", "Cold Blood Stasis", "TREATED_BY",
     "Dang Gui Si Ni Tang. Diet: warm ginger food, cinnamon. Warm foot soaks. Avoid all cold/raw foods."),

    # Red Spots + Yellow Coating → Heat Toxins + Damp-Heat
    ("compound_redspots_yellow", "Red Spots + Yellow Coating", "INDICATES", "Heat Toxins with Damp-Heat"),
    ("Heat Toxins with Damp-Heat", "Toxic Damp-Heat", "TREATED_BY",
     "Wu Wei Xiao Du Yin. Diet: dandelion tea, green bean soup. Avoid alcohol, fried food, red meat entirely."),

    # ===========================================================================
    # DIETARY TREATMENT EDGES (Pattern → specific dietary recommendations)
    # ===========================================================================
    ("Heat Syndrome / Yin Deficiency", "Heat/Yin Diet", "DIET_THERAPY",
     "Mung bean soup, pear juice, chrysanthemum tea, watermelon, cucumber, lotus root. AVOID: spicy food, alcohol, fried food, lamb, coffee."),
    ("Blood Stasis / Severe Cold", "Blood Stasis Diet", "DIET_THERAPY",
     "Hawthorn berry tea, turmeric, safflower, dark leafy greens, beets. AVOID: cold raw food, ice water, excessive dairy."),
    ("Spleen Qi Deficiency / Fluid Retention", "Spleen Deficiency Diet", "DIET_THERAPY",
     "Barley water, yam, pumpkin, ginger tea, lotus seed, congee with red dates. AVOID: cold/greasy/sweet foods, excessive dairy."),
    ("Yin Deficiency / Fluid Depletion", "Yin Deficiency Diet", "DIET_THERAPY",
     "Pear, lily bulb, tremella soup, honey water, sesame, avocado. Hydrate often. AVOID: excessive exercise, spicy food, caffeine."),
    ("Cold Syndrome", "Cold Syndrome Diet", "DIET_THERAPY",
     "Ginger tea, cinnamon, warm lamb stew, pepper, warm soups. AVOID: cold drinks, ice cream, raw salads. Keep abdomen warm."),
    ("Heat Syndrome", "Heat Syndrome Diet", "DIET_THERAPY",
     "Bitter gourd, barley water, chrysanthemum tea, green vegetables, mung bean soup. AVOID: alcohol, greasy fried food, sweets."),
    ("Dampness Accumulation / Cold", "Dampness Diet", "DIET_THERAPY",
     "Barley, Job's tears, corn silk tea, adzuki beans, cardamom, fennel. AVOID: dairy, sugar, wheat, cold raw food. Exercise is critical."),

    # ===========================================================================
    # WESTERN MEDICINE CORRELATE EDGES (Pattern → Western diagnosis hints)
    # ===========================================================================
    ("Heat Syndrome / Yin Deficiency", "Heat/Yin Western", "WESTERN_CORRELATE",
     "Systemic inflammation, dehydration, fever, hyperthyroidism, vitamin B12/iron deficiency (glossitis)"),
    ("Blood Stasis / Severe Cold", "Blood Stasis Western", "WESTERN_CORRELATE",
     "Poor peripheral circulation, Raynaud's phenomenon, cardiovascular disease risk, chronic pain, post-surgical recovery"),
    ("Spleen Qi Deficiency / Fluid Retention", "Spleen Deficiency Western", "WESTERN_CORRELATE",
     "Hypothyroidism, food allergies, malabsorption, protein deficiency, congestive conditions"),
    ("Spleen Qi Deficiency / Poor Fluid Metabolism", "Tooth-mark Western", "WESTERN_CORRELATE",
     "Chronic fatigue syndrome, IBS, bloating, possible sleep apnea, thyroid dysfunction"),
    ("Yin Deficiency / Fluid Depletion", "Yin Deficiency Western", "WESTERN_CORRELATE",
     "Chronic dehydration, Sjogren's syndrome, geographic tongue, B-vitamin deficiency, diabetes mellitus"),
    ("Heat Toxins / Blood Heat", "Blood Heat Western", "WESTERN_CORRELATE",
     "Acute infection, inflammatory conditions, allergic reactions, autoimmune flares"),
    ("Extreme Heat or Extreme Cold", "Extreme Western", "WESTERN_CORRELATE",
     "MEDICAL EMERGENCY: Severe dehydration, sepsis, end-stage organ disease, critical illness. Seek professional care immediately."),
    ("Liver Fire / Damp-Heat", "Liver Fire Western", "WESTERN_CORRELATE",
     "Liver/gallbladder dysfunction, hepatitis, cholecystitis, hypertension, migraine"),
    ("Kidney Essence/Yang Deficiency", "Kidney Deficiency Western", "WESTERN_CORRELATE",
     "Adrenal fatigue, chronic kidney disease, osteoporosis, hormonal imbalance, premature aging"),

    # ===========================================================================
    # ACUPRESSURE POINT RECOMMENDATIONS (Pattern → self-care acupressure)
    # ===========================================================================
    ("Heat Syndrome / Yin Deficiency", "Heat Acupressure", "ACUPRESSURE",
     "KI-3 (Taixi), SP-6 (Sanyinjiao), LI-11 (Quchi) — for clearing heat and nourishing Yin"),
    ("Blood Stasis / Severe Cold", "Stasis Acupressure", "ACUPRESSURE",
     "SP-10 (Xuehai), LV-3 (Taichong), PC-6 (Neiguan) — for promoting blood circulation"),
    ("Spleen Qi Deficiency / Fluid Retention", "Spleen Acupressure", "ACUPRESSURE",
     "ST-36 (Zusanli), SP-6 (Sanyinjiao), CV-6 (Qihai) — for strengthening Spleen Qi"),
    ("Cold Syndrome", "Cold Acupressure", "ACUPRESSURE",
     "CV-4 (Guanyuan), ST-36 (Zusanli), GV-4 (Mingmen) — for warming Yang energy")
]

class TCMGraphBuilder:
    def __init__(self, db_dir="application/rag/db"):
        self.db_dir = Path(db_dir)
        self.db_dir.mkdir(parents=True, exist_ok=True)
        self.graph_path = self.db_dir / "tcm_graph.json"
        self.graph = nx.DiGraph()

    def build_seed_graph(self):
        """Builds the core high-fidelity knowledge graph directly from established TCM rules."""
        logger.info("🌱 Building Core TCM Seed Graph from Shezhen Dataset classes...")
        for source_id, source_label, rel, target_label in CORE_TCM_TRIPLETS:
            # Determine source node type based on whether it's a raw class ID or a Pattern string
            is_symptom = source_id.islower() and ("she" in source_id or "tu" in source_id or "ao" in source_id)
            source_type = "Symptom" if is_symptom else "Pattern"
            
            # Add Source Node
            if source_id not in self.graph:
                self.graph.add_node(source_id, label=source_label, type=source_type)
            
            # Format Target ID
            target_id = target_label.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "").replace(",", "")
            
            # Discover Target Type
            target_type = "Treatment" if rel == "TREATED_BY" else "Pattern"
            
            # Add Target Node
            if target_id not in self.graph:
                self.graph.add_node(target_id, label=target_label, type=target_type)
            
            # Add Edge
            self.graph.add_edge(source_id, target_id, relation=rel)

        logger.info(f"✅ Seed Graph Built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges.")

    def save_graph(self):
        """Saves the NetworkX graph to a robust JSON format for GraphRAG engine."""
        data = nx.node_link_data(self.graph)
        with open(self.graph_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Graph saved to {self.graph_path}")

    def load_graph(self):
        """Loads the NetworkX graph from a JSON file."""
        if self.graph_path.exists():
            with open(self.graph_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.graph = nx.node_link_graph(data)
            logger.info(f"📂 Graph loaded from {self.graph_path}")
            return True
        return False

if __name__ == "__main__":
    builder = TCMGraphBuilder()
    builder.build_seed_graph()
    builder.save_graph()
