import request from './request'

export function login(email, password) {
  return request.post('/api/v1/user/login', { email, password })
}

export function register(email, password, tenantName) {
  return request.post('/api/v1/user/register', {
    email,
    password,
    tenant_name: tenantName,
  })
}

export function getUserInfo() {
  return request.get('/api/v1/user/me')
}