#!/usr/bin/env node
/**
 * 菜单扫描脚本 - 由 heartbeat 触发
 * 扫描指定群聊，识别并分析菜单消息
 */

import { analyzeMenu, formatResult } from './analyzer';

const CHAT_ID = 'oc_a9a9e56c8fd5115420e09fe4b591ebce';

// 菜单关键词（用于识别菜单消息）
const MENU_KEYWORDS = [
  '今日菜单', '今日套餐', '午餐', '晚餐', '食堂菜单',
  '今日供应', '菜单', '套餐', '档口'
];

/**
 * 检查消息是否为菜单
 */
function isMenuMessage(text: string): boolean {
  const lowerText = text.toLowerCase();
  return MENU_KEYWORDS.some(kw => lowerText.includes(kw));
}

/**
 * 主函数 - 扫描并分析
 */
async function scanMenu() {
  console.log(`[${new Date().toISOString()}] 开始扫描菜单...`);
  
  // 注意：实际执行时需要通过 message/sessions_history 等工具获取群聊消息
  // 这里返回配置信息，供 heartbeat 使用
  
  return {
    chatId: CHAT_ID,
    checkKeywords: MENU_KEYWORDS,
    filterCriteria: {
      good: ['清蒸', '水煮', '凉拌', '蔬菜', '鸡胸肉', '鱼肉', '虾'],
      bad: ['炸', '红烧', '糖醋', '干锅', '麻辣', '肥肉', '炒饭']
    }
  };
}

// 如果是直接运行
if (require.main === module) {
  scanMenu().then(config => {
    console.log('菜单扫描配置:', JSON.stringify(config, null, 2));
  });
}

export { scanMenu, isMenuMessage, CHAT_ID };
