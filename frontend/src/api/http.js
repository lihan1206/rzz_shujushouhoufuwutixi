import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'

const http = axios.create({
  baseURL: '/api',
  timeout: 30000,
  withCredentials: true,
})

http.interceptors.response.use(
  (res) => {
    if (res.data && res.data.code === 200) {
      return res.data
    }
    // 文件下载直接返回
    if (res.config.responseType === 'blob') {
      return res
    }
    let msg = (res.data && res.data.msg) || '请求失败'
    ElMessage.error(msg)
    return Promise.reject(new Error(msg))
  },
  (err) => {
    if (err.response) {
      if (err.response.status === 401) {
        ElMessage.warning('登录已过期，请重新登录')
        router.push('/login')
        return Promise.reject(err)
      }
      let msg = (err.response.data && err.response.data.msg) || '服务异常'
      ElMessage.error(msg)
    } else {
      ElMessage.error('网络连接失败')
    }
    return Promise.reject(err)
  }
)

export default http
