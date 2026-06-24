import { createRouter, createWebHashHistory } from 'vue-router' // 使用 Hash 模式
import Home from '../views/Home.vue'
import Check from "../views/Check.vue";
import Login from "../views/Login.vue";



const routes = [
    {
        path: '/home',
        name: 'home',
        component: Home,

    },


    {
        path: '/check',
        name: 'check',
        component: Check,
        // Removed requireAuth meta
    },
    {
        path: '/login',
        name: 'login',
        component: Login,
    },
    {
        path: '/',
        redirect: '/check',
    },

];

const router = createRouter({
    history: createWebHashHistory(),
    routes,
});

export default router;
