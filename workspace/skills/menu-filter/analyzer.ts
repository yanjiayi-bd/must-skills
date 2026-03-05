/**
 * 菜单筛选分析脚本
 * 识别并筛选适合减肥瘦身的菜单选项
 */

interface MenuItem {
  name: string;
  stall?: string;
  description?: string;
}

interface FilterResult {
  recommended: MenuItem[];
  avoid: MenuItem[];
}

// 减肥友好关键词
const GOOD_KEYWORDS = [
  '清蒸', '水煮', '凉拌', '白灼', '清炒', '炖', '煮',
  '鸡胸肉', '牛肉', '鱼肉', '虾', '海鲜', '豆腐', '鸡蛋',
  '沙拉', '蔬菜', '西兰花', '青菜', '黄瓜', '番茄',
  '低卡', '轻食', '健康', '无糖', '脱脂'
];

// 高热量/减肥不友好关键词
const BAD_KEYWORDS = [
  '炸', '油炸', '红烧', '糖醋', '干锅', '麻辣', '香辣', '重辣',
  '肥肉', '五花肉', '红烧肉', '炸鸡', '薯条', '汉堡',
  '奶茶', '可乐', '蛋糕', '甜点', '冰淇淋',
  '炒饭', '炒面', '油泼', '干煸', '回锅肉'
];

/**
 * 分析菜单内容，筛选减肥友好选项
 */
export function analyzeMenu(menuText: string): FilterResult {
  const lines = menuText.split('\n').filter(line => line.trim());
  const items: MenuItem[] = [];
  let currentStall = '';

  for (const line of lines) {
    // 检测档口名称（通常包含「档口」「窗口」「食堂」等）
    if (line.includes('档口') || line.includes('窗口') || line.includes('餐厅') || line.includes('食堂')) {
      currentStall = line.trim();
      continue;
    }

    // 检测菜品/套餐行
    if (line.includes('套餐') || line.includes('元') || line.match(/[一二三四五六七八九十]\s*[、.]/)) {
      items.push({
        name: line.trim(),
        stall: currentStall,
        description: line.trim()
      });
    }
  }

  const result: FilterResult = {
    recommended: [],
    avoid: []
  };

  for (const item of items) {
    const text = item.name.toLowerCase();
    const goodScore = GOOD_KEYWORDS.filter(kw => text.includes(kw)).length;
    const badScore = BAD_KEYWORDS.filter(kw => text.includes(kw)).length;

    if (badScore > 0) {
      result.avoid.push(item);
    } else if (goodScore > 0 || isLikelyHealthy(item)) {
      result.recommended.push(item);
    }
    // 中性菜品不显示
  }

  return result;
}

/**
 * 判断是否为健康菜品（启发式）
 */
function isLikelyHealthy(item: MenuItem): boolean {
  const text = item.name;
  // 包含大量蔬菜名称
  const veggies = ['青菜', '白菜', '菠菜', '芹菜', '莴笋', '豆芽', '木耳', '蘑菇', '冬瓜', '丝瓜'];
  const veggieCount = veggies.filter(v => text.includes(v)).length;
  return veggieCount >= 2;
}

/**
 * 格式化输出结果
 */
export function formatResult(result: FilterResult, date?: string): string {
  const dateStr = date || new Date().toLocaleDateString('zh-CN');
  let output = `🥗 ${dateStr} 减肥友好菜单推荐\n\n`;

  if (result.recommended.length === 0 && result.avoid.length === 0) {
    return output + '未识别到菜单内容，请确认消息格式。\n\n💡 提示：直接@我并发送菜单内容，我帮你分析！';
  }

  if (result.recommended.length > 0) {
    output += '✅ **推荐选项**（低卡/高蛋白/清淡）：\n';
    result.recommended.forEach((item, i) => {
      const stallInfo = item.stall ? `[${item.stall.replace(/[【\[\]]/g, '').trim()}] ` : '';
      output += `${i + 1}. ${stallInfo}${item.name}\n`;
    });
    output += '\n';
  }

  if (result.avoid.length > 0) {
    output += '❌ **建议避开**（油炸/高糖/重口）：\n';
    result.avoid.forEach(item => {
      const stallInfo = item.stall ? `[${item.stall.replace(/[【\[\]]/g, '').trim()}] ` : '';
      output += `• ${stallInfo}${item.name}\n`;
    });
  }

  output += '\n💪 坚持健康饮食，一起变瘦！';
  return output;
}
