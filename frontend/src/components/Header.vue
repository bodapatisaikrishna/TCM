<script setup>
import axios from "axios";
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const activeIndex = ref('')
const isAuthenticated = ref(false)
const userInfo = ref({
  name: 'Test User',
  avatar: 'https://ui-avatars.com/api/?name=Test+User&background=0ea5e9&color=fff&rounded=true',
})
const isScrolled = ref(false)
const isMobileMenuOpen = ref(false)

const setActiveIndex = () => {
  activeIndex.value = route.path === '/check' ? '3' : '2'
}

const fetchUserInfo = async () => {
  const token = localStorage.getItem('token');
  if (token) {
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    isAuthenticated.value = true;
    const userName = user.name || 'User';
    userInfo.value = {
      name: userName,
      avatar: `https://ui-avatars.com/api/?name=${encodeURIComponent(userName)}&background=0ea5e9&color=fff&rounded=true`,
      role: 'Premium'
    };
  } else {
    isAuthenticated.value = false;
  }
}

const handleSelect = (key) => {
  const routes = {
    1: '/home',
    2: '/home',
    3: '/check'
  }
  if (routes[key]) {
    router.push(routes[key])
    isMobileMenuOpen.value = false
  }
}

const logout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  isAuthenticated.value = false;
  router.push('/login');
}

const handleScroll = () => {
  isScrolled.value = window.scrollY > 50
}

const toggleMobileMenu = () => {
  isMobileMenuOpen.value = !isMobileMenuOpen.value
}

onMounted(() => {
  setActiveIndex()
  fetchUserInfo()
  window.addEventListener('scroll', handleScroll)
})

watch(() => route.path, () => {
  setActiveIndex()
  isMobileMenuOpen.value = false
  fetchUserInfo()
})
</script>

<template>
  <header class="modern-header" :class="{ 'scrolled': isScrolled }">
    <div class="header-container">
      <div class="logo-section" @click="router.push('/home')">
        <div class="logo-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M7 9C7 5.5 9.5 3 12 3C14.5 3 17 5.5 17 9V14C17 17.5 14.5 21 12 21C9.5 21 7 17.5 7 14V9Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 4V16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
      </div>
      <nav class="desktop-nav">
        <div class="nav-items">
          <router-link
              to="/home"
              class="nav-item"
              :class="{ 'active': activeIndex === '2' }"
          >
            <div class="nav-icon">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                <path d="M3 9L12 2L21 9V20C21 20.5304 20.7893 21.0391 20.4142 21.4142C20.0391 21.7893 19.5304 22 19 22H5C4.46957 22 3.96086 21.7893 3.58579 21.4142C3.21071 21.0391 3 20.5304 3 20V9Z"
                      stroke="currentColor" stroke-width="2"/>
                <path d="M9 22V12H15V22" stroke="currentColor" stroke-width="2"/>
              </svg>
            </div>
            <span>Home</span>
          </router-link>
          <router-link
              to="/check"
              class="nav-item"
              :class="{ 'active': activeIndex === '3' }"
          >
            <div class="nav-icon">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                <path d="M9 12L11 14L15 10M21 12C21 16.9706 16.9706 21 12 21C7.02944 21 3 16.9706 3 12C3 7.02944 7.02944 3 12 3C16.9706 3 21 7.02944 21 12Z"
                      stroke="currentColor" stroke-width="2"/>
              </svg>
            </div>
            <span>Diagnosis</span>
          </router-link>
        </div>
      </nav>
      <div class="user-section">
        <div v-if="isAuthenticated" class="user-menu">
          <el-dropdown trigger="click" popper-class="custom-dropdown">
            <div class="user-profile">
              <div class="user-avatar">
                <img :src="userInfo.avatar" :alt="userInfo.name" />
                <div class="user-status"></div>
              </div>
              <div class="user-info">
                <span class="user-name">{{ userInfo.name }}</span>
                <span class="user-role">Premium</span>
              </div>
              <div class="dropdown-arrow">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
                  <path d="M6 9L12 15L18 9" stroke="currentColor" stroke-width="2"/>
                </svg>
              </div>
            </div>
            <template #dropdown>
              <el-dropdown-menu class="custom-dropdown-menu">
                <el-dropdown-item class="dropdown-header">
                  <div class="user-card">
                    <img :src="userInfo.avatar" :alt="userInfo.name" class="user-card-avatar" />
                    <div class="user-card-info">
                      <div class="user-card-name">{{ userInfo.name }}</div>
                      <div class="user-card-email">{{ userInfo.email }}</div>
                    </div>
                  </div>
                </el-dropdown-item>
                <el-dropdown-item divided class="menu-item danger" @click="logout">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                    <path d="M9 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H9M16 17L21 12M21 12L16 7M21 12H9"
                          stroke="currentColor" stroke-width="2"/>
                  </svg>
                  <span>Logout</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
        <div v-else class="auth-buttons">
          <router-link to="/login" class="login-btn">Sign In</router-link>
          <router-link to="/login" class="register-btn">Sign Up</router-link>
        </div>
        <button class="mobile-menu-button" @click="toggleMobileMenu">
          <svg v-if="!isMobileMenuOpen" width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M3 12H21M3 6H21M3 18H21" stroke="currentColor" stroke-width="2"/>
          </svg>
          <svg v-else width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M18 6L6 18M6 6L18 18" stroke="currentColor" stroke-width="2"/>
          </svg>
        </button>
      </div>
    </div>
    <div class="mobile-menu" :class="{ 'open': isMobileMenuOpen }">
      <div class="mobile-nav">
        <router-link
            to="/home"
            class="mobile-nav-item"
            :class="{ 'active': activeIndex === '2' }"
            @click="isMobileMenuOpen = false"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M3 9L12 2L21 9V20C21 20.5304 20.7893 21.0391 20.4142 21.4142C20.0391 21.7893 19.5304 22 19 22H5C4.46957 22 3.96086 21.7893 3.58579 21.4142C3.21071 21.0391 3 20.5304 3 20V9Z"
                  stroke="currentColor" stroke-width="2"/>
            <path d="M9 22V12H15V22" stroke="currentColor" stroke-width="2"/>
          </svg>
          <span>Home</span>
        </router-link>
        <router-link
            to="/check"
            class="mobile-nav-item"
            :class="{ 'active': activeIndex === '3' }"
            @click="isMobileMenuOpen = false"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <path d="M9 12L11 14L15 10M21 12C21 16.9706 16.9706 21 12 21C7.02944 21 3 16.9706 3 12C3 7.02944 7.02944 3 12 3C16.9706 3 21 7.02944 21 12Z"
                  stroke="currentColor" stroke-width="2"/>
          </svg>
          <span>Diagnosis</span>
        </router-link>
        <div v-if="isAuthenticated" class="mobile-user-section">
          <div class="mobile-user-profile">
            <img :src="userInfo.avatar" :alt="userInfo.name" />
            <div class="mobile-user-info">
              <span class="mobile-user-name">{{ userInfo.name }}</span>
              <span class="mobile-user-role">Premium</span>
            </div>
          </div>
          <div class="mobile-user-actions">
            <button class="mobile-action-item" @click="logout">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                <path d="M9 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H9M16 17L21 12M21 12L16 7M21 12H9"
                      stroke="currentColor" stroke-width="2"/>
              </svg>
              <span>Logout</span>
            </button>
          </div>
        </div>
        <div v-else class="mobile-auth">
          <router-link to="/login" class="mobile-login-btn">Sign In</router-link>
        </div>
      </div>
    </div>
  </header>
</template>

<style scoped>
.modern-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: rgba(10, 14, 26, 0.85);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  padding: 0;
}

.modern-header.scrolled {
  background: rgba(10, 14, 26, 0.95);
  backdrop-filter: blur(30px);
  box-shadow: 0 4px 32px rgba(0, 0, 0, 0.4), 0 0 40px rgba(14, 165, 233, 0.05);
}

.header-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

/* ── Logo ── */
.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.logo-section:hover {
  opacity: 0.9;
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #0ea5e9 0%, #06b6d4 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 4px 16px rgba(14, 165, 233, 0.3);
}

.logo-text {
  display: flex;
  flex-direction: column;
}

.logo-title {
  font-size: 1.2rem;
  font-weight: 700;
  color: #f1f5f9;
  line-height: 1.1;
  letter-spacing: -0.02em;
}

.logo-subtitle {
  font-size: 0.7rem;
  color: #38bdf8;
  font-weight: 500;
  line-height: 1;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

/* ── Desktop Nav ── */
.desktop-nav {
  flex: 1;
  display: flex;
  justify-content: center;
}

.nav-items {
  display: flex;
  gap: 4px;
  background: rgba(255, 255, 255, 0.04);
  backdrop-filter: blur(10px);
  border-radius: 14px;
  padding: 5px;
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 10px;
  text-decoration: none;
  color: #94a3b8;
  font-weight: 500;
  font-size: 0.9rem;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.nav-item:hover {
  color: #e2e8f0;
  background: rgba(255, 255, 255, 0.06);
}

.nav-item.active {
  color: white;
  background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
  box-shadow: 0 4px 16px rgba(14, 165, 233, 0.35);
}

.nav-icon {
  display: flex;
  align-items: center;
}

/* ── User Section ── */
.user-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 12px 6px 6px;
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.user-profile:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.12);
}

.user-avatar {
  position: relative;
  width: 34px;
  height: 34px;
}

.user-avatar img {
  width: 100%;
  height: 100%;
  border-radius: 10px;
  object-fit: cover;
}

.user-status {
  position: absolute;
  bottom: -1px;
  right: -1px;
  width: 10px;
  height: 10px;
  background: #10b981;
  border-radius: 50%;
  border: 2px solid #0a0e1a;
}

.user-info {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 0.85rem;
  font-weight: 600;
  color: #e2e8f0;
  line-height: 1.1;
}

.user-role {
  font-size: 0.7rem;
  color: #38bdf8;
  line-height: 1.1;
}

.dropdown-arrow {
  display: flex;
  align-items: center;
  color: #64748b;
  transition: transform 0.3s ease;
}

.user-profile:hover .dropdown-arrow {
  transform: rotate(180deg);
}

/* ── Desktop Auth Buttons ── */
.auth-buttons {
  display: flex;
  align-items: center;
  gap: 12px;
}

.login-btn {
  text-decoration: none;
  color: #94a3b8;
  font-weight: 500;
  font-size: 0.9rem;
  padding: 8px 12px;
  transition: color 0.3s ease;
}

.login-btn:hover {
  color: #e2e8f0;
}

.register-btn {
  text-decoration: none;
  background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
  color: white;
  font-weight: 500;
  font-size: 0.9rem;
  padding: 8px 20px;
  border-radius: 10px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.2);
}

.register-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(14, 165, 233, 0.3);
}

/* ── Mobile Menu Button ── */
.mobile-menu-button {
  display: none;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  color: #94a3b8;
  cursor: pointer;
  transition: all 0.3s ease;
}

.mobile-menu-button:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #e2e8f0;
}

/* ── Mobile Menu ── */
.mobile-menu {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: rgba(10, 14, 26, 0.95);
  backdrop-filter: blur(30px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  transform: translateY(-100%);
  opacity: 0;
  visibility: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.4);
}

.mobile-menu.open {
  transform: translateY(0);
  opacity: 1;
  visibility: visible;
}

.mobile-nav {
  padding: 20px 24px;
}

.mobile-nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  color: #94a3b8;
  text-decoration: none;
  font-weight: 500;
  border-radius: 12px;
  margin-bottom: 6px;
  transition: all 0.3s ease;
}

.mobile-nav-item:hover,
.mobile-nav-item.active {
  background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
  color: white;
  box-shadow: 0 4px 16px rgba(14, 165, 233, 0.3);
}

.mobile-user-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}

.mobile-user-profile {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 12px;
  margin-bottom: 12px;
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.mobile-user-profile img {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  object-fit: cover;
}

.mobile-user-info {
  display: flex;
  flex-direction: column;
}

.mobile-user-name {
  font-weight: 600;
  color: #e2e8f0;
}

.mobile-user-role {
  font-size: 0.8rem;
  color: #38bdf8;
}

.mobile-user-actions {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.mobile-action-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: transparent;
  border: none;
  border-radius: 10px;
  color: #94a3b8;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: left;
  font-size: 0.9rem;
}

.mobile-action-item:hover {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.mobile-auth {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  justify-content: center;
}

.mobile-login-btn {
  width: 100%;
  text-align: center;
  background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
  color: white;
  text-decoration: none;
  font-weight: 600;
  padding: 12px;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(14, 165, 233, 0.2);
}

@media (max-width: 1024px) {
  .desktop-nav {
    display: none;
  }

  .mobile-menu-button {
    display: flex;
  }

  .user-info {
    display: none;
  }

  .logo-text {
    display: none;
  }
}

@media (max-width: 768px) {
  .header-container {
    padding: 0 16px;
    height: 64px;
  }

  .logo-icon {
    width: 36px;
    height: 36px;
  }

  .mobile-nav {
    padding: 16px;
  }
}
</style>

<style>
.custom-dropdown {
  border-radius: 16px !important;
  border: 1px solid rgba(255, 255, 255, 0.08) !important;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5) !important;
  background: rgba(15, 23, 42, 0.95) !important;
  backdrop-filter: blur(25px) !important;
  padding: 8px !important;
  margin-top: 8px !important;
}

.custom-dropdown-menu .el-dropdown-menu__item {
  border-radius: 10px !important;
  margin-bottom: 4px !important;
  padding: 0 !important;
  background: transparent !important;
  color: inherit !important;
  line-height: normal !important;
}

.custom-dropdown-menu .el-dropdown-menu__item:hover {
  background: rgba(14, 165, 233, 0.1) !important;
}

.dropdown-header {
  padding: 14px !important;
  background: transparent !important;
}

.user-card {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-card-avatar {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  object-fit: cover;
}

.user-card-info {
  display: flex;
  flex-direction: column;
}

.user-card-name {
  font-weight: 600;
  color: #e2e8f0;
  font-size: 0.95rem;
}

.user-card-email {
  font-size: 0.8rem;
  color: #64748b;
}

.menu-item {
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  padding: 10px 14px !important;
  color: #94a3b8 !important;
  font-weight: 500 !important;
  cursor: pointer !important;
  transition: all 0.3s ease !important;
}

.menu-item:hover {
  color: #38bdf8 !important;
}

.menu-item.danger {
  color: #ef4444 !important;
}

.menu-item.danger:hover {
  color: #f87171 !important;
  background: rgba(239, 68, 68, 0.1) !important;
}
</style>
