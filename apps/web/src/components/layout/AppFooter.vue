<template>
  <footer class="app-footer">
    <div class="footer-content">
      <div class="footer-left">
        <h2>©一千零一夜</h2>
      </div>
      <div class="footer-right">
        <p><b>原此行终抵群星</b></p>
        <p>@YTU-OJ-1001</p>
      </div>
    </div>
  </footer>
</template>

<script setup></script>

<style scoped>
.app-footer {
  width: 100%;
  height: auto;
  background-color: rgba(0, 0, 0, 1);
  box-shadow: 0 -8px 10px rgba(27, 157, 237, 0.8);
  bottom: 0;
}
.footer-content {
  max-height: 200px;
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
  padding: 40px;
  color: rgb(255, 255, 255);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.footer-left {
  margin-left: 100px;
}
.footer-right {
  text-align: center;
  line-height: 1.8;
  margin-right: 150px;
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
  /* 左右分栏在窄屏会互相挤压，改为上下堆叠居中 */
  .footer-content {
    flex-direction: column;
    justify-content: center;
    gap: 16px;
    padding: 24px 16px;
    max-height: none;
    /* 避开 iPhone 底部小白条 */
    padding-bottom: calc(24px + env(safe-area-inset-bottom, 0px));
  }
  .footer-left,
  .footer-right {
    margin: 0;
  }
  .footer-left {
    text-align: center;
  }
  .footer-left h2 {
    font-size: 18px;
  }
  .footer-right p {
    font-size: 14px;
  }
}
</style>
