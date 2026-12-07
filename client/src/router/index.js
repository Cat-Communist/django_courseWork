import CategoriesView from '@/views/CategoriesView.vue'
import MoviesView from '@/views/MoviesView.vue'
import SubscriptionView from '@/views/SubscriptionView.vue'
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: "/",
      name: "MoviewView",
      component: MoviesView
    },
    {
      path: "/subscriptions",
      name: "SubscriptionsView",
      component: SubscriptionView
    },
    {
      path: "/categories",
      name: "CategoriesView",
      component: CategoriesView
    }
  ],
})

export default router
