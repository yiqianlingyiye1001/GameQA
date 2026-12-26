<template>
    <main>
        <div class="fullpage-main">


            <!-- 屏幕一 -->
            <section class="section section1">
                <div class="title">
                    <div class="yiqian">
                        <h1>一千</h1>
                    </div>
                    <div class="ling">
                        <h1>零</h1>
                    </div>
                    <div class="yiye">
                        <h1>一夜</h1>
                    </div>
                </div>
            </section>

            <!-- 屏幕二 -->
            <section class="section section2">
                <!-- 垂直分页吸附滚动 -->
                <div class="vertical-scroll-wapper">
                    <div class="vertical-view">
                        <div class="vertical-content">
                            <div class="v-card">
                                <div class="v-card-image image1"></div>
                                <div class="v-card-text ">
                                    <div class="v-card-text-vertical">
                                        <p>第一夜</p>
                                        <p>
                                            落日沉溺于橘色的海，
                                        </p>
                                        <p>
                                            晚风沦陷于赤诚的爱。
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="v-card">
                                <div class="v-card-image image2"></div>
                                <div class="v-card-text">
                                    <div class="v-card-text-vertical ">
                                        <p>第二夜</p>
                                        <p>
                                            新生的启始，
                                        </p>
                                        <p>
                                            万物的终焉。
                                        </p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            <section class="section section3">
                 <div class="horizontal-scroll-wapper">
                    <div class="horizontal-view">
                        <div class="horizontal-content">
                            <div class="h-card">
                                <div class="h-card-image image1"></div>
                                <div class="h-card-text ">
                                    <div class="h-card-text-horizontal">
                                        <p>敬请期待···</p>
                                        <p>
                                            
                                        </p>
                                        <p>
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <div class="h-card">
                                <div class="h-card-image image2"></div>
                                <div class="h-card-text">
                                    <div class="h-card-text-horizontal ">
                                        <p>敬请期待···</p>
                                        <p>
                                        </p>
                                        <p>
                                        </p>
                                    </div>
                                </div>
                            </div>
                            <button class="scroll-btn left-btn" @click="scrollLeft"></button>
                            <button class="scroll-btn right-btn" @click="scrollRight"></button>
                        </div>
                    </div>
                </div>
            </section>

            <!-- 
            <section class="section section4">
                <h1>第三夜</h1>
            </section>
            -->
        </div>
    </main>
</template>

<style scoped>
.fullpage-main {
    width: 100%;
    height: 100%;
}

.section {
    width: 100%;
    height: 100vh;
    font-size: 32px;
}

/* ================yi=========================== */
.section1 {
    display: flex;
    justify-content: center;
    align-items: center;
    scroll-snap-align: start;
    /* background: rgba(0, 0, 0, 0.2); */
    background-image: none;
    background-color: rgba(0, 0, 0, 0.6);
}

.title {
    display: flex;
    font-size: 64px;
    color: rgb(255, 255, 255);
    text-shadow: 0px 0 10px #ffffff;
    /* box-shadow: ; */
}

.title h1 {
    transform: translateX(0);
    transition: all 0.5s ease-out;
}

.yiqian {
    opacity: 1;
    transition: all 0.6s ease;
}

.ling {
    opacity: 1;
    transition: all 0.6s ease;
}

.yiqian {
    opacity: 1;
    transition: all 0.6s ease;
}

/* ================er=========================== */

.section2 {
    background-color: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
}

.vertical-scroll-wapper {
    width: 80%;
    height: 80vh;
    overflow: hidden;
    border: 1px solid #ffffff;
    border-radius: 12px;
}

.vertical-view {
    width: 100%;
    height: 100%;
    overflow-y: auto;
    /* 吸附效果 */
    scroll-snap-type: y mandatory;
    scroll-behavior: smooth;
    scrollbar-width: none;
}

.vertical-view::-webkit-scrollbar {
    display: none;
}

.vertical-content {
    display: flex;
    flex-direction: column;
    height: 100%; 
}

.v-card {
    flex: 0 0 100%;
    height: 80vh;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: rgba(255, 255, 255, 0.4);
    scroll-snap-align: start;
}

.v-card-image {
    height: 60vh;
    width: 50%;
    margin-left: 10vh;
    background-repeat: no-repeat;
    background-size: cover;
    background-position: center;
    border-radius: 12px;
    overflow: hidden;
}

.v-card-text {

    position: relative;
    height: 60vh;
    width: 40%;
    /* size: 64px;占用 */
    color: #fff;
    text-shadow: 0 0 8px #fff;

    margin-right: 15vh;

    padding-left: 25vh;

    /* background-color: red; */
}

.v-card-text-vertical {
    top: 15%;
    position: absolute;
    writing-mode: vertical-rl;
    text-orientation: upright;
}

.image1 {
      background-image: url('/images/categories/1.jpg');
}
.image2 {
    background-image: url('/images/categories/2.jpg');
}



/* ================san========================== */
.section3 {
    background-color: rgba(0, 0, 0, 0.4);
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
}


.horizontal-scroll-wapper {
    width: 80%;
    height: 80vh;
    overflow: hidden;
    border: 1px solid #ffffff;
    border-radius: 12px;

     position: relative;
}

.horizontal-view {
    width: 100%;
    height: 100%;
    overflow-y: auto;
    /* 吸附效果 */
    scroll-snap-type: x mandatory;
    scroll-behavior: smooth;
    scrollbar-width: none;
}

.horizontal-view::-webkit-scrollbar {
    display: none;
}

.horizontal-content {
    height: 100%;
    display: flex;
    /* flex-direction: column; */
}

.h-card {
    height: 100%;
    flex: 0 0 100%;      /* 替代 width:100% + flex-shrink:0 */

    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: rgba(255, 255, 255, 0.4);
    scroll-snap-align: start;


}

.h-card-image {
    height: 60vh;
    width: 50%;
    margin-left: 10vh;
    background-repeat: no-repeat;
    background-size: cover;
    background-position: center;
    border-radius: 12px;
    overflow: hidden;
}

.h-card-text {

    position: relative;
    height: 60vh;
    width: 40%;
    /* size: 64px;占用 */
    color: #fff;
    text-shadow: 0 0 8px #fff;

    margin-right: 15vh;

    padding-left: 25vh;

    /* background-color: red; */
}

.h-card-text-horizontal {
    top: 15%;
    position: absolute;
    writing-mode: vertical-rl;
    text-orientation: upright;
}

.image1 {
      background-image: url('/images/categories/1.jpg');
}
.image2 {
    background-image: url('/images/categories/2.jpg');
}



/* 左右切换按钮 */
.scroll-btn {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  
  width: 44px;
  height: 44px;
  
  border-radius: 50%;
  border: none;
  background: rgba(0,0,0,0.6);
  color: #fff;
  
  font-size: 20px;
  
  cursor: pointer;
  z-index: 10;
}
.left-btn { left: 10px; }
.right-btn { right: 10px; }







/* =========================si================================== */


.section4 {
    background-image: url('/background.jpg');
    background-size: cover;
    background-repeat: no-repeat;
}





* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}


.door-carton {
    width: 600px;
    height: 400px;
    background-image: url('/images/others/introduce.jpg');
    background-size: cover;
    background-repeat: no-repeat;
    /* 添加旋转原点+硬件加速，确保动画顺滑触发 */
    transform-origin: center center;
    will-change: transform, box-shadow, filter;
    /* 初始隐藏动画，点击后动态添加 */
    animation: none;
}

main {
    width: 100%;
}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
    .section {
        /* dvh 会扣除移动端浏览器工具栏高度，避免 100vh 导致的截断与跳动；不支持时回落 100vh */
        height: 100vh;
        height: 100dvh;
        font-size: 20px;
    }
    /* 标题随屏宽缩放，避免 64px 在窄屏溢出换行 */
    .title {
        font-size: clamp(34px, 13vw, 64px);
    }
    .vertical-scroll-wapper,
    .horizontal-scroll-wapper {
        width: 92%;
        height: 74vh;
        height: 74dvh;
    }
    /* 图片 + 文字的左右双栏在窄屏改为上下堆叠 */
    .v-card,
    .h-card {
        height: 74vh;
        height: 74dvh;
        flex-direction: column;
        justify-content: center;
        gap: 14px;
        padding: 12px 10px;
    }
    .v-card-image,
    .h-card-image {
        width: 100%;
        height: 32vh;
        height: 32dvh;
        margin-left: 0;
    }
    .v-card-text,
    .h-card-text {
        width: 100%;
        height: auto;
        margin-right: 0;
        padding-left: 0;
    }
    /* 竖排在矮容器里会纵向撑破卡片，移动端改为横排居中 */
    .v-card-text-vertical,
    .h-card-text-horizontal {
        position: static;
        writing-mode: horizontal-tb;
        text-align: center;
        line-height: 1.6;
    }
    .v-card-text-vertical p,
    .h-card-text-horizontal p {
        margin: 0;
    }
    /* 补上横向滚动：原本只声明了 overflow-y，触屏无法左右滑动 */
    .horizontal-view {
        overflow-x: auto;
        overflow-y: hidden;
        -webkit-overflow-scrolling: touch;
    }
    .scroll-btn {
        width: 36px;
        height: 36px;
        font-size: 16px;
    }
}
</style>

<script setup>
import { ref, onMounted, nextTick, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 缓存 DOM，避免每次滚动都查询（性能更好）
let yiqian, ling, yiye, section1Height, horizontalView;




const scrollLeft = () => {
    horizontalView.scrollBy({ left: -horizontalView.clientWidth, behavior: 'smooth' });
}

const scrollRight = () => {
    horizontalView.scrollBy({ left: horizontalView.clientWidth, behavior: 'smooth' });
}








function updataTitleByScroll() {

    const scrollTop = window.scrollY;

    if (scrollTop <= section1Height / 5) {
        yiqian.style.opacity = 1;
        yiqian.style.transform = `translateX(0)`;

        yiye.style.opacity = 1;
        yiye.style.transform = `translateX(0)`;

    } else if (scrollTop > section1Height / 5 && scrollTop <= section1Height / 2) {
        let p = (scrollTop - section1Height / 5) / (section1Height / 5);

        yiqian.style.transform = `translateX(-${p * 150}px)`;
        yiqian.style.opacity = 1 - p;

        yiye.style.transform = `translateX(${p * 150}px)`;
        yiye.style.opacity = 1 - p;
    }
    else {
        yiqian.style.opacity = 1;
        yiqian.style.transform = `translateX(0)`;

        yiye.style.opacity = 1;
        yiye.style.transform = `translateX(0)`;
    }
}


onMounted(() => {
    // 提前获取元素 + 高度（只获取一次）
    const section1 = document.querySelector('.section1');
    section1Height = section1.offsetHeight;
    yiqian = document.querySelector('.yiqian h1');
    ling = document.querySelector('.ling h1');
    yiye = document.querySelector('.yiye h1');

    horizontalView = document.querySelector('.horizontal-view');

    window.addEventListener('scroll', updataTitleByScroll);
});

onUnmounted(() => {
    window.removeEventListener('scroll', updataTitleByScroll);
})
</script>
