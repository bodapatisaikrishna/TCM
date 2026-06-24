import json
import os
import time
import logging
import threading
import requests
from starlette.responses import StreamingResponse
import google.generativeai as genai
import anthropic
from ..orm import create_new_chat_records, get_chat_record
from ..config import settings
from ..core.offline_diagnosis import generate_offline_report
from application.rag.engine import RAGEngine
import re
import unicodedata

logger = logging.getLogger("UnifiedChatter")


def _strip_think_blocks(text):
    """Remove <think>...</think> blocks from deepseek-r1 output.
    These blocks contain internal reasoning that is often in Chinese."""
    if not text:
        return text
    # Remove complete think blocks
    cleaned = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
    # Remove incomplete/streaming think blocks (opening tag without close)
    cleaned = re.sub(r'<think>.*$', '', cleaned, flags=re.DOTALL)
    return cleaned.strip()


def _contains_chinese(text, threshold=0.05):
    """Detect if text contains Chinese characters above a threshold ratio.
    Returns True if more than `threshold` fraction of non-whitespace chars are CJK."""
    if not text:
        return False
    # Ignore <think> blocks (including currently streaming ones)
    text_without_think = re.sub(r'<think>.*?(?:</think>|$)', '', text, flags=re.DOTALL)
    non_ws = re.sub(r'\s', '', text_without_think)
    if not non_ws:
        return False
    cjk_count = sum(
        1 for ch in non_ws
        if '\u4e00' <= ch <= '\u9fff'      # CJK Unified Ideographs
        or '\u3400' <= ch <= '\u4dbf'       # CJK Extension A
        or '\uf900' <= ch <= '\ufaff'       # CJK Compatibility Ideographs
    )
    ratio = cjk_count / len(non_ws)
    return ratio > threshold

class UnifiedChatter:
    def __init__(self, model_name=None, system_prompt=None):
        self.provider = settings.LLM_PROVIDER
        base_prompt = system_prompt or settings.SYSTEM_PROMPT
        self.model_name = model_name
        print(f"Active LLM Provider: {self.provider}")

        # For Ollama (especially deepseek models), prepend an ultra-strong
        # English-only directive that the model sees before anything else.
        if self.provider == "ollama":
            english_prefix = (
                "ABSOLUTE LANGUAGE REQUIREMENT — READ THIS FIRST:\n"
                "You MUST write EVERY single word of your response in English. "
                "This includes your internal reasoning, explanations, medical terms, "
                "syndrome names, herb names, and all other content. "
                "Do NOT use Chinese characters (汉字), Pinyin, Japanese, Korean, "
                "or ANY non-English script anywhere in your response. "
                "If you catch yourself writing in Chinese, STOP and rewrite in English. "
                "ALL Traditional Chinese Medicine terms must be given in their "
                "standard English translations (e.g., 'Spleen Qi Deficiency' not '脾气虚').\n\n"
            )
            self.system_prompt = english_prefix + base_prompt
        else:
            self.system_prompt = base_prompt

        if self.provider == "gemini":
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model_name = self.model_name or settings.LLM_NAME
            self.model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=self.system_prompt
            )
        elif self.provider == "claude":
            self.client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)
            self.model_name = settings.CLAUDE_MODEL
        elif self.provider == "ollama":
            self.ollama_url = settings.OLLAMA_PATH
            self.model_name = self.model_name or settings.LLM_NAME
        else:
            raise ValueError(f"Unknown LLM Provider: {self.provider}")
            
        # Initialize RAG Engine (production)
        try:
            if settings.RAG_ENABLED:
                self.rag_engine = RAGEngine()
                logger.info(f"RAG Engine initialized: {self.rag_engine.status()['chunk_count']} chunks")
            else:
                self.rag_engine = None
                logger.info("RAG is disabled in settings")
        except Exception as e:
            logger.warning(f"RAG initialization failed (proceeding without): {e}")
            self.rag_engine = None

    def _generate_gemini(self, chat, prompt):
        """Yields text chunks from Gemini response."""
        max_retries = 3
        base_delay = 2
        
        response_stream = None
        for attempt in range(max_retries):
            try:
                response_stream = chat.send_message(prompt, stream=True)
                break
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "Quota exceeded" in error_str:
                    if attempt < max_retries - 1:
                        sleep_time = base_delay * (2 ** attempt)
                        print(f"Gemini Rate Limit Hit. Retrying in {sleep_time}s...")
                        time.sleep(sleep_time)
                        continue
                raise e

        if response_stream:
            for chunk in response_stream:
                if chunk.text:
                    yield chunk.text



    def _generate_claude(self, messages):
        """Yields text chunks from Claude response."""
        try:
            with self.client.messages.stream(
                max_tokens=1024,
                system=self.system_prompt,
                messages=messages,
                model=self.model_name,
            ) as stream:
                for text in stream.text_stream:
                    yield text
        except Exception as e:
            print(f"Claude Error: {e}")
            raise e

    def _generate_ollama(self, messages):
        """Yields text chunks from Ollama response."""
        logger.debug(f"Starting Ollama generation with model {self.model_name}")
        try:
            # Construct the prompt from messages
            prompt = ""
            for msg in messages:
                if msg["role"] == "system":
                    prompt += f"System: {msg['content']}\n"
                elif msg["role"] == "user":
                    prompt += f"User: {msg['content']}\n"
                elif msg["role"] == "assistant" or msg["role"] == "model":
                    prompt += f"Assistant: {msg['content']}\n"
            
            # Use lower temperature for more deterministic (English) output
            ollama_options = {
                "temperature": 0.3,
                "num_ctx": 4096,
            }

            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "system": self.system_prompt,
                "stream": True,
                "options": ollama_options
            }
            
            if self.ollama_url.endswith("/chat"):
                logger.debug("Using Chat Endpoint")
                payload = {
                    "model": self.model_name,
                    "messages": [{"role": "system", "content": self.system_prompt}] + messages,
                    "stream": True,
                    "options": ollama_options
                }
            
            logger.debug(f"Sending payload to {self.ollama_url}")
            with requests.post(self.ollama_url, json=payload, stream=True) as response:
                logger.debug(f"Response status: {response.status_code}")
                response.raise_for_status()
                for line in response.iter_lines():
                    if line:
                        try:
                            body = json.loads(line)
                            if "response" in body:
                                yield body["response"]
                            if "message" in body and "content" in body["message"]:
                                yield body["message"]["content"]
                            if body.get("done", False):
                                logger.debug("Stream done")
                                break
                        except json.JSONDecodeError:
                            logger.debug(f"JSON decode failed on line: {line}")
                            
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            raise e

            
    def _yield_response(self, text_generator, session_id, db):
        """Consumes a text generator and yields formatted JSON events.
        Buffers the entire response first to check for Chinese characters.
        If Chinese is detected, replaces with a warning message."""
        try:
            # Buffer the entire response first
            buffered_chunks = []
            for content in text_generator:
                buffered_chunks.append(content)

            raw_response = "".join(buffered_chunks)

            # Strip <think> blocks (deepseek reasoning, often in Chinese)
            full_response = _strip_think_blocks(raw_response)

            # Check for Chinese characters in the cleaned response
            if _contains_chinese(full_response):
                print("⚠️ LANGUAGE GUARD: Chinese detected in chat response — replacing with warning")
                full_response = (
                    "I apologize, but my response was generated in the wrong language. "
                    "Please note that I am configured to respond only in English. "
                    "Could you please rephrase your question? I will do my best to provide "
                    "a clinically accurate response in English.\n\n"
                    "*If this keeps happening, consider upgrading to a larger language model "
                    "(e.g., deepseek-r1:7b or deepseek-r1:14b) for reliable English output.*"
                )

            # Yield the (possibly replaced) response
            yield json.dumps({
                "token": full_response,
                "session_id": session_id,
                "is_complete": False
            }) + "\n"

            # Completion signal
            yield json.dumps({
                "token": "",
                "session_id": session_id,
                "is_complete": True
            }) + "\n"

            self._save_to_db_async(db, full_response, session_id)

        except Exception as e:
            print(f"Error during streaming: {e}")
            fallback_msg = f" [System: Error communicating with AI service: {e}]"
            yield json.dumps({
                "token": fallback_msg,
                "session_id": session_id,
                "is_complete": True
            }) + "\n"
            self._save_to_db_async(db, fallback_msg, session_id)

    def _fallback_response(self, session_id, db, error_msg):
        def generate_fallback():
            fallback_msg = f" [System: AI Chat unavailable: {error_msg}]"
            yield json.dumps({
                "token": fallback_msg,
                "session_id": session_id,
                "is_complete": False
            }) + "\n"

            yield json.dumps({
                "token": "",
                "session_id": session_id,
                "is_complete": True
            }) + "\n"

            self._save_to_db_async(db, fallback_msg, session_id)
        
        return StreamingResponse(
            generate_fallback(),
            media_type='application/x-ndjson'
        )

    def _save_to_db_async(self, db, content, session_id):
        def save_task():
            try:
                # Note: db is a Session object, usage here might need care regarding thread safety
                create_new_chat_records(
                    db=db,
                    content=content,
                    session_id=session_id,
                    role=2
                )
            except Exception as e:
                print(f"Database save failed: {e}")

        threading.Thread(target=save_task).start()

    def chat_stream_first(self, user_input, feature, id, db, session_new_id):
        prompt_text = (
            "A patient has submitted a tongue image for TCM diagnosis. "
            "The AI vision pipeline has detected the following tongue characteristics:\n\n"
            f"{feature}\n\n"
            f"The patient's question or concern: {user_input}\n\n"
            "INSTRUCTIONS:\n"
            "1. Acknowledge the detected tongue features and explain what each one indicates in TCM theory.\n"
            "2. Identify the most likely TCM syndrome pattern(s) based on these features.\n"
            "3. If the patient asked a specific question, answer it directly with reference to their tongue findings.\n"
            "4. Provide 2-3 actionable recommendations (dietary, herbal tea, or lifestyle).\n"
            "5. If more information would help (e.g., symptoms, sleep quality, digestion), ask one clarifying question.\n"
            "6. You MUST respond ENTIRELY and EXCLUSIVELY in English. Under NO circumstances should you use Chinese characters or Pinyin.\n"
            "7. IMPORTANT: Your internal reasoning process (if any, inside <think> tags) MUST ALSO explicitly be conducted in English.\n"
            "8. Be warm, professional, and clinically precise."
        )
        
        text_generator = None

        try:
            if self.provider == "gemini":
                chat = self.model.start_chat(history=[])
                text_generator = self._generate_gemini(chat, prompt_text)
            elif self.provider == "claude":
                messages = [
                    {"role": "user", "content": prompt_text}
                ]
                text_generator = self._generate_claude(messages)
            elif self.provider == "ollama":
                messages = [
                    {"role": "user", "content": prompt_text}
                ]
                text_generator = self._generate_ollama(messages)
            
            return StreamingResponse(
                self._yield_response(text_generator, session_new_id, db),
                media_type='application/x-ndjson'
            )
        except Exception as e:
            print(f"Connection failed: {e}")
            return self._fallback_response(session_new_id, db, str(e))

    def report_stream_first(self, feature, id, db, session_new_id):
        # Prepare the static report part
        # Now 'feature' is a rich multi-line text from LLaVA Vision AI
        static_report_base = "### 🩺 **Advanced Visual Analysis Findings**\n\n"
        
        # Check if we have the new rich format (multi-line with emojis) or legacy format
        if "\n" in feature:
            # New LLaVA Vision AI format - already beautifully formatted
            for line in feature.split("\n"):
                if line.strip():
                    static_report_base += f"{line}\n"
        else:
            # Legacy 4-feature format (backward compatibility)
            features_list = feature.split("，")
            for f in features_list:
                if ": " in f:
                    key, value = f.split(": ", 1)
                    static_report_base += f"- **{key}**: {value}\n"
                else:
                    static_report_base += f"- {f}\n"
        
        static_report_base += "\n"

        # RAG Retrieval (production: with graceful degradation)
        rag_context = ""
        try:
            if self.rag_engine and self.rag_engine.enabled:
                rag_context = self.rag_engine.retrieve(feature)
                if rag_context:
                    logger.info(f"RAG provided {len(rag_context)} chars of context")
                else:
                    logger.info("RAG returned no relevant context")
        except Exception as e:
            logger.warning(f"RAG retrieval failed (proceeding without): {e}")
            rag_context = ""

        # Build prompt with or without RAG context
        rag_section = ""
        if rag_context:
            rag_section = (
                f"\n═══ REFERENCE TCM KNOWLEDGE BASE ═══\n"
                f"{rag_context}\n"
                f"═══ END REFERENCE KNOWLEDGE ═══\n\n"
                "CITATION RULE: You MUST ground your syndrome differentiation in the Reference Knowledge above. "
                "When you identify a pattern, cite the specific TCM concept from the knowledge base that supports it.\n"
            )

        prompt_text = f"""You are generating a clinical tongue diagnosis report based on multi-model AI visual analysis.

══════════════════════════════════════
TONGUE ANALYSIS FEATURES (from Vision AI Pipeline)
══════════════════════════════════════
{feature}
══════════════════════════════════════

{rag_section}

CLINICAL REASONING STEPS (follow these internally before writing):
1. Examine each feature layer: structural pathology (YOLO11m), spatial mapping (Vision AI).
2. Correlate features with TCM Zang-Fu organ theory — which organs are implicated?
3. Identify the primary TCM syndrome pattern and any secondary patterns.
4. Cross-reference TCM patterns with Western medical equivalents.
5. Formulate targeted treatment and lifestyle recommendations.

OUTPUT RULES:
- You must think and respond ENTIRELY and EXCLUSIVELY in English.
- If you generate internal reasoning (e.g., inside <think> tags), it MUST be in English.
- Under NO circumstances should you use Chinese characters, Pinyin, or any other language.
- All syndrome names, medical terms, herbs, and advice MUST be translated to English.
- Do NOT output JSON. Use plain markdown text only.
- Follow the EXACT format below. Each section should be 2-4 sentences.

══════════════════════════════════════
REQUIRED OUTPUT FORMAT
══════════════════════════════════════

## TCM Syndrome Differentiation
> **Primary Syndrome Pattern**: [Identify the primary TCM syndrome in English, e.g., "Spleen Qi Deficiency with Dampness Accumulation".]

(Explain which tongue features led to this conclusion. If multiple patterns are plausible, list them as primary and secondary with brief reasoning.)

## Disease Prediction (Western Correlates)
> **Possible Conditions**: [List 2-4 possible Western medical conditions.]

(Briefly state which tongue feature maps to each condition. Use standard medical terminology, e.g., Chronic Gastritis, Iron-Deficiency Anemia, Acid Reflux Disease.)

## Therapies & Dietary Treatments
* **Herbal Recommendations**: (Recommend specific herbal formulas or teas in English, e.g., "Four Gentlemen Decoction".)
* **Foods to Eat**: (Include 3-5 specific foods.)
* **Foods to Avoid**: (Include 2-3 foods to avoid.)
* **Acupressure**: (If applicable, suggest 1-2 points.)

## Lifestyle Recommendations
* **Routine**: (Specific sleep and activity advice.)
* **Exercise**: (Specific movement or exercise style.)
* **Wellness**: (Stress management and other tailored advice.)

> [!WARNING]
> ### ⚠️ Medical Disclaimer
> This AI-generated analysis is for educational and informational purposes only. It is not a substitute for professional medical advice, diagnosis, or treatment. Please consult a qualified healthcare practitioner for clinical decisions.
"""

        try:
            text_generator = None
            if self.provider == "gemini":
                chat = self.model.start_chat(history=[])
                text_generator = self._generate_gemini(chat, prompt_text)
            elif self.provider == "claude":
                messages = [
                    {"role": "user", "content": prompt_text}
                ]
                text_generator = self._generate_claude(messages)
            elif self.provider == "ollama":
                messages = [
                    {"role": "user", "content": prompt_text}
                ]
                text_generator = self._generate_ollama(messages)

            def generate_ai_report():
                """Buffer the ENTIRE LLM response, strip <think> blocks,
                check for Chinese, then send to the frontend in one shot.
                This guarantees the user never sees partial Chinese output."""
                
                # ── Phase 1: Collect the full LLM response ──
                buffered_chunks = []
                try:
                    for content in text_generator:
                        buffered_chunks.append(content)
                except Exception as e:
                    print(f"Streaming error during buffering: {e}")

                raw_response = "".join(buffered_chunks)

                # ── Phase 2: Strip <think> blocks (deepseek reasoning) ──
                cleaned_response = _strip_think_blocks(raw_response)

                # ── Phase 3: Chinese detection on cleaned text ──
                if _contains_chinese(cleaned_response):
                    print("⚠️ LANGUAGE GUARD: Chinese detected in report. Using offline English report.")
                    offline_report = generate_offline_report(feature)
                    full_response = (
                        "> ⚠️ *The AI model generated a non-English response. "
                        "Displaying rule-based English report instead. "
                        "Consider upgrading to a larger model (e.g., deepseek-r1:7b or deepseek-r1:14b) "
                        "for reliable English output.*\n\n"
                        + offline_report
                    )
                else:
                    full_response = cleaned_response

                # ── Phase 4: Send the clean English response to frontend ──
                yield json.dumps({
                    "token": full_response,
                    "session_id": session_new_id,
                    "is_complete": False
                }) + "\n"

                # Completion signal
                yield json.dumps({
                    "token": "",
                    "session_id": session_new_id,
                    "is_complete": True
                }) + "\n"
                
                self._save_to_db_async(db, full_response, session_new_id)

            return StreamingResponse(
                generate_ai_report(),
                media_type='application/x-ndjson'
            )

        except Exception as e:
            print(f"Report generation failed: {e}")
            error_msg = str(e)
            # Fallback generator
            def generate_static_fallback():
                offline_report = generate_offline_report(feature)
                fallback_note = f"\n\n> *Note: AI prediction is currently unavailable ({error_msg}). Generating offline rule-based report.*"
                full_content = fallback_note + "\n\n" + offline_report
                
                yield json.dumps({
                    "token": full_content,
                    "session_id": session_new_id,
                    "is_complete": False
                }) + "\n"
                
                yield json.dumps({
                    "token": "",
                    "session_id": session_new_id,
                    "is_complete": True
                }) + "\n"
                
                self._save_to_db_async(db, full_content, session_new_id)

            return StreamingResponse(
                generate_static_fallback(),
                media_type='application/x-ndjson'
            )

    def chat_stream_add(self, id, db, session_id):
        chat_record = get_chat_record(ID=id, sessionid=session_id, db=db)
        
        last_user_message = ""
        records_list = list(chat_record)
        
        # Identify the last message (current user input)
        if not records_list:
             last_user_message = "Hello"
             history_records = []
        else:
            last_record = records_list[-1]
            if last_record.role == 1:
                last_user_message = last_record.content
                history_records = records_list[:-1]
            else:
                last_user_message = "Continue" 
                history_records = records_list

        text_generator = None

        try:
            if self.provider == "gemini":
                # Convert history for Gemini
                history = []
                for record in history_records:
                    role = "user" if record.role == 1 else "model"
                    history.append({"role": role, "parts": [record.content]})
                
                chat = self.model.start_chat(history=history)
                text_generator = self._generate_gemini(chat, last_user_message)

            elif self.provider == "claude":
                messages = []
                for record in history_records:
                    role = "user" if record.role == 1 else "assistant"
                    messages.append({"role": role, "content": record.content})
                
                messages.append({"role": "user", "content": last_user_message})
                text_generator = self._generate_claude(messages)

            elif self.provider == "ollama":
                messages = []
                for record in history_records:
                    role = "user" if record.role == 1 else "assistant"
                    messages.append({"role": role, "content": record.content})
                
                messages.append({"role": "user", "content": last_user_message})
                text_generator = self._generate_ollama(messages)

            return StreamingResponse(
                self._yield_response(text_generator, session_id, db),
                media_type='application/x-ndjson'
            )
            
        except Exception as e:
            print(f"Chat failed: {e}")
            return self._fallback_response(session_id, db, str(e))

