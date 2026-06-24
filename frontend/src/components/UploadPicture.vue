<script setup lang="ts">
import {UploadFilled, Camera, Picture} from '@element-plus/icons-vue'
import { ref, onBeforeUnmount } from 'vue';
import {ElMessage} from 'element-plus'

const emit = defineEmits(["success"])

const mode = ref('upload'); // 'upload' or 'camera'

// --- Upload Logic ---
let e;
let base64String = "";

function PicOnLoad(file) {
  e = file;
  const reader = new FileReader();
  reader.onload = function (event) {
    base64String = event.target?.result as string;
  };
  reader.readAsDataURL(file.raw);
}

async function handleSuccess(event) {
  if (!e || !e.raw) {
    console.error("No file found to upload");
    return;
  }

  setTimeout(() => {
    console.log("Uploaded file:", e.raw);
    emit("success", {success: true, base64: base64String, fileData: e.raw});
  }, 600);
}

// --- Camera Logic ---
const videoRef = ref<HTMLVideoElement | null>(null);
const canvasRef = ref<HTMLCanvasElement | null>(null);
const mediaStream = ref<MediaStream | null>(null);
const capturedImage = ref<string | null>(null);

const startCamera = async () => {
    capturedImage.value = null;
    try {
        mediaStream.value = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } });
        if (videoRef.value) {
            videoRef.value.srcObject = mediaStream.value;
        }
    } catch (err) {
        ElMessage.error("Failed to access camera: " + err.message);
        mode.value = 'upload';
    }
};

const stopCamera = () => {
    if (mediaStream.value) {
        mediaStream.value.getTracks().forEach(track => track.stop());
        mediaStream.value = null;
    }
};

const capturePhoto = () => {
    if (videoRef.value && canvasRef.value) {
        const video = videoRef.value;
        const canvas = canvasRef.value;
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');
        if (ctx) {
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
            capturedImage.value = canvas.toDataURL('image/jpeg');
            stopCamera();
        }
    }
};

const retakePhoto = () => {
    startCamera();
};

const usePhoto = () => {
    if (!capturedImage.value) return;
    
    const arr = capturedImage.value.split(',');
    const mimeMatch = arr[0].match(/:(.*?);/);
    if (!mimeMatch) return;
    const mime = mimeMatch[1];
    const bstr = atob(arr[1]);
    let n = bstr.length;
    const u8arr = new Uint8Array(n);
    while(n--){
        u8arr[n] = bstr.charCodeAt(n);
    }
    const blob = new Blob([u8arr], {type:mime});
    const file = new File([blob], "camera_capture.jpg", { type: "image/jpeg" });
    
    emit("success", {success: true, base64: capturedImage.value, fileData: file});
};

const switchMode = (newMode) => {
    if (newMode === 'upload') {
        stopCamera();
    } else {
        startCamera();
    }
}

onBeforeUnmount(() => {
    stopCamera();
});

</script>

<template>
  <div class="upload-container">
    <div class="mode-switch">
      <button 
        :class="['mode-btn', { active: mode === 'upload' }]" 
        @click="mode = 'upload'; switchMode('upload')"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <path d="M21 15V19C21 20.1046 20.1046 21 19 21H5C3.89543 21 3 20.1046 3 19V15M17 8L12 3L7 8M12 3V15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        Upload File
      </button>
      <button 
        :class="['mode-btn', { active: mode === 'camera' }]" 
        @click="mode = 'camera'; switchMode('camera')"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <path d="M23 19C23 19.5304 22.7893 20.0391 22.4142 20.4142C22.0391 20.7893 21.5304 21 21 21H3C2.46957 21 1.96086 20.7893 1.58579 20.4142C1.21071 20.0391 1 19.5304 1 19V8C1 7.46957 1.21071 6.96086 1.58579 6.58579C1.96086 6.21071 2.46957 6 3 6H7L9 3H15L17 6H21C21.5304 6 22.0391 6.21071 22.4142 6.58579C22.7893 6.96086 23 7.46957 23 8V19Z" stroke="currentColor" stroke-width="2"/>
          <circle cx="12" cy="13" r="4" stroke="currentColor" stroke-width="2"/>
        </svg>
        Live Camera
      </button>
    </div>

    <!-- Upload Mode -->
    <div v-show="mode === 'upload'" class="upload-area">
      <el-upload
          class="upload-demo"
          drag
          multiple
          :on-change="PicOnLoad"
          :http-request="handleSuccess"
          accept=".jpg,.jpeg,.png,.bmp"
          :show-file-list="false"
      >
        <div class="upload-inner">
          <div class="upload-icon-wrapper">
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none">
              <path d="M21 15V19C21 20.1046 20.1046 21 19 21H5C3.89543 21 3 20.1046 3 19V15M17 8L12 3L7 8M12 3V15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="upload-text-primary">
            Drag the file here or <em>click to upload</em>
          </div>
          <div class="upload-text-secondary">
            JPG, JPEG, PNG, BMP supported
          </div>
        </div>
      </el-upload>
    </div>

    <!-- Camera Mode -->
    <div v-if="mode === 'camera'" class="camera-area">
        <div v-show="!capturedImage" class="video-container">
            <video ref="videoRef" autoplay playsinline></video>
            <button class="capture-btn" @click="capturePhoto">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                <circle cx="12" cy="12" r="6" fill="currentColor"/>
              </svg>
              Capture
            </button>
        </div>
        
        <div v-show="capturedImage" class="preview-container">
            <img :src="capturedImage" alt="Captured tongue" />
            <div class="action-btns">
                <button class="cam-btn secondary" @click="retakePhoto">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                    <path d="M1 4V10H7M23 20V14H17M20.49 9A9 9 0 005.64 5.64L1 10M23 14L18.36 18.36A9 9 0 013.51 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                  </svg>
                  Retake
                </button>
                <button class="cam-btn primary" @click="usePhoto">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                    <path d="M20 6L9 17L4 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                  </svg>
                  Use This Photo
                </button>
            </div>
        </div>
        
        <canvas ref="canvasRef" style="display: none;"></canvas>
    </div>
  </div>
</template>

<style scoped>
.upload-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 20px;
    width: 100%;
}

/* ── Mode Switch ── */
.mode-switch {
    display: flex;
    gap: 4px;
    background: rgba(255, 255, 255, 0.04);
    border-radius: 12px;
    padding: 4px;
    border: 1px solid rgba(255, 255, 255, 0.06);
}

.mode-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 20px;
    border: none;
    border-radius: 9px;
    background: transparent;
    color: #64748b;
    font-size: 0.85rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s ease;
    font-family: 'Inter', sans-serif;
}

.mode-btn.active {
    background: rgba(14, 165, 233, 0.15);
    color: #38bdf8;
    box-shadow: 0 2px 8px rgba(14, 165, 233, 0.1);
}

.mode-btn:hover:not(.active) {
    color: #94a3b8;
    background: rgba(255, 255, 255, 0.03);
}

/* ── Upload Area ── */
.upload-area {
  width: 100%;
  max-width: 420px;
}

.upload-demo {
  width: 100%;
}

:deep(.el-upload) {
  width: 100%;
}

:deep(.el-upload-dragger) {
  background: rgba(14, 165, 233, 0.04) !important;
  border: 2px dashed rgba(14, 165, 233, 0.25) !important;
  border-radius: 16px !important;
  color: #94a3b8;
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease !important;
  padding: 0 !important;
}

:deep(.el-upload-dragger:hover) {
  border-color: rgba(14, 165, 233, 0.5) !important;
  background: rgba(14, 165, 233, 0.08) !important;
  box-shadow: 0 0 30px rgba(14, 165, 233, 0.08);
}

.upload-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.upload-icon-wrapper {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: rgba(14, 165, 233, 0.1);
  border: 1px solid rgba(14, 165, 233, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #38bdf8;
}

.upload-text-primary {
  font-size: 0.9rem;
  color: #94a3b8;
  font-weight: 500;
}

.upload-text-primary em {
  color: #38bdf8;
  font-style: normal;
  cursor: pointer;
}

.upload-text-secondary {
  font-size: 0.75rem;
  color: #475569;
}

/* ── Camera Area ── */
.camera-area {
    width: 420px;
    max-width: 100%;
    height: 300px;
    background: rgba(0, 0, 0, 0.4);
    border-radius: 16px;
    overflow: hidden;
    position: relative;
    display: flex;
    justify-content: center;
    align-items: center;
    border: 1px solid rgba(255, 255, 255, 0.06);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.video-container, .preview-container {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    position: relative;
}

video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform: scaleX(-1);
}

.preview-container img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transform: scaleX(-1);
}

.capture-btn {
    position: absolute;
    bottom: 20px;
    z-index: 10;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 24px;
    background: linear-gradient(135deg, #0ea5e9, #0284c7);
    border: none;
    border-radius: 12px;
    color: white;
    font-weight: 600;
    font-size: 0.9rem;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 4px 16px rgba(14, 165, 233, 0.4);
    font-family: 'Inter', sans-serif;
}

.capture-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(14, 165, 233, 0.5);
}

.action-btns {
    position: absolute;
    bottom: 20px;
    display: flex;
    gap: 10px;
    z-index: 10;
}

.cam-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 10px 20px;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.85rem;
    cursor: pointer;
    transition: all 0.3s ease;
    font-family: 'Inter', sans-serif;
}

.cam-btn.secondary {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    color: white;
    border: 1px solid rgba(255, 255, 255, 0.2);
}

.cam-btn.secondary:hover {
    background: rgba(255, 255, 255, 0.2);
}

.cam-btn.primary {
    background: linear-gradient(135deg, #10b981, #059669);
    color: white;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.cam-btn.primary:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
}
</style>
