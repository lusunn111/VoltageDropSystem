import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const username = ref(localStorage.getItem('username') || '')
  const inspectorId = ref(localStorage.getItem('inspectorId') || '')

  const setLogin = (data) => {
    token.value = data.token
    username.value = data.username
    inspectorId.value = data.inspectorId
    
    localStorage.setItem('token', data.token)
    localStorage.setItem('username', data.username)
    localStorage.setItem('inspectorId', data.inspectorId)
  }

  const logout = () => {
    token.value = ''
    username.value = ''
    inspectorId.value = ''
    
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    localStorage.removeItem('inspectorId')
  }

  return { token, username, inspectorId, setLogin, logout }
})
