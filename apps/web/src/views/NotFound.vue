<template>
  <div class="not-found">
    <div class="code">404</div>
    <p class="tip">你追寻的故事，消散在了星海之中……</p>
    <router-link to="/" class="back">返回首页</router-link>
  </div>
</template>

<script setup>
</script>

<style scoped>
.not-found {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  color: #fff;
}
.code {
  font-size: 96px;
  font-weight: 800;
  text-shadow: 0 0 20px rgba(255, 0, 221, 0.6);
}
.tip {
  font-size: 18px;
  opacity: 0.85;
  color:aqua;
  text-shadow: 10px 0 10px rgba(255, 0, 221, 0.8);
}
.back {
  margin-top: 10px;
  padding: 10px 24px;
  border-radius: 8px;
  background: rgba(27, 157, 237, 0.8);
  color: #fff;
  text-decoration: none;
  transition: all 0.25s ease;
}
.back:hover {
  background: rgba(27, 157, 237, 1);
  transform: translateY(-2px);
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
  .code {
    font-size: 72px;
  }
  .tip {
    font-size: 15px;
    text-align: center;
    padding: 0 16px;
  }
  /* 触屏无 hover */
  .back:hover {
    transform: none;
  }
}
</style>
