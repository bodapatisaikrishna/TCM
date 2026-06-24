<template>
  <div class="back_ground">
    <div class="top-bar">
    </div>
    <div class="center-container">
      <div class="container">
        <div class="form-box">
          <div class="login-box">
            <h1>login</h1>
            <loginBlock/>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import loginBlock from '@/components/Loginblock.vue';
import {ref} from 'vue'

let loading_tip = ref(false)

</script>

<style scoped>
.top-bar {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000;
}

.center-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  width: 100%;
  background: linear-gradient(200deg, #f3e7e9, #cddffa);
}

.back_ground {
  overflow: hidden;
}

.container {
  background-color: transparent; /* Changed to transparent as we only show the form box now */
  width: 320px; /* Reduced width to fit just the form */
  height: 500px;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
}

.form-box {
  background-color: #d3b7d8;
  width: 320px;
  height: 500px;
  border-radius: 5px;
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2;
}

.login-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

h1 {
  text-align: center;
  margin-bottom: 25px;
  text-transform: uppercase;
  color: #fff;
  letter-spacing: 5px;
}
</style>