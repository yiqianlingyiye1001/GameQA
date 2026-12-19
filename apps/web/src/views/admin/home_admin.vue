<template>
    <div class="main">
        <h1>ys启动</h1>
    </div>
</template>

<style scoped>
*{
    margin:0;
    padding: 0;
}
.main{
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 80px;
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
    .main{
        /* 80px 标题在窄屏会溢出；同时补上顶部留白避开固定导航栏 */
        font-size: 40px;
        min-height: 100vh;
        padding: calc(64px + env(safe-area-inset-top, 0px)) 16px 24px;
        box-sizing: border-box;
    }
}

</style>