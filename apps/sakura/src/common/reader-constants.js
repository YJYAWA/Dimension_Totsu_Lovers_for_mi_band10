// 阅读器运行常量：存储键、剧本目录与指令流节点类型
export const DEBUG = false
export const SETTINGS_KEY = 'settings'
export const SAVE_KEY = 'user_save_data'
export const STORY_DIR = '/common/scn'

export const SCN_TYPE = {
  LABEL: 0,         // [0, "label"] 标签/跳转点
  CHAPTER_TITLE: 1, // [1, "章节标题"]
  BACKGROUND: 2,    // [2, "bg_name"] 背景切换
  DIALOGUE: 3,      // [3, "说话人", "内容", [[角色, 位置, 表情, 服装], ...]]
  SELECT: 4,        // [4, [["选项文字", "目标标签", "表达式"], ...]]
  EV: 5,            // [5, "ev/sd 资源名"]，空字符串清除
  NEXT: 6           // [6, "target_label"] 无条件跳转
}

export default { DEBUG, SETTINGS_KEY, SAVE_KEY, STORY_DIR, SCN_TYPE }
