<script setup>
import { nextTick, onBeforeMount, ref, watch, computed } from 'vue';
import MarkdownIt from 'markdown-it';
import hljs from 'highlight.js';
import 'github-markdown-css';
import { useStateStore } from "@/stores/stateStore";
import 'highlight.js/styles/github-dark.css';
import UploadPicture from '@/components/UploadPicture.vue';
import { ElMessage, ElMessageBox } from "element-plus";
import { RefreshLeft, Picture as IconPicture, Download, Select } from '@element-plus/icons-vue';
import html2pdf from 'html2pdf.js/dist/html2pdf.min.js';
import axios from 'axios';

const props = defineProps({
  sessionData: {
    type: Object,
    default: null
  }
});

const emit = defineEmits(['update-session']);

const stateStore = useStateStore();
const isLoading = ref(false);
const currentReport = ref('');
const userImage = ref('');
const sessionId = ref(null);
const baseURL = stateStore.baseUrl;
const pdfElement = ref(null);

const md = new MarkdownIt({
  highlight: function (str, lang) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return `<pre class="hljs"><code>${hljs.highlight(str, { language: lang }).value}</code></pre>`;
      } catch (__) {}
    }
    return `<pre class="hljs"><code>${md.utils.escapeHtml(str)}</code></pre>`;
  },
});

const renderedReport = computed(() => {
  return md.render(currentReport.value);
});

const handleUploadSuccess = async (info) => {
  if (info.success) {
    userImage.value = info.base64;
    isLoading.value = true;
    currentReport.value = '';
    
    const sessionName = "Diagnosis " + new Date().toLocaleString();
    
    await getPictureAnswer(info.fileData, sessionName);
  }
};

const getPictureAnswer = async (fileData, sessionName) => {
  const timeout = 600000;
  let token = localStorage.getItem('token');
  const timeoutPromise = new Promise((_, reject) =>
      setTimeout(() => reject(new Error("Request timeout")), timeout)
  );

  try {
    const formData = new FormData();
    formData.append('file_data', fileData);
    formData.append('user_input', "Generate a comprehensive TCM diagnosis report based on this tongue image.");
    formData.append('name', sessionName);

    const response = await Promise.race([
      fetch(baseURL, {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${token}`
        },
        body: formData,
      }),
      timeoutPromise,
    ]);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    if (!response.body) {
      throw new Error("Stream response has no body");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let done = false;

    while (!done) {
      const { value, done: readerDone } = await reader.read();
      done = readerDone;

      if (value) {
        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split("\n");

        lines.forEach((line) => {
          if (line.trim()) {
            try {
              const parsedChunk = JSON.parse(line);
              if (!parsedChunk.is_complete && parsedChunk.token) {
                if (isLoading.value) {
                    isLoading.value = false;
                }
                currentReport.value += parsedChunk.token;
              }
              if (parsedChunk.session_id) {
                  sessionId.value = parsedChunk.session_id;
                  emit('update-session', sessionId.value);
              }
            } catch (parseError) {
              console.warn("JSON parse error:", line);
            }
          }
        });
      }
    }
  } catch (error) {
    console.error("Error:", error);
    ElMessage.error(error.message || "An error occurred during diagnosis.");
    isLoading.value = false;
  }
};

const reset = () => {
  currentReport.value = '';
  userImage.value = '';
  isLoading.value = false;
  sessionId.value = null;
  feedbackSubmitted.value = false;
};

const feedbackSubmitted = ref(false);

const sendFeedbackToServer = async (isAccurate, text) => {
    let token = localStorage.getItem('token');
    try {
        const res = await axios.post(baseURL.replace('/session', '/feedback'), {
            session_id: sessionId.value,
            is_accurate: isAccurate,
            correction_text: text
        }, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });
        
        if (res.data.code === 0) {
            ElMessage.success("Thank you! Feedback saved.");
            feedbackSubmitted.value = true;
        } else {
            ElMessage.error(res.data.message || "Failed to submit feedback");
        }
    } catch (e) {
        console.error(e);
        ElMessage.error("Failed to submit feedback");
    }
};

const submitFeedback = async (isAccurate) => {
    if (!sessionId.value) return;
    
    if (isAccurate === 0) {
        ElMessageBox.prompt('Please suggest a correction (Optional)', 'Diagnosis Feedback', {
            confirmButtonText: 'Submit Feedback',
            cancelButtonText: 'Cancel',
            inputType: 'textarea',
            inputPlaceholder: 'e.g., Patient actually has Yin deficiency'
        }).then(async ({ value }) => {
            await sendFeedbackToServer(isAccurate, value || '');
        }).catch(() => {
            // Cancelled
        });
    } else {
        await sendFeedbackToServer(isAccurate, '');
    }
};

const downloadPDF = () => {
  console.log("Download PDF clicked");
  const reportElement = pdfElement.value;
  
  if (!reportElement) {
      console.error("Report element not found");
      ElMessage.error("Could not find report content to print");
      return;
  }

  const clonedElement = reportElement.cloneNode(true);
  clonedElement.style.padding = '20px';
  clonedElement.style.background = '#ffffff';
  clonedElement.style.color = '#1e293b';

  // Fix dark theme styles for PDF
  const allElements = clonedElement.querySelectorAll('*');
  allElements.forEach(el => {
    el.style.color = el.style.color || '#1e293b';
  });
  const headings = clonedElement.querySelectorAll('h1, h2, h3, h4, h5, h6');
  headings.forEach(h => { h.style.color = '#0f172a'; });

  const opt = {
    margin:       15,
    filename:     'Medical_Diagnosis_Report.pdf',
    image:        { type: 'jpeg', quality: 0.98 },
    html2canvas:  { scale: 2, useCORS: true, logging: false },
    jsPDF:        { unit: 'mm', format: 'a4', orientation: 'portrait' }
  };
  
  try {
      ElMessage.info("Generating PDF, please wait...");
      html2pdf().set(opt).from(clonedElement).save().then(() => {
          console.log("PDF generated successfully");
          ElMessage.success("PDF Downloaded Successfully!");
      }).catch(err => {
          console.error("PDF generation failed:", err);
          ElMessage.error("Failed to generate PDF");
      });
  } catch (e) {
      console.error("Error invoking html2pdf:", e);
      ElMessage.error("Error starting PDF download");
  }
};

// Watch for external session data updates
watch(() => props.sessionData, (newVal) => {
  if (newVal) {
      currentReport.value = newVal.text || '';
      userImage.value = newVal.image || '';
      isLoading.value = false;
  } else {
      reset();
  }
}, { deep: true });

</script>

<template>
  <div class="diagnosis-container">
    <!-- Upload State -->
    <div v-if="!currentReport && !isLoading" class="upload-section">
      <div class="upload-card">
        <div class="icon-wrapper">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
            <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M17 8L12 3L7 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 3V15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
        </div>
        <h2>Upload Tongue Image</h2>
        <p class="instruction">
          Please upload a clear photo of your tongue in natural light.<br>
          Relax your tongue and extend it fully for best results.
        </p>
        <div class="upload-area">
          <UploadPicture @success="handleUploadSuccess" />
        </div>
        <div class="upload-tips">
          <div class="tip">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path d="M9 12L11 14L15 10M21 12C21 16.97 16.97 21 12 21C7.03 21 3 16.97 3 12C3 7.03 7.03 3 12 3C16.97 3 21 7.03 21 12Z" stroke="currentColor" stroke-width="2"/>
            </svg>
            Good lighting
          </div>
          <div class="tip">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path d="M9 12L11 14L15 10M21 12C21 16.97 16.97 21 12 21C7.03 21 3 16.97 3 12C3 7.03 7.03 3 12 3C16.97 3 21 7.03 21 12Z" stroke="currentColor" stroke-width="2"/>
            </svg>
            Clear focus
          </div>
          <div class="tip">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
              <path d="M9 12L11 14L15 10M21 12C21 16.97 16.97 21 12 21C7.03 21 3 16.97 3 12C3 7.03 7.03 3 12 3C16.97 3 21 7.03 21 12Z" stroke="currentColor" stroke-width="2"/>
            </svg>
            Tongue extended
          </div>
        </div>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading-section">
      <div class="loading-content">
        <div class="loading-animation">
          <div class="pulse-ring"></div>
          <div class="pulse-ring delay-1"></div>
          <div class="pulse-ring delay-2"></div>
          <div class="loading-core">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
              <path d="M12 2L15.09 8.26L22 9L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9L8.91 8.26L12 2Z" fill="currentColor"/>
            </svg>
          </div>
        </div>
        <h3>Analyzing Image...</h3>
        <p>AI is generating your TCM diagnosis report</p>
        <div class="loading-dots">
          <span></span><span></span><span></span>
        </div>
      </div>
    </div>

    <!-- Report State -->
    <div v-if="currentReport" class="report-section">
      <div class="report-header">
        <div class="report-title-area">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M14 2H6C5.46957 2 4.96086 2.21071 4.58579 2.58579C4.21071 2.96086 4 3.46957 4 4V20C4 20.5304 4.21071 21.0391 4.58579 21.4142C4.96086 21.7893 5.46957 22 6 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V8L14 2Z" stroke="currentColor" stroke-width="2"/>
            <path d="M14 2V8H20M16 13H8M16 17H8M10 9H8" stroke="currentColor" stroke-width="2"/>
          </svg>
          <span>Diagnosis Report</span>
        </div>
        <div class="header-actions">
             <button class="action-btn secondary" @click="reset">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                  <path d="M1 4V10H7M23 20V14H17M20.49 9A9 9 0 005.64 5.64L1 10M23 14L18.36 18.36A9 9 0 013.51 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                Analyze Another
             </button>
             <button class="action-btn primary" @click="downloadPDF">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                  <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15M7 10L12 15L17 10M12 15V3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                Download PDF
             </button>
        </div>
      </div>
      
      <div ref="pdfElement" class="pdf-wrapper">
          <div class="pdf-title-section">
              <h2>Tongue Diagnosis Medical Report</h2>
              <div class="user-image-preview" v-if="userImage">
                  <img :src="userImage" alt="Tongue Image" />
              </div>
          </div>
          <div class="report-content markdown-body" v-html="renderedReport"></div>
      </div>
      
      <!-- Feedback Section -->
      <div v-if="sessionId && !isLoading && !feedbackSubmitted" class="feedback-section">
          <h4>Was this diagnosis helpful?</h4>
          <div class="feedback-actions">
              <button class="feedback-btn positive" @click="submitFeedback(1)">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                    <path d="M14 9V5C14 3.89543 13.1046 3 12 3L7 14V22H17.28C18.0818 22.0087 18.7696 21.4196 18.89 20.63L20.05 12.63C20.1222 12.1659 19.9847 11.6944 19.6754 11.3409C19.366 10.9874 18.9154 10.7873 18.44 10.79H14ZM7 22H4C3.46957 22 2.96086 21.7893 2.58579 21.4142C2.21071 21.0391 2 20.5304 2 20V14C2 13.4696 2.21071 12.9609 2.58579 12.5858C2.96086 12.2107 3.46957 12 4 12H7" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  Yes, helpful
              </button>
              <button class="feedback-btn negative" @click="submitFeedback(0)">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                    <path d="M10 15V19C10 20.1046 10.8954 21 12 21L17 10V2H6.72C5.91825 1.99127 5.23036 2.58044 5.11 3.37L3.95 11.37C3.87784 11.8341 4.01529 12.3056 4.32464 12.6591C4.63399 13.0126 5.08461 13.2127 5.56 13.21H10ZM17 2H20C20.5304 2 21.0391 2.21071 21.4142 2.58579C21.7893 2.96086 22 3.46957 22 4V10C22 10.5304 21.7893 11.0391 21.4142 11.4142C21.0391 11.7893 20.5304 12 20 12H17" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  Needs correction
              </button>
          </div>
      </div>
      <div v-else-if="feedbackSubmitted" class="feedback-section success-msg">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M9 12L11 14L15 10M21 12C21 16.97 16.97 21 12 21C7.03 21 3 16.97 3 12C3 7.03 7.03 3 12 3C16.97 3 21 7.03 21 12Z" stroke="currentColor" stroke-width="2"/>
          </svg>
          <h4>Thank you for your feedback!</h4>
      </div>
    </div>
  </div>
</template>

<style scoped>
.diagnosis-container {
  flex: 1;
  height: 100%;
  overflow-y: auto;
  padding: 32px;
  background-color: transparent;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* ══════ Upload Section ══════ */
.upload-section {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  width: 100%;
}

.upload-card {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(20px);
  padding: 50px 60px;
  border-radius: 24px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.06);
  text-align: center;
  max-width: 600px;
  width: 100%;
  animation: fadeIn 0.5s ease-out;
}

.icon-wrapper {
  width: 90px;
  height: 90px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 24px;
  background: rgba(14, 165, 233, 0.1);
  border: 1px solid rgba(14, 165, 233, 0.15);
  color: #38bdf8;
}

.upload-card h2 {
  font-size: 1.75rem;
  color: #f1f5f9;
  margin-bottom: 12px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.instruction {
  color: #64748b;
  font-size: 0.95rem;
  line-height: 1.6;
  margin-bottom: 32px;
}

.upload-area {
  display: flex;
  justify-content: center;
}

.upload-tips {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 24px;
  flex-wrap: wrap;
}

.tip {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.8rem;
  color: #64748b;
}

.tip svg {
  color: #10b981;
}

/* ══════ Loading Section ══════ */
.loading-section {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100%;
    width: 100%;
}

.loading-content {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(20px);
    padding: 60px 80px;
    border-radius: 24px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(255, 255, 255, 0.06);
    text-align: center;
    animation: fadeIn 0.4s ease-out;
}

.loading-animation {
  position: relative;
  width: 100px;
  height: 100px;
  margin: 0 auto 28px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.pulse-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 2px solid rgba(14, 165, 233, 0.2);
  animation: pulseRing 2s ease-out infinite;
}

.pulse-ring.delay-1 { animation-delay: 0.5s; }
.pulse-ring.delay-2 { animation-delay: 1s; }

@keyframes pulseRing {
  0% { transform: scale(0.5); opacity: 1; }
  100% { transform: scale(1.3); opacity: 0; }
}

.loading-core {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #0ea5e9, #06b6d4);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 0 40px rgba(14, 165, 233, 0.4);
  animation: coreGlow 2s ease-in-out infinite;
}

@keyframes coreGlow {
  0%, 100% { box-shadow: 0 0 30px rgba(14, 165, 233, 0.3); }
  50% { box-shadow: 0 0 60px rgba(14, 165, 233, 0.5); }
}

.loading-content h3 {
  color: #f1f5f9;
  font-size: 1.3rem;
  margin-bottom: 8px;
  font-weight: 600;
}

.loading-content p {
  color: #64748b;
  font-size: 0.95rem;
}

.loading-dots {
  display: flex;
  justify-content: center;
  gap: 6px;
  margin-top: 20px;
}

.loading-dots span {
  width: 8px;
  height: 8px;
  background: #0ea5e9;
  border-radius: 50%;
  animation: dotBounce 1.4s ease-in-out infinite;
}

.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dotBounce {
  0%, 80%, 100% { transform: scale(0.4); opacity: 0.3; }
  40% { transform: scale(1); opacity: 1; }
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

/* ══════ Report Section ══════ */
.report-section {
    width: 100%;
    max-width: 1050px;
    background: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(24px);
    border-radius: 28px;
    border: 1px solid rgba(14, 165, 233, 0.15);
    box-shadow: 0 30px 80px rgba(0, 0, 0, 0.5), inset 0 0 40px rgba(14, 165, 233, 0.05);
    overflow: hidden;
    animation: slideUpFade 0.7s cubic-bezier(0.16, 1, 0.3, 1);
    margin-bottom: 40px;
    position: relative;
    flex-shrink: 0;
}

.report-section::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, transparent, #0ea5e9, #38bdf8, transparent);
    opacity: 0.8;
}

@keyframes slideUpFade {
    from { opacity: 0; transform: translateY(40px) scale(0.98); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}

.report-header {
    padding: 24px 32px;
    background: rgba(255, 255, 255, 0.02);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
}

.report-title-area {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #38bdf8;
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.report-title-area svg {
  filter: drop-shadow(0 0 8px rgba(56, 189, 248, 0.5));
}

.header-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid transparent;
  font-family: 'Inter', sans-serif;
  letter-spacing: 0.02em;
}

.action-btn.secondary {
  background: rgba(255, 255, 255, 0.03);
  color: #cbd5e1;
  border-color: rgba(255, 255, 255, 0.1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.action-btn.secondary:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #ffffff;
  border-color: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
}

.action-btn.primary {
  background: linear-gradient(135deg, #0ea5e9, #0284c7);
  color: white;
  box-shadow: 0 6px 20px rgba(14, 165, 233, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(14, 165, 233, 0.4);
}

.action-btn.primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(14, 165, 233, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.3);
  background: linear-gradient(135deg, #38bdf8, #0369a1);
}

.pdf-wrapper {
  padding: 40px 48px;
  background: transparent;
}

.pdf-title-section {
  text-align: center;
  margin-bottom: 40px;
}

.pdf-title-section h2 {
  color: #f8fafc;
  margin-bottom: 24px;
  font-weight: 800;
  font-size: 1.8rem;
  letter-spacing: -0.02em;
  background: linear-gradient(135deg, #ffffff, #94a3b8);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.user-image-preview img {
    height: 180px;
    border-radius: 16px;
    border: 3px solid rgba(56, 189, 248, 0.2);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4), 0 0 20px rgba(14, 165, 233, 0.15);
    transition: transform 0.3s ease;
}

.user-image-preview img:hover {
    transform: scale(1.02);
}

.report-content {
    padding: 0;
    min-height: 300px;
}

/* ── Markdown Excellent Premium Dark Theme ── */
.markdown-body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 1.05rem;
    line-height: 1.8;
    color: #e2e8f0 !important;
    background: transparent !important;
}

:deep(.markdown-body h1),
:deep(.markdown-body h2),
:deep(.markdown-body h3) {
    border-bottom: none;
    color: #f8fafc;
    font-weight: 700;
    line-height: 1.3;
}

:deep(.markdown-body h2) {
    color: #38bdf8;
    margin-top: 2em;
    margin-bottom: 1em;
    padding-bottom: 0.5em;
    border-bottom: 1px solid rgba(56, 189, 248, 0.2);
    font-size: 1.5rem;
    display: flex;
    align-items: center;
    gap: 10px;
}

:deep(.markdown-body h3) {
    color: #e2e8f0;
    font-size: 1.25rem;
    margin-top: 1.8em;
}

:deep(.markdown-body h4) {
    color: #94a3b8;
    font-size: 1.1rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 1.5em;
}

:deep(.markdown-body ul) {
    list-style-type: none;
    padding-left: 0;
}

:deep(.markdown-body li) {
    margin-bottom: 0.8em;
    color: #cbd5e1;
    position: relative;
    padding-left: 24px;
}

:deep(.markdown-body li::before) {
    content: '→';
    position: absolute;
    left: 0;
    top: 0;
    color: #0ea5e9;
    font-weight: bold;
}

:deep(.markdown-body strong) {
    color: #f8fafc;
    font-weight: 600;
}

:deep(.markdown-body p) {
    color: #cbd5e1;
    margin-bottom: 1.2em;
}

:deep(.markdown-body code) {
    background: rgba(56, 189, 248, 0.1);
    padding: 3px 8px;
    border-radius: 6px;
    color: #38bdf8;
    font-size: 0.9em;
    border: 1px solid rgba(56, 189, 248, 0.2);
    font-family: "JetBrains Mono", monospace;
}

:deep(.markdown-body pre) {
    background: #0f172a !important;
    border: 1px solid rgba(56, 189, 248, 0.15);
    border-radius: 12px;
    padding: 20px;
    box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.5);
}

:deep(.markdown-body table) {
    border-collapse: separate;
    border-spacing: 0;
    width: 100%;
    margin: 2em 0;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(.markdown-body th) {
    background: rgba(14, 165, 233, 0.15);
    color: #f8fafc;
    padding: 14px 18px;
    font-weight: 600;
    text-align: left;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

:deep(.markdown-body td) {
    padding: 14px 18px;
    color: #cbd5e1;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    background: rgba(255, 255, 255, 0.02);
}

:deep(.markdown-body tr:last-child td) {
    border-bottom: none;
}

/* Beautiful Blockquote / Alert styling */
:deep(.markdown-body blockquote) {
    margin: 1.5em 0;
    padding: 20px 24px;
    border-left: 4px solid #38bdf8;
    background: linear-gradient(90deg, rgba(14, 165, 233, 0.1) 0%, rgba(14, 165, 233, 0.02) 100%);
    border-radius: 0 12px 12px 0;
    color: #e2e8f0;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

:deep(.markdown-body blockquote p) {
    margin-bottom: 0;
}

:deep(.markdown-body blockquote strong) {
    color: #38bdf8;
}

/* Specific styling for the generated warnings */
:deep(.markdown-body blockquote:has(h3:contains("Disclaimer"))) {
    border-left-color: #f59e0b;
    background: linear-gradient(90deg, rgba(245, 158, 11, 0.1) 0%, rgba(245, 158, 11, 0.02) 100%);
}

:deep(.markdown-body blockquote:has(h3:contains("Disclaimer")) h3) {
    color: #fbbf24;
    margin-top: 0;
}

:deep(.markdown-body hr) {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
    margin: 2.5em 0;
}

/* ══════ Feedback Section ══════ */
.feedback-section {
    padding: 24px 28px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14px;
    border-radius: 0 0 24px 24px;
}

.feedback-section h4 {
    margin: 0;
    color: #94a3b8;
    font-size: 1rem;
    font-weight: 500;
}

.feedback-actions {
    display: flex;
    gap: 12px;
}

.feedback-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 10px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid transparent;
  font-family: 'Inter', sans-serif;
}

.feedback-btn.positive {
  background: rgba(16, 185, 129, 0.1);
  color: #10b981;
  border-color: rgba(16, 185, 129, 0.2);
}

.feedback-btn.positive:hover {
  background: rgba(16, 185, 129, 0.2);
  box-shadow: 0 0 20px rgba(16, 185, 129, 0.1);
}

.feedback-btn.negative {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
  border-color: rgba(239, 68, 68, 0.2);
}

.feedback-btn.negative:hover {
  background: rgba(239, 68, 68, 0.2);
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.1);
}

.success-msg {
    flex-direction: row !important;
    color: #10b981;
    gap: 10px !important;
}

.success-msg h4 {
    color: #10b981 !important;
}

/* ── Responsive ── */
@media (max-width: 768px) {
  .diagnosis-container {
    padding: 20px;
  }

  .upload-card {
    padding: 32px 24px;
  }

  .loading-content {
    padding: 40px 32px;
  }

  .report-header {
    flex-direction: column;
    align-items: stretch;
  }

  .header-actions {
    justify-content: flex-end;
  }

  .feedback-actions {
    flex-direction: column;
    width: 100%;
  }

  .feedback-btn {
    justify-content: center;
  }
}
</style>
