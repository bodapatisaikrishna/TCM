<script setup>
import { ref, onMounted } from 'vue';

const isLoaded = ref(false);

onMounted(() => {
  setTimeout(() => {
    isLoaded.value = true;
  }, 100);
});
</script>

<template>
  <div class="back-ground">
    <!-- Animated Background -->
    <div class="bg-decorations">
      <div class="grid-overlay"></div>
      <div class="glow-orb orb-1"></div>
      <div class="glow-orb orb-2"></div>
      <div class="glow-orb orb-3"></div>
      <div class="particles">
        <div class="particle" v-for="n in 20" :key="n" :style="{
          left: Math.random() * 100 + '%',
          top: Math.random() * 100 + '%',
          animationDelay: Math.random() * 6 + 's',
          animationDuration: (3 + Math.random() * 4) + 's',
          width: (2 + Math.random() * 3) + 'px',
          height: (2 + Math.random() * 3) + 'px',
        }"></div>
      </div>
    </div>

    <section class="main-section">
      <div class="container">
        <el-row :gutter="40">
          <el-col :xs="24" :lg="14">
            <div class="hero-content" :class="{ 'loaded': isLoaded }">
              <div class="hero-badge">
                <span class="badge-dot"></span>
                <span>AI-Powered TCM Diagnosis</span>
              </div>

              <h1 class="gradient-title">
                <span class="title-line">Intelligent</span>
                <span class="title-line highlight">Tongue Diagnosis</span>
                <span class="title-line">System</span>
              </h1>

              <p class="subtitle">
                Experience the future of Traditional Chinese Medicine with our cutting-edge AI technology.
                Get instant, accurate tongue diagnosis and personalized health insights powered by deep learning.
              </p>

              <div class="feature-tags">
                <span class="tag">
                  <span class="tag-icon"></span>
                  AI-Powered
                </span>
                <span class="tag">
                  <span class="tag-icon"></span>
                  Instant Results
                </span>
                <span class="tag">
                  <span class="tag-icon"></span>
                  TCM Integration
                </span>
              </div>

              <div class="cta-section">
                <router-link to="/check" class="cta-button primary">
                  <span class="button-text">Start Diagnosis</span>
                  <div class="button-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                      <path d="M5 12H19M19 12L13 6M19 12L13 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                  </div>
                  <div class="button-glow"></div>
                </router-link>
              </div>
            </div>
          </el-col>

          <el-col :xs="24" :lg="10">
            <div class="card-group" :class="{ 'loaded': isLoaded }">
              <!-- Featured Card -->
              <div class="featured-card">
                <div class="card-shine"></div>
                <div class="card-header">
                  <div class="card-icon featured">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                      <!-- A tongue sticking out icon: an arch at the top and a rounded bottom, with a middle line -->
                      <path d="M7 9C7 5.5 9.5 3 12 3C14.5 3 17 5.5 17 9V14C17 17.5 14.5 21 12 21C9.5 21 7 17.5 7 14V9Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      <path d="M12 4V16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                  </div>
                  <div class="card-badge">Featured</div>
                </div>
                <h3>AI Tongue Analysis</h3>
                <p>Advanced deep learning algorithms analyze tongue characteristics with high accuracy, providing comprehensive TCM diagnosis in seconds.</p>

              </div>

              <!-- Feature Cards Row -->
              <div class="feature-cards-row">
                <div class="feature-card">
                  <div class="card-content">
                    <div class="card-icon-sm">
                      <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
                        <path d="M9 12L11 14L15 10M21 12C21 16.9706 16.9706 21 12 21C7.02944 21 3 16.9706 3 12C3 7.02944 7.02944 3 12 3C16.9706 3 21 7.02944 21 12Z"
                              stroke="currentColor" stroke-width="2"/>
                      </svg>
                    </div>
                    <h3>Health Tracking</h3>
                    <p>Monitor your health with detailed reports and historical tracking.</p>
                    <div class="card-features">
                      <span class="feature-item">📊 Reports</span>
                      <span class="feature-item">📈 Tracking</span>
                    </div>
                  </div>
                </div>

                <div class="feature-card">
                  <div class="card-content">
                    <div class="card-icon-sm">
                      <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
                        <path d="M17 21V19C17 17.9391 16.5786 16.9217 15.8284 16.1716C15.0783 15.4214 14.0609 15 13 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21M13 7C13 9.20914 11.2091 11 9 11C6.79086 11 5 9.20914 5 7C5 4.79086 6.79086 3 9 3C11.2091 3 13 4.79086 13 7Z"
                              stroke="currentColor" stroke-width="2"/>
                      </svg>
                    </div>
                    <h3>Expert Insights</h3>
                    <p>Connect with certified TCM practitioners for detailed guidance.</p>
                    <div class="card-features">
                      <span class="feature-item">👨‍⚕️ Experts</span>
                      <span class="feature-item">💬 Chat</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>
    </section>
  </div>
</template>

<style scoped>
.back-ground {
  background: #0a0e1a;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
}

/* ── Animated Background ── */
.bg-decorations {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}

.grid-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
  background-size: 60px 60px;
  mask-image: radial-gradient(ellipse at center, black 0%, transparent 80%);
  -webkit-mask-image: radial-gradient(ellipse at center, black 0%, transparent 80%);
}

.glow-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.4;
}

.orb-1 {
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(14, 165, 233, 0.15) 0%, transparent 70%);
  top: -150px;
  right: -100px;
  animation: orbFloat 12s ease-in-out infinite;
}

.orb-2 {
  width: 400px;
  height: 400px;
  background: radial-gradient(circle, rgba(6, 182, 212, 0.1) 0%, transparent 70%);
  bottom: -100px;
  left: -100px;
  animation: orbFloat 10s ease-in-out infinite reverse;
}

.orb-3 {
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(14, 165, 233, 0.08) 0%, transparent 70%);
  top: 40%;
  left: 50%;
  animation: orbFloat 15s ease-in-out infinite;
}

.particle {
  position: absolute;
  background: rgba(56, 189, 248, 0.4);
  border-radius: 50%;
  animation: particleFloat linear infinite;
}

@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -30px) scale(1.05); }
  66% { transform: translate(-20px, 20px) scale(0.95); }
}

@keyframes particleFloat {
  0% { opacity: 0; transform: translateY(0) scale(0); }
  10% { opacity: 1; transform: translateY(0) scale(1); }
  90% { opacity: 1; }
  100% { opacity: 0; transform: translateY(-100px) scale(0); }
}

/* ── Main Section ── */
.main-section {
  position: relative;
  z-index: 2;
  padding: 80px 0 100px;
  min-height: calc(100vh - 72px);
  display: flex;
  align-items: center;
}

.container {
  max-width: 1400px;
  padding: 0 24px;
  margin: 0 auto;
  width: 100%;
}

/* ── Hero Content ── */
.hero-content {
  padding-right: 20px;
  opacity: 0;
  transform: translateY(40px);
  transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.hero-content.loaded {
  opacity: 1;
  transform: translateY(0);
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 8px 18px;
  background: rgba(14, 165, 233, 0.1);
  border-radius: 50px;
  color: #38bdf8;
  font-size: 0.85rem;
  font-weight: 600;
  margin-bottom: 28px;
  border: 1px solid rgba(14, 165, 233, 0.2);
}

.badge-dot {
  width: 8px;
  height: 8px;
  background: #0ea5e9;
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
  box-shadow: 0 0 8px rgba(14, 165, 233, 0.6);
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(0.8); }
}

.gradient-title {
  font-size: 4rem;
  line-height: 1.05;
  margin-bottom: 28px;
  font-weight: 800;
  color: #f1f5f9;
  letter-spacing: -0.03em;
}

.title-line {
  display: block;
}

.title-line.highlight {
  background: linear-gradient(135deg, #38bdf8 0%, #0ea5e9 40%, #06b6d4 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 30px rgba(14, 165, 233, 0.3));
}

.subtitle {
  color: #94a3b8;
  font-size: 1.15rem;
  line-height: 1.7;
  margin-bottom: 32px;
  max-width: 550px;
  font-weight: 400;
}

/* ── Feature Tags ── */
.feature-tags {
  display: flex;
  gap: 10px;
  margin-bottom: 40px;
  flex-wrap: wrap;
}

.tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 25px;
  color: #cbd5e1;
  font-size: 0.85rem;
  font-weight: 500;
  border: 1px solid rgba(255, 255, 255, 0.06);
  transition: all 0.3s ease;
}

.tag:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.12);
  transform: translateY(-1px);
}

.tag-icon {
  font-size: 0.9rem;
}

/* ── CTA Button ── */
.cta-section {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.cta-button {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  padding: 16px 36px;
  border-radius: 14px;
  text-decoration: none;
  font-weight: 600;
  font-size: 1rem;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  border: none;
  cursor: pointer;
}

.cta-button.primary {
  background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 50%, #0284c7 100%);
  color: white;
  box-shadow: 0 8px 32px rgba(14, 165, 233, 0.35), 0 0 60px rgba(14, 165, 233, 0.1);
}

.cta-button:hover {
  transform: translateY(-3px);
}

.cta-button.primary:hover {
  box-shadow: 0 12px 40px rgba(14, 165, 233, 0.5), 0 0 80px rgba(14, 165, 233, 0.15);
}

.button-glow {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 200%;
  height: 200%;
  transform: translate(-50%, -50%);
  background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 60%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.cta-button:hover .button-glow {
  opacity: 1;
}

.button-icon {
  transition: transform 0.3s ease;
  display: flex;
  align-items: center;
}

.cta-button:hover .button-icon {
  transform: translateX(4px);
}

/* ── Cards ── */
.card-group {
  display: grid;
  gap: 20px;
  opacity: 0;
  transform: translateX(40px);
  transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1) 0.2s;
}

.card-group.loaded {
  opacity: 1;
  transform: translateX(0);
}

/* Featured Card */
.featured-card {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  padding: 32px;
  border: 1px solid rgba(255, 255, 255, 0.06);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.card-shine {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: conic-gradient(from 0deg, transparent, rgba(14, 165, 233, 0.03), transparent 30%);
  animation: cardShine 8s linear infinite;
}

@keyframes cardShine {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.featured-card:hover {
  transform: translateY(-6px);
  border-color: rgba(14, 165, 233, 0.2);
  box-shadow: 0 30px 80px rgba(0, 0, 0, 0.4), 0 0 40px rgba(14, 165, 233, 0.08);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  position: relative;
  z-index: 1;
}

.card-icon.featured {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 100%);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 8px 24px rgba(14, 165, 233, 0.3);
}

.card-badge {
  padding: 4px 12px;
  background: rgba(14, 165, 233, 0.1);
  color: #38bdf8;
  border-radius: 10px;
  font-size: 0.75rem;
  font-weight: 700;
  border: 1px solid rgba(14, 165, 233, 0.2);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.featured-card h3 {
  color: #f1f5f9;
  font-size: 1.5rem;
  margin-bottom: 12px;
  font-weight: 700;
  position: relative;
  z-index: 1;
}

.featured-card p {
  color: #94a3b8;
  line-height: 1.6;
  font-size: 0.95rem;
  margin-bottom: 24px;
  position: relative;
  z-index: 1;
}


/* Feature Cards Row */
.feature-cards-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.feature-card {
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 20px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
}

.feature-card:hover {
  transform: translateY(-4px);
  border-color: rgba(14, 165, 233, 0.15);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.3);
}

.card-content {
  padding: 24px;
}

.card-icon-sm {
  width: 48px;
  height: 48px;
  background: rgba(14, 165, 233, 0.1);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  color: #38bdf8;
  border: 1px solid rgba(14, 165, 233, 0.15);
}

.feature-card h3 {
  color: #e2e8f0;
  font-size: 1.15rem;
  margin-bottom: 8px;
  font-weight: 600;
}

.feature-card p {
  color: #64748b;
  line-height: 1.5;
  font-size: 0.85rem;
  margin-bottom: 16px;
}

.card-features {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.feature-item {
  padding: 4px 10px;
  background: rgba(14, 165, 233, 0.08);
  color: #38bdf8;
  border-radius: 8px;
  font-size: 0.75rem;
  font-weight: 600;
  border: 1px solid rgba(14, 165, 233, 0.12);
}

/* ── Responsive ── */
@media (max-width: 1024px) {
  .gradient-title {
    font-size: 3rem;
  }

  .hero-content {
    padding-right: 0;
    margin-bottom: 60px;
  }

  .container {
    padding: 0 20px;
  }
}

@media (max-width: 768px) {
  .gradient-title {
    font-size: 2.5rem;
  }

  .main-section {
    padding: 40px 0 60px;
  }

  .cta-section {
    flex-direction: column;
    align-items: stretch;
  }

  .cta-button {
    justify-content: center;
  }

  .feature-tags {
    justify-content: flex-start;
  }

  .feature-cards-row {
    grid-template-columns: 1fr;
  }


}

@media (max-width: 480px) {
  .gradient-title {
    font-size: 2rem;
  }

  .subtitle {
    font-size: 1rem;
  }

  .container {
    padding: 0 16px;
  }

  .featured-card,
  .card-content {
    padding: 20px;
  }
}
</style>
