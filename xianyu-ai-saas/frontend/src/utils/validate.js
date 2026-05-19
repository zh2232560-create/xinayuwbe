/**
 * 表单验证规则
 */

export const emailRules = [
  { required: true, message: '请输入邮箱', trigger: 'blur' },
  { type: 'email', message: '邮箱格式不正确', trigger: 'blur' },
]

export const passwordRules = [
  { required: true, message: '请输入密码', trigger: 'blur' },
  { min: 6, max: 32, message: '密码长度6-32位', trigger: 'blur' },
]

export const requiredRule = (label) => ({
  required: true,
  message: `请输入${label}`,
  trigger: 'blur',
})

export const priceRule = {
  required: true,
  message: '请输入价格',
  trigger: 'blur',
}

export const integerRule = {
  pattern: /^\d+$/,
  message: '请输入整数',
  trigger: 'blur',
}