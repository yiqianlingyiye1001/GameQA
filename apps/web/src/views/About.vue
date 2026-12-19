<template>
    <main>
        <div class="introduce-wrap">
            <img src="\images\others\introduce.jpg" alt="auther" class="introduce-image">
            <p class="introduce-text">这个作者很懒，一点东西也没留下</p>
        </div>
    </main>
</template>

<style scoped>
main {
    width: 100%;
    height: 100vh;
    background-color: rgba(200, 201, 201, 0.3);
    display: flex;
    justify-content: center;
    align-items: center;

    position: relative;
    /* background-color: aqua; */

}

.introduce-image {
    position: absolute;
    width: 10%;
    left: 32%;
    top: 45%;
    border-radius: 50%;
    transform: translateY(-50%);
    box-shadow: 0 0 20px rgb(85, 82, 82);
    transition: all 0.3s ease;
}
.introduce-image:hover{
    transform: translateY(calc(-50% - 8%));
    box-shadow: 0 5px 10px rgb(224, 64, 64);
}

.introduce-text{
    font-size: 32px;
    position: absolute;
    padding-left: 1%;
    left: 45%;
    top: 40%;
    
}


/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
    /* 桌面端靠绝对定位左右摆放，窄屏改为纵向居中流式布局 */
    main {
        flex-direction: column;
        height: auto;
        min-height: 100vh;
        padding: calc(64px + env(safe-area-inset-top, 0px)) 16px 24px;
        gap: 20px;
    }
    .introduce-image {
        position: static;
        width: 45%;
        max-width: 180px;
        transform: none;
    }
    /* 触屏没有 hover，避免悬停态被"粘住" */
    .introduce-image:hover {
        transform: none;
    }
    .introduce-text {
        position: static;
        width: 100%;
        padding-left: 0;
        font-size: 20px;
        text-align: center;
    }
}
</style>

<script setup>

</script>
