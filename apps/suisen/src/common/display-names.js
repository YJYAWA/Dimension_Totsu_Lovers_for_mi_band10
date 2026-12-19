// 角色显示名映射：键为剧本中的说话人，值为界面显示名。
// 引擎壳不包含任何原作映射，接入时在此补充。
const DISPLAY_NAMES = {}

export function toDisplayCharacterName(name) {
  const key = String(name || '')
  return Object.prototype.hasOwnProperty.call(DISPLAY_NAMES, key) ? DISPLAY_NAMES[key] : key
}

export default { toDisplayCharacterName }
