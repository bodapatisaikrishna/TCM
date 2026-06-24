<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import axios from 'axios';

const router = useRouter();
const isLogin = ref(true); // Toggle between login and register
const loading = ref(false);

const formData = ref({
  email: '',
  password: '',
  name: ''
});

const toggleMode = () => {
  isLogin.value = !isLogin.value;
  formData.value.password = '';
  formData.value.name = '';
};

const handleSubmit = async () => {
  if (!formData.value.email || !formData.value.password) {
    ElMessage.warning('Please fill in all required fields');
    return;
  }

  loading.value = true;
  
  try {
    // Simulated API call - replace with actual backend integration
    setTimeout(() => {
        // Mock successful login/register
        localStorage.setItem('token', 'mock_token_12345');
        localStorage.setItem('user', JSON.stringify({
            name: isLogin.value ? 'Test User' : formData.value.name || 'New User',
            email: formData.value.email
        }));
        
        ElMessage.success(isLogin.value ? 'Successfully logged in!' : 'Account created successfully!');
        loading.value = false;
        
        // Redirect to diagnosis page
        router.push('/check');
        // Small delay then reload to update header state
        setTimeout(() => window.location.reload(), 100);
    }, 1500);
    
  } catch (error) {
    ElMessage.error(error.message || 'An error occurred');
    loading.value = false;
  }
};
</script>

<template>
  <div class="auth-page">
    <!-- Animated Background matches Home.vue -->
    <div class="bg-decorations">
      <div class="grid-overlay"></div>
      <div class="glow-orb orb-1"></div>
      <div class="glow-orb orb-2"></div>
      <div class="particles">
        <div class="particle" v-for="n in 15" :key="n" :style="{
          left: Math.random() * 100 + '%',
          top: Math.random() * 100 + '%',
          animationDelay: Math.random() * 5 + 's',
          animationDuration: (3 + Math.random() * 4) + 's',
          width: (2 + Math.random() * 3) + 'px',
          height: (2 + Math.random() * 3) + 'px',
        }"></div>
      </div>
    </div>

    <div class="auth-container">
      <div class="auth-card">
        <div class="auth-header">
          <div class="logo-icon-large">
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none">
              <path d="M7 9C7 5.5 9.5 3 12 3C14.5 3 17 5.5 17 9V14C17 17.5 14.5 21 12 21C9.5 21 7 17.5 7 14V9Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M12 4V16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
          <h2>{{ isLogin ? 'Welcome Back' : 'Create Account' }}</h2>
          <p>{{ isLogin ? 'Sign in to access your diagnosis history' : 'Join TongueKit AI for advanced TCM analysis' }}</p>
        </div>

        <form class="auth-form" @submit.prevent="handleSubmit">
          <div v-if="!isLogin" class="input-group">
            <label>Full Name</label>
            <div class="input-wrapper">
              <div class="input-icon">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                  <path d="M20 21V19C20 17.9391 19.5786 16.9217 18.8284 16.1716C18.0783 15.4214 17.0609 15 16 15H8C6.93913 15 5.92172 15.4214 5.17157 16.1716C4.42143 16.9217 4 17.9391 4 19V21M16 7C16 9.20914 14.2091 11 12 11C9.79086 11 8 9.20914 8 7C8 4.79086 9.79086 3 12 3C14.2091 3 16 4.79086 16 7Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <input type="text" v-model="formData.name" placeholder="John Doe" :required="!isLogin" />
            </div>
          </div>

          <div class="input-group">
            <label>Email Address</label>
            <div class="input-wrapper">
              <div class="input-icon">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                  <path d="M3 8L10.89 13.26C11.2187 13.4793 11.6049 13.5963 12 13.5963C12.3951 13.5963 12.7813 13.4793 13.11 13.26L21 8M5 19H19C20.1046 19 21 18.1046 21 17V7C21 5.89543 20.1046 5 19 5H5C3.89543 5 3 5.89543 3 7V17C3 18.1046 3.89543 19 5 19Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <input type="email" v-model="formData.email" placeholder="you@example.com" required />
            </div>
          </div>

          <div class="input-group">
            <label>Password</label>
            <div class="input-wrapper">
              <div class="input-icon">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                  <path d="M12 15V17M6 11V7C6 5.4087 6.63214 3.88258 7.75736 2.75736C8.88258 1.63214 10.4087 1 12 1C13.5913 1 15.1174 1.63214 16.2426 2.75736C17.3679 3.88258 18 5.4087 18 7V11M5 11H19C20.1046 11 21 11.8954 21 13V20C21 21.1046 20.1046 22 19 22H5C3.89543 22 3 21.1046 3 20V13C3 11.8954 3.89543 11 5 11Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <input type="password" v-model="formData.password" placeholder="••••••••" required />
            </div>
          </div>

          <div v-if="isLogin" class="forgot-password">
            <a href="#">Forgot password?</a>
          </div>

          <button type="submit" class="submit-btn" :disabled="loading">
            <span v-if="!loading">{{ isLogin ? 'Sign In' : 'Create Account' }}</span>
            <div v-else class="btn-spinner"></div>
          </button>
        </form>

        <div class="auth-footer">
          <p>
            {{ isLogin ? "Don't have an account?" : "Already have an account?" }}
            <a href="#" @click.prevent="toggleMode">{{ isLogin ? 'Sign Up' : 'Sign In' }}</a>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: calc(100vh - 72px);
  background: #0a0e1a;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

/* ── Background ── */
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
  width: 400px;
  height: 400px;
  background: radial-gradient(circle, rgba(14, 165, 233, 0.15) 0%, transparent 70%);
  top: 10%;
  left: -100px;
  animation: orbFloat 10s ease-in-out infinite;
}

.orb-2 {
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(6, 182, 212, 0.1) 0%, transparent 70%);
  bottom: -100px;
  right: -100px;
  animation: orbFloat 12s ease-in-out infinite reverse;
}

.particle {
  position: absolute;
  background: rgba(56, 189, 248, 0.4);
  border-radius: 50%;
  animation: particleFloat linear infinite;
}

@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(20px, -20px) scale(1.05); }
}

@keyframes particleFloat {
  0% { opacity: 0; transform: translateY(0) scale(0); }
  10% { opacity: 1; transform: translateY(0) scale(1); }
  90% { opacity: 1; }
  100% { opacity: 0; transform: translateY(-100px) scale(0); }
}

/* ── Auth Card ── */
.auth-container {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 440px;
  padding: 20px;
  animation: slideUp 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}

.auth-card {
  background: rgba(15, 23, 42, 0.6);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 24px;
  padding: 40px;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.4), 0 0 40px rgba(14, 165, 233, 0.05);
}

.auth-header {
  text-align: center;
  margin-bottom: 32px;
}

.logo-icon-large {
  width: 64px;
  height: 64px;
  background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 100%);
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin: 0 auto 20px;
  box-shadow: 0 8px 24px rgba(14, 165, 233, 0.3);
}

.auth-header h2 {
  font-size: 1.75rem;
  font-weight: 700;
  color: #f1f5f9;
  margin-bottom: 8px;
}

.auth-header p {
  color: #94a3b8;
  font-size: 0.95rem;
}

/* ── Form Inputs ── */
.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.input-group label {
  font-size: 0.85rem;
  font-weight: 500;
  color: #cbd5e1;
  padding-left: 2px;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 14px;
  color: #64748b;
  display: flex;
  align-items: center;
  pointer-events: none;
}

.input-wrapper input {
  width: 100%;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 14px 14px 14px 42px;
  color: #f1f5f9;
  font-family: 'Inter', sans-serif;
  font-size: 0.95rem;
  transition: all 0.3s ease;
  outline: none;
}

.input-wrapper input::placeholder {
  color: #475569;
}

.input-wrapper input:focus {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(14, 165, 233, 0.4);
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.1);
}

.input-wrapper input:focus + .input-icon {
  color: #0ea5e9;
}

.forgot-password {
  text-align: right;
  margin-top: -8px;
}

.forgot-password a {
  color: #38bdf8;
  font-size: 0.85rem;
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s;
}

.forgot-password a:hover {
  text-decoration: underline;
  color: #7dd3fc;
}

/* ── Submit Button ── */
.submit-btn {
  background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 16px;
  font-size: 1rem;
  font-weight: 600;
  font-family: 'Inter', sans-serif;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 24px rgba(14, 165, 233, 0.3);
  margin-top: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 52px;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 12px 32px rgba(14, 165, 233, 0.4);
}

.submit-btn:active:not(:disabled) {
  transform: translateY(0);
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-spinner {
  width: 24px;
  height: 24px;
  border: 3px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  border-top-color: white;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ── Footer ── */
.auth-footer {
  margin-top: 32px;
  text-align: center;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  padding-top: 24px;
}

.auth-footer p {
  color: #94a3b8;
  font-size: 0.95rem;
}

.auth-footer a {
  color: #38bdf8;
  font-weight: 600;
  text-decoration: none;
  margin-left: 4px;
  transition: color 0.2s;
}

.auth-footer a:hover {
  color: #7dd3fc;
  text-decoration: underline;
}

/* ── Responsive ── */
@media (max-width: 480px) {
  .auth-card {
    padding: 32px 24px;
  }
}
</style>
