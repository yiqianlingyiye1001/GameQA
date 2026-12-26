<template>
  <header class="app-header" :class="{ 'header-hidden': !visible }">
    <nav>
      <div class="nav-left">
        <router-link to="/">一千零一夜</router-link>
        <p>我们仍未知道，那天花的名字</p>
      </div>
      <div class="nav-right">
        <div class="normal-menu">
          <router-link to="/">首页</router-link>
          <router-link to="/about">关于1001</router-link>
          <!-- 登录后：显示抽卡 + 登出 -->
          <router-link v-if="loggedIn" to="/gacha">抽卡</router-link>
          <router-link v-if="isAdmin" to="/admin">管理后台</router-link>
          <button v-if="loggedIn" @click="onLogout">登出</button>
          <!-- 未登录：显示登录 -->
          <router-link v-if="!loggedIn" to="/login">登录</router-link>
        </div>

        <div class="hamburger" @click="open = !open">
          <span></span><span></span><span></span>
        </div>

        <div class="dropdown" :class="{ hidden: !open }">
          <router-link to="/">首页</router-link>
          <router-link to="/about">关于1001</router-link>
          <router-link v-if="loggedIn" to="/gacha">抽卡</router-link>
          <router-link v-if="isAdmin" to="/admin">管理后台</router-link>
          <button v-if="loggedIn" @click="onLogout">登出</button>
          <router-link v-if="!loggedIn" to="/login">登录</router-link>
        </div>
      </div>
    </nav>
  </header>
</template>
<script setup>

import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getToken, clearToken, getUserRole } from '@/utils/jwtAuth'

const isAdmin = ref(getUserRole() === 'admin')

function refreshLogin() {
  loggedIn.value = !!getToken()
  isAdmin.value = getUserRole() === 'admin'
}
defineProps({
  visible: { type: Boolean, default: true },
})

const router = useRouter()
const route = useRoute()
const open = ref(false)

const loggedIn = ref(!!getToken())

onMounted(refreshLogin)
watch(() => route.path, refreshLogin)

function onLogout() {
  clearToken()
  loggedIn.value = false
  router.push('/login')
}
</script>

<style scoped>
.app-header {
  width: 100%;
  height: 91px;
  background-color: rgba(255, 255, 255, 0.6);
  box-shadow: 0 8px 10px rgba(27, 157, 237, 0.8);
  position: fixed;
  top: 0;
  left: 0;
  z-index: 1000;
  transition: transform 0.3s ease-in-out;
}

.header-hidden {
  transform: translateY(-100%);
}

nav {
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
}

.nav-left {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 1%;
  margin-left: 12%;
}

.nav-left a {
  font-size: 30px;
  font-family: 'toxical', cursive, sans-serif;
  font-weight: bold;
  text-transform: uppercase;
  color: rgb(243, 232, 232);
  text-shadow: 0 0 5px rgb(55, 54, 54);
  text-decoration: none;
}

.nav-left p {
  font-size: 16px;
  font-family: 'toxical', cursive, sans-serif;
  font-weight: bold;
}

.nav-right {
  display: flex;
  align-items: center;
  margin-right: 12%;
}

.nav-right button {

  margin: 0 20px;
  font-size: 18px;
  font-family: inherit;

  border: none;
  background: none;
  padding: 0;
  cursor: pointer;

}

.normal-menu {
  display: flex;
}

.nav-right a,
.nav-right button {
  margin: 0 20px;
  text-decoration: none;
  color: black;
  font-size: 18px;
  font-weight: bold;
}

.nav-right a:hover,
.nav-right button:hover {
  color: rgb(237, 236, 236);
  text-shadow: 0 0 5px rgb(255, 0, 0);
}

.hamburger {
  display: none;
  flex-direction: column;
  cursor: pointer;
  gap: 4px;
}

.hamburger span {
  width: 40px;
  height: 8px;
  background-color: rgb(251, 249, 249);
  box-shadow: 0 0 10px rgba(27, 157, 237, 0.8);
  border-radius: 10px;
}

.dropdown {
  position: absolute;
  top: 100px;
  left: 0;
  width: 100%;
  background-color: rgba(255, 255, 255, 0.9);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
  display: flex;
  flex-direction: column;
  z-index: 1000;
  padding: 20px 0;
  transition: all 0.3s ease;
}

.dropdown.hidden {
  transform: translateY(-40px);
  opacity: 0;
  pointer-events: none;
  visibility: hidden;
}

.dropdown a,
.dropdown button {
  margin: 8px 20px;
  text-decoration: none;
  color: black;
  font-size: 18px;
  font-weight: bold;
  text-align: left;
}


@media (max-width: 800px) {

  /* 移动端收窄导航栏高度，给内容区留出更多可视空间；刘海屏下顶到安全区以内 */
  .app-header {
    height: calc(64px + env(safe-area-inset-top, 0px));
    padding-top: env(safe-area-inset-top, 0px);
  }

  .nav-left {
    margin-left: 5%;
    padding-top: 0;
    align-items: flex-start;
  }

  .nav-left a {
    font-size: 20px;
  }

  .nav-left p {
    font-size: 11px;
  }

  .nav-right {
    margin-right: 5%;
  }

  .normal-menu {
    display: none;
  }

  .hamburger {
    display: flex;
    gap: 5px;
  }

  /* 汉堡条在窄屏收细一点 */
  .hamburger span {
    width: 28px;
    height: 4px;
  }

  .dropdown {
    display: flex;
    /* 紧跟收窄后的导航栏高度 */
    top: calc(64px + env(safe-area-inset-top, 0px));
    padding: 12px 0;
  }

  /* 下拉菜单项加大点击热区，便于触屏操作 */
  .dropdown a,
  .dropdown button {
    margin: 4px 20px;
    padding: 10px 0;
    font-size: 16px;
  }
}
</style>
