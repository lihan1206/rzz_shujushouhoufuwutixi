import { defineStore } from 'pinia'
import { authApi } from '../api'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
  }),
  getters: {
    isAdmin: (state) => state.user?.role === 'admin',
    username: (state) => state.user?.username || '',
  },
  actions: {
    async fetchInfo() {
      const res = await authApi.getInfo()
      this.user = res.data
      return this.user
    },
    async login(form) {
      const res = await authApi.login(form)
      this.user = res.data
      return res
    },
    async logout() {
      await authApi.logout()
      this.user = null
    },
    clear() {
      this.user = null
    },
  },
})
