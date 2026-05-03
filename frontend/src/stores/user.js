import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, getProfile } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))

  const isAuthenticated = computed(() => !!token.value)

  async function login(username, password) {
    try {
      const response = await apiLogin(username, password)
      token.value = response.access_token
      userInfo.value = response.user
      
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('userInfo', JSON.stringify(response.user))
      
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.error || '登录失败' }
    }
  }

  async function fetchProfile() {
    try {
      const response = await getProfile()
      userInfo.value = response
      localStorage.setItem('userInfo', JSON.stringify(response))
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.error || '获取用户信息失败' }
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  return {
    token,
    userInfo,
    isAuthenticated,
    login,
    fetchProfile,
    logout
  }
})
