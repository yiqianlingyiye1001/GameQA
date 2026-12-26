<template>
    <div class="adminPage">

        <div class="aside">
            <div class="aside-header">
                <h1>{{ adminTitle }}</h1>
            </div>
            
            <div class="aside-body">
                <router-link v-for="menu in menuList" :key="menu.id" :to="menu.path" class="menu-item"
                    exact-active-class="active">

                    {{ menu.title }}
                </router-link>
            </div>
        </div>

        <div class="main">
            <div class="main-nav">
                <div class="main-nav-body">
                    <h1>{{ title }}</h1>
                </div>
            </div>

            <div class="main-body">
                <router-view></router-view>
            </div>
        </div>

    </div>
</template>


<script setup>
import axios from "axios";
import { ref, watch } from "vue"
import { useRoute } from "vue-router"  // 引入路由


const adminTitle = ref("异能");
const title = ref("控制台");
const route = useRoute(); // 获取当前路由

const menuList = ref([
  { id: 1, title: '控制台', path: '/admin' },
  { id: 2, title: '博客管理', path: '/admin/adminBlog' },
  { id: 3, title: '测试管理', path: '/admin/test' },
])


watch(
    () => route.path,
    () => {
        const currentMenu = menuList.value.find(item => item.path === route.path);
        if (currentMenu) {
            title.value = currentMenu.title;
        }
    }, { immediate: true }
)

</script>



<style lang="css" scoped>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

.adminPage {
    display: flex;
    min-height: 100vh;
    align-items: stretch;
    /*左右两侧登高 */
    /* background-color: rgb(208, 170, 247); */
    padding-top: 6%;
    width: 70%;
}


.aside {
    padding-top: 5%;
    /* background: rgba(235, 29, 29, 0.5); */
    width: 20%;
    background: rgba(255, 255, 255, 0.08);
    /* 柔和浅灰背景，更高级 */
    box-shadow: 0 0 10px rgba(11, 0, 0, 0.08);
    /* 轻微阴影，有层次感 */

    display: flex;
    flex-direction: column;
    align-items: center;
}

.aside-header {
    /* background: rgba(255, 255, 255, 0.5); */
    width: 100%;
    text-align: center;

    margin-bottom: 30px;
    /* 增加间距，不拥挤 */
    font-size: 22px;
    font-weight: 600;
    /* 标题加粗更醒目 */
    color: #434242;
}

.aside-body {
    display: flex;
    flex-direction: column;
    align-items: center;

    font-size: 18px;
    /* 稍微缩小一点更精致 */
    width: 90%;
    /* 让菜单不顶到边缘 */
    gap: 12px;
    /* 统一间距，比 margin 更好用 */
    /* background: rgba(255, 255, 255, 0.5); */
}

.menu-item {
    width: 100%;
    /* 菜单宽度铺满 */
    padding: 12px 16px;
    /* 舒适的内边距 */
    border-radius: 8px;
    /* 圆角！瞬间变好看 */
    background: rgba(255, 255, 255, 0.4);
    /* color: #000000; */
    text-align: center;

    cursor: pointer;
    /* 鼠标移上去变成小手 */

    /* 平滑过渡动画 */
    transition: all 0.25s ease;
}

/* 鼠标悬浮效果（非常加分） */
.menu-item:hover {
    background: #fc8df4;
    /* 你原来的红色主题 */
    color: white;
    transform: translateX(4px);
    /* 轻微右移，灵动 */
    box-shadow: 0 4px 8px rgba(230, 57, 70, 0.2);
}

/* 激活状态（当前选中菜单） */
.menu-item.active {
    background: #53d5f6;
    color: white;
    font-weight: 500;
}

.main {
    /* padding-top: 5%; */
    flex: 1;
    display: flex;
    flex-direction: column;


    /* border-radius: 16px 0 0 16px; */
    /* 左侧圆角，和侧边栏衔接更柔和 */
    box-shadow: -2px 0 10px rgba(255, 255, 255, 0.05);
    /* 左侧轻微阴影，层次感 */
    overflow: hidden;
    /* 配合圆角使用 */
    padding: 0 20px;
    /* 左右内边距，内容不贴边 */


}

.main-nav {
    padding-top: 5%;
    /* background-color: antiquewhite; */
    height: 10%;
    display: flex;
    justify-content: flex-end;
    align-items: center;

    padding: 20px 0;
    /* 统一内边距，比百分比更稳定 */

    border-bottom: 2px solid #0c0c0c;
    /* 底部细边框，分割导航和内容 */

}

.main-nav-body {
    margin-right: 30px;
    /* 微调间距，更精致 */
    font-size: 16px;
    color: #363535;
}

.main-body {
    /* background-color: aqua; */
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    align-items: center;

    padding: 30px 20px;
    /* 内容区域内边距，不拥挤 */
    gap: 20px;
    /* 子元素自动均匀间距 */

}

/* ===== 移动端适配 ===== */
@media (max-width: 800px) {
    /* 后台原本限定 70% 宽且左右分栏，窄屏改为占满宽度并纵向堆叠 */
    .adminPage {
        flex-direction: column;
        width: 100%;
        padding-top: calc(64px + env(safe-area-inset-top, 0px));
    }

    .aside {
        width: 100%;
        padding: 12px;
    }
    .aside-header {
        margin-bottom: 12px;
        font-size: 18px;
    }
    /* 侧边菜单改为横向滑动条，避免占满首屏 */
    .aside-body {
        flex-direction: row;
        width: 100%;
        gap: 8px;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        font-size: 14px;
    }
    .menu-item {
        width: auto;
        flex-shrink: 0;
        padding: 8px 14px;
        white-space: nowrap;
    }
    /* 触屏无 hover */
    .menu-item:hover {
        transform: none;
    }

    .main {
        padding: 0 12px;
    }
    .main-nav {
        padding: 12px 0;
        justify-content: center;
    }
    .main-nav-body {
        margin-right: 0;
    }
    .main-body {
        padding: 16px 8px;
        gap: 16px;
    }
}
</style>
