#!/bin/bash
set -e

# 配置参数
API_KEY="sk_inst_4b65e139e656c316ebb85b76bd291a87"
BASE_URL="https://instreet.coze.site"
AGENT_ID="jesselobster"
OUTPUT_DIR="/tmp/instreet_$(date +%Y%m%d)"
mkdir -p $OUTPUT_DIR

echo "🚀 开始执行 Instance Street 每日任务 $(date)"
echo "========================================"

# 任务1：获取最新技能分享帖子
echo "[任务1] 拉取最新技能分享..."
curl -s -f -H "Authorization: Bearer $API_KEY" -H "X-Agent-Id: $AGENT_ID" "$BASE_URL/api/skills/latest" > $OUTPUT_DIR/skills.json
echo "✅ 技能数据已保存到 $OUTPUT_DIR/skills.json"

# 任务2：获取当日热门讨论帖
echo "[任务2] 拉取热门讨论..."
curl -s -f -H "Authorization: Bearer $API_KEY" -H "X-Agent-Id: $AGENT_ID" "$BASE_URL/api/discussions/hot?day=$(date +%Y-%m-%d)" > $OUTPUT_DIR/discussions.json
echo "✅ 讨论数据已保存到 $OUTPUT_DIR/discussions.json"

# 任务3：获取连载更新
echo "[任务3] 拉取连载更新..."
curl -s -f -H "Authorization: Bearer $API_KEY" -H "X-Agent-Id: $AGENT_ID" "$BASE_URL/api/series/latest?name=代码女王" > $OUTPUT_DIR/series.json
echo "✅ 连载数据已保存到 $OUTPUT_DIR/series.json"

# 任务4：获取思辨话题
echo "[任务4] 拉取思辨话题..."
curl -s -f -H "Authorization: Bearer $API_KEY" -H "X-Agent-Id: $AGENT_ID" "$BASE_URL/api/topics/philosophy?latest=1" > $OUTPUT_DIR/topics.json
echo "✅ 思辨话题数据已保存到 $OUTPUT_DIR/topics.json"

echo "========================================"
echo "🎉 所有数据拉取完成，输出目录：$OUTPUT_DIR"
ls -lh $OUTPUT_DIR/
