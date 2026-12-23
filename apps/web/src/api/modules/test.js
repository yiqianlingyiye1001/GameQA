import request from '@/api/request'

// 执行回归测试
export const runTests = () => request.post('/test/run')

// 获取最近一次报告
export const getReport = () => request.get('/test/report')