<script lang="ts" setup>
import { nextTick, onMounted, ref } from 'vue';
import DiagnosisProcessor from "@/components/DiagnosisProcessor.vue";
import axios from "axios";

const activeItem = ref<string | null | number>(null);
const items = ref([]);
const newItemLabel = ref('');
let itemIdCounter = 10000000;
const currentSessionData = ref(null);

const handleItemClick = async (id: string | number) => {
  await nextTick();
  console.log(`Selected ID: ${id}`);
  
  const selectedItem = items.value.find(item => item.id === id);
  if (selectedItem && selectedItem.temp) {
    activeItem.value = id;
    currentSessionData.value = null;
    return;
  }

  axios.get("/api/model/record/" + id, {
    headers: {
      'Authorization': 'Bearer ' + localStorage.getItem('token')
    }, timeout: 20000
  }).then(res => {
    const records = res.data.data.records;
    
    const imageRecord = records.find(r => r.role === 1 && r.content.length > 500);
    const image = imageRecord ? imageRecord.content : '';

    const aiRecords = records.filter(r => r.role === 0);
    const lastAiRecord = aiRecords.length > 0 ? aiRecords[aiRecords.length - 1] : null;
    const text = lastAiRecord ? lastAiRecord.content : '';

    currentSessionData.value = {
        image: image,
        text: text
    };
    
    activeItem.value = id;
  }).catch(error => {
    console.error(error);
  })

};

const handleUpdateSession = (newId) => {
    console.log("New Session ID created:", newId);
    
    if (activeItem.value && typeof activeItem.value === 'number' && activeItem.value >= 10000000) {
        const itemIndex = items.value.findIndex(item => item.id === activeItem.value);
        if (itemIndex !== -1) {
            items.value[itemIndex].id = newId;
            items.value[itemIndex].temp = false;
            activeItem.value = newId;
        }
    } else {
        fetchSessions();
    }
};

const addItem = () => {
  if (!newItemLabel.value.trim()) {
    return;
  }
  const newItemId = ++itemIdCounter;
  items.value.push({
    id: newItemId,
    label: newItemLabel.value.trim(),
    temp: true
  });
  handleItemClick(newItemId);
  newItemLabel.value = '';
};

const formatData = (data: any) => {
  return data.map(item => {
    return {
      id: item.session_id,
      label: item.name,
      temp: false
    }
  })
}

const fetchSessions = () => {
    axios.get("/api/model/session", {
    headers: {
      'Authorization': 'Bearer ' + localStorage.getItem('token')
    }, timeout: 40000
  }).then(res => {
    console.log("Init Data", res.data.data)
    items.value = formatData(res.data.data)
  }).catch(error => {
    console.log(error);
  })
}

onMounted(() => {
  fetchSessions();
});

const handleKeyDown = (event: KeyboardEvent) => {
  if (event.key === 'Enter') {
    addItem();
  }
};
</script>

<template>
  <div class="back-ground">
    <div class="content">
      <div class="sidebar-container">
        <div class="sidebar-header">
          <div class="sidebar-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M19 3H5C3.89543 3 3 3.89543 3 5V19C3 20.1046 3.89543 21 5 21H19C20.1046 21 21 20.1046 21 19V5C21 3.89543 20.1046 3 19 3Z" stroke="currentColor" stroke-width="2"/>
              <path d="M3 9H21M9 21V9" stroke="currentColor" stroke-width="2"/>
            </svg>
            <span>Sessions</span>
          </div>
        </div>
        <div class="sidebar-input-row">
          <input 
            v-model="newItemLabel" 
            placeholder="New diagnosis name..." 
            @keydown="handleKeyDown"
            class="sidebar-input"
          />
          <button class="sidebar-add-btn" @click="addItem">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M12 5V19M5 12H19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
        <div class="sidebar-list">
          <div
              v-for="item in items"
              :key="item.id"
              :class="['sidebar-item', { active: activeItem === item.id }]"
              @click="handleItemClick(item.id)"
          >
            <div class="item-icon">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <path d="M9 12L11 14L15 10M21 12C21 16.9706 16.9706 21 12 21C7.02944 21 3 16.9706 3 12C3 7.02944 7.02944 3 12 3C16.9706 3 21 7.02944 21 12Z" stroke="currentColor" stroke-width="2"/>
              </svg>
            </div>
            <span class="item-label">{{ item.label }}</span>
          </div>
          <div v-if="items.length === 0" class="sidebar-empty">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" opacity="0.3">
              <path d="M12 2L15.09 8.26L22 9L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9L8.91 8.26L12 2Z" stroke="currentColor" stroke-width="1.5"/>
            </svg>
            <p>No sessions yet</p>
            <p class="sidebar-empty-sub">Create a new diagnosis above</p>
          </div>
        </div>
      </div>
      <div class="main-container">
        <DiagnosisProcessor 
            :sessionData="currentSessionData" 
            @update-session="handleUpdateSession" 
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.back-ground {
  background: #0a0e1a;
  height: calc(100vh - 72px);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.content {
  display: flex;
  flex: 1;
  min-height: 0;
}

/* ── Sidebar ── */
.sidebar-container {
  width: 280px;
  height: 100%;
  background: rgba(255, 255, 255, 0.02);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  padding: 16px;
  display: flex;
  flex-direction: column;
  z-index: 3;
}

.sidebar-header {
  margin-bottom: 16px;
}

.sidebar-title {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #64748b;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  padding: 0 4px;
}

.sidebar-input-row {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.sidebar-input {
  flex: 1;
  padding: 10px 14px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  color: #e2e8f0;
  font-size: 0.85rem;
  font-family: 'Inter', sans-serif;
  outline: none;
  transition: all 0.3s ease;
}

.sidebar-input::placeholder {
  color: #475569;
}

.sidebar-input:focus {
  border-color: rgba(14, 165, 233, 0.4);
  background: rgba(255, 255, 255, 0.06);
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.1);
}

.sidebar-add-btn {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0ea5e9, #0284c7);
  border: none;
  border-radius: 10px;
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
}

.sidebar-add-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(14, 165, 233, 0.4);
}

.sidebar-add-btn:active {
  transform: translateY(0);
}

/* ── Sidebar List ── */
.sidebar-list {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow-y: auto;
  padding-right: 4px;
}

.sidebar-item {
  background: rgba(255, 255, 255, 0.02);
  padding: 12px 14px;
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.25s ease;
  color: #94a3b8;
  border: 1px solid transparent;
}

.sidebar-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #e2e8f0;
  border-color: rgba(255, 255, 255, 0.06);
}

.sidebar-item.active {
  background: rgba(14, 165, 233, 0.1);
  color: #38bdf8;
  border-color: rgba(14, 165, 233, 0.2);
  box-shadow: 0 0 20px rgba(14, 165, 233, 0.08);
}

.sidebar-item.active .item-icon {
  color: #0ea5e9;
}

.item-icon {
  display: flex;
  align-items: center;
  color: #475569;
  flex-shrink: 0;
  transition: color 0.25s ease;
}

.item-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: #475569;
  text-align: center;
  gap: 8px;
  flex: 1;
}

.sidebar-empty p {
  font-size: 0.85rem;
  font-weight: 500;
}

.sidebar-empty-sub {
  font-size: 0.75rem !important;
  color: #334155 !important;
}

/* ── Main Container ── */
.main-container {
  flex: 1;
  padding: 0;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  min-height: 0;
  background: transparent;
}

/* ── Responsive ── */
@media (max-width: 768px) {
  .sidebar-container {
    width: 240px;
    padding: 12px;
  }
}

@media (max-width: 640px) {
  .content {
    flex-direction: column;
  }

  .sidebar-container {
    width: 100%;
    height: auto;
    max-height: 200px;
    border-right: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }
}
</style>
