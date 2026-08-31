---
name: big-project-guide
version: 1.1.0
description: "大项目 Claude Code 长对话优化指南。六大手段：CLAUDE.md 持久化、Plan 文件、Notes 即时写入、Agent 子代理并行、适时 compact、减少回看。"
metadata:
  source: "https://bytedance.my.larkoffice.com/docx/Ik7ZdxYnfogljaxoPFrm2hMIyGf"
  author: yanjiayi
  trigger: "新项目开始 | 大项目 | 长对话 | compact | 多窗口开发 | worktree"
---

# 大项目 Claude Code 长对话优化指南

## 核心思路
**把上下文里的知识持久化到文件，让每次对话从文件恢复而非从对话历史回看。**

## 大项目的工作节奏
```
Session 1: 探索理解 → 写入 CLAUDE.md + plan 文件
Session 2: 按计划实现模块 A → 更新 plan 进度
Session 3: 按计划实现模块 B → 更新 plan 进度
Session 4: 联调 + 收尾
```

## 六个优化手段

### 手段 1：用 CLAUDE.md 做项目"长期记忆"（★★★★★）
运行 `/init` 自动生成初始 CLAUDE.md，然后手动补上项目关键信息。CLAUDE.md 每次对话自动加载，不占对话轮次。

### 手段 2：用 Plan 文件做"任务蓝图"（★★★★★）
大项目开始前先进入 Plan 模式，产出一份计划文件到 `.claude/plans/` 目录。后续 session 开头说："按 .claude/plans/xxx.md 继续实现"。

### 手段 3：关键发现立即写文件，别留对话里（★★★★）
- 对话里说"我发现X" → 10轮后compact掉，又要重新分析
- 写入 notes/xxx.md → 任何session随时可Read

### 手段 4：子代理做独立模块，主对话只做协调（★★★★）
```
主对话：协调 + 集成
  ├── Agent(worktree): 实现模块 A
  ├── Agent(worktree): 实现模块 B
  └ Agent(worktree): 写模块 C 的单元测试
```

### 手段 5：在自然断点主动 /compact（★★★）
```
完成一个模块 → /compact → 开始下一个模块
```
compact 前确保重要信息已写入文件，compact 后从文件恢复。

### 手段 6：对话内减少"回看"（★★★）
- "刚才我们分析的..." → 写在notes里，说"看notes/xxx.md"
- 反复Read同一个文件 → Edit后信任工具返回，不重复读
- 每轮结尾总结进度 → 用TaskUpdate，不输出文字总结
- 读大文件全文 → 用offset+limit分段读或grep精准定位
- 工具返回超大输出 → 加 `2>&1 | head -N` 截断

## Session 启动模板
```
继续项目 XXX。当前进度见 CLAUDE.md 的「进行中」章节，
下一步按 .claude/plans/xxx.md 第 N 步实现。
```

## 一句话总结
大项目 = CLAUDE.md（项目记忆）+ Plan 文件（任务蓝图）+ Notes 文件（关键发现）+ 适时 /compact + 子代理并行。对话上下文只放"当前在做什么"，历史知识全存文件。

## 并行优先原则（★★★★★）

### 多任务：无依赖自动并行
面对多个任务时，先分析依赖关系（TaskUpdate addBlockedBy）。**无依赖的任务必须并行**，不要串行等待：
- 任务 A 和 B 无依赖 → 同时启动 Agent 并行执行
- 任务 C 依赖 A+B → A、B 完成后再启动 C
- 创建任务时立即设置 blockedBy，依赖图一目了然

```
TaskCreate A ──┐
               ├── 并行执行 ──→ TaskCreate C (blockedBy: A, B)
TaskCreate B ──┘
```

### 单任务内：可并发优先并发
单任务内部只要步骤互不依赖，也优先并发：
- 读多个文件 → 一次发出多个 Read 调用（工具天然支持并行）
- 查多个 API → 并行 HTTP 请求（ThreadPoolExecutor / asyncio / 多个 Agent）
- 改多个不冲突的文件 → 并行 Edit

**反模式**：逐个串行等待，"先做A等结果，再做B等结果"——如果A和B没有数据依赖，这就是浪费时间。

## 减少合并冲突策略（★★★★）

feature 分支与 dev/master 冲突是协作开发中最常见的痛点。根本原因：**feature 分支存活期间，dev 也在前进，双方改了相同文件的相同区域**。

### 冲突的本质

```
开发前拉最新 dev：
  t0: git pull origin dev    ← 拉到最新
  t1~t5: 你开发 feature 分支
  t6: 提 MR 合入 dev

  如果 t0~t6 之间 dev 没人改你动过的文件 → 不会冲突 ✅
  如果 t3 有人改了 dev 上同一文件 → 还是会冲突 ❌
```

**开发前拉最新能消除历史冲突，但不能消除开发期间 dev 的新增冲突。**

### 五层防御

| 优先级 | 策略 | 命令/做法 | 效果 |
|:---:|------|-----------|------|
| P0 | **小 MR 快合入** | feature 分支存活 < 3 天 | 缩短冲突窗口，最根本 |
| P0 | **开发前 rebase 最新 dev** | `git fetch origin && git rebase origin/dev` | 消除历史冲突 |
| P1 | **开发中定期 rebase** | 每 2-3 天 rebase 一次 dev | 消除增量冲突，每次冲突量小 |
| P1 | **MR 合入前最后 rebase** | push 前最终 rebase + 测试 | 确保无冲突合入 |
| P2 | **改新文件/新函数，少改已有函数** | 新增功能优先加新文件 | 从源头减少冲突区域 |

### rebase 工作流（推荐）

```bash
# 1. 开发前：从最新 dev 创建分支
git fetch origin dev
git checkout -b yanjiayi/my-feature origin/dev

# 2. 开发中：每 2-3 天同步一次
git fetch origin dev
git rebase origin/dev
# 如有冲突，逐个解决后 git rebase --continue

# 3. 提 MR 前：最终 rebase + 测试
git fetch origin dev
git rebase origin/dev
pytest  # 确保测试通过
git push origin yanjiayi/my-feature --force-with-lease  # rebase 需要 force push
```

### 反模式

- ❌ feature 分支存活 > 2 周，最后一次性解 10+ 冲突
- ❌ 用 `git merge dev` 而非 `git rebase origin/dev`（merge 会产生混乱的 merge commit 历史，GitLab 可能仍报冲突）
- ❌ 开发前不拉最新，从旧 dev 分叉
- ❌ 改已有函数的签名/参数，而不是新增函数（容易和别人的改动撞车）
- ❌ 用 GitLab "Accept both changes" 解冲突（见下方陷阱）

### 解冲突的正确姿势（★★★★★）

**GitLab "Accept both changes" 的致命陷阱**：

当同一方法在 HEAD 和 dev 有不同签名时，Accept both 会把两版都保留，导致：
1. **重复方法定义** — Python 中后定义的覆盖前者，新功能静默失效
2. **静默 bug** — `--no-cache` 等参数丢失，运行时无报错但行为错误
3. **重复 import / 多余空行** — 代码风格问题

**正确解法（按优先级）**：

| 方法 | 适用场景 | 步骤 |
|------|---------|------|
| **手动审阅每个冲突** | 少量冲突（<5 个文件） | 逐个 `<<<<` 块阅读，理解双方意图，保留正确版本 |
| **从 dev 创建干净分支** | 大量冲突（5+ 个文件） | ① 先在一个临时分支 merge dev 解冲突 ② `git checkout -b clean origin/dev` ③ `git checkout <temp> -- .` ④ 一条 squash commit ⑤ force push |
| **本地 rebase 逐个解** | rebase 友好的线性历史 | `git rebase origin/dev` → 逐 commit 解冲突 → `--continue` |

**干净分支工作流**（解决大量冲突的最佳实践）：

```bash
# Step 1: 在当前分支解冲突（保留你想要的代码状态）
git merge origin/dev --no-commit --no-ff
# 手动解决所有冲突...
git add -A && git commit -m "temp: merge dev with resolved conflicts"

# Step 2: 从 dev 创建干净分支，复制解好的文件
git checkout -b yanjiayi/my-feature-clean origin/dev
git checkout yanjiayi/my-feature -- .   # 复制解好冲突的文件状态
git add -A && git commit -m "feat: xxx"  # 一条干净的 squash commit

# Step 3: 验证 + force push
git merge origin/dev --no-commit --no-ff  # 确认无冲突
git merge --abort
git push origin yanjiayi/my-feature-clean:yanjiayi/my-feature --force-with-lease
```

**为什么不用 `git merge dev`？**
- merge commit 会让 GitLab 的冲突检测算法行为不一致（本地 clean merge 但 GitLab 仍报冲突）
- 历史中混入 dev 的 commit，MR diff 看不清你的真实改动
- 干净的 rebase/squash 历史：dev → feat，一条 commit 包含全部改动，GitLab 必定无冲突

### 解冲突后的必做检查

每次解冲突后必须验证，否则会引入静默 bug：

```bash
# 1. 语法检查
python3 -m py_compile <file>.py  # 每个 .py 都过

# 2. 重复方法检查（Accept-both 的典型残留）
awk '/^    def /{name=$0; if(seen[name]++){print FILENAME":"NR":"name"}}' <file>.py

# 3. 冲突标记残留
grep -rn "<<<<<<" --include="*.py" --include="*.toml" --include="*.md"

# 4. 功能验证：对比关键方法的签名是否保留
grep -n "def _get_bg_id\|use_cache\|no_cache" core/client.py

# 5. 模拟 GitLab 合并
git checkout --detach origin/dev
git merge origin/yanjiayi/my-feature --no-commit --no-ff  # exit 0 = 无冲突
git merge --abort; git checkout yanjiayi/my-feature
```

### 一句话

**快开发 + 快合入 + 定期 rebase = 冲突最少化。** 一旦冲突，手动审阅或干净分支 squash，绝不 Accept-both。

## 多窗口并行开发
- **Git Worktree（推荐）**：完全隔离，独立目录+分支
- **Agent 子代理并行**：单session内并行，独立上下文
- **多终端直接开**：无隔离，需约定各改各的文件

最佳实践：先Plan拆独立模块 → 每模块一个worktree窗口 → 完成后提MR合并。用worktree给每个窗口独立工作空间，多窗口就不会打架。

## oc-cli 三仓库开发规范（★★★★★）

修改 oc-cli 血缘查询能力时，**必须同步改三个仓库**。遗漏任何一个都会导致端到端不通。

### 仓库关系

```
用户端 (CLI / MCP / Agent)
  │
  ▼
oceancloud_cli (ad/oceancloud_cli)
  │  http_client.py → HTTP 请求
  │  cli.py → CLI 子命令
  │  client.py → 业务逻辑 + bg_id 推导
  │  core/*.py → 各实体模块
  │
  ▼ HTTP
des_rpc_i18n (academy/des_rpc_i18n)
  │  bytefaas/faas_sg.py → Flask 路由注册 (线上 FaaS 服务)
  │  libs/lineage_api/handlers.py → handler 函数 (调用 SDK)
  │
  ▼ Python 调用
oceancloud_sdk (ad/oceancloud_sdk)
  │  data/vertex/entity/*.py → Pydantic 实体类 (字段解析, extra_dict)
  │  data/vertex/batch_entity/*.py → 批量实体容器 (items/size)
  │  utils/*_util.py → Util 方法 (fetch_all/fetch_by_id/related)
  │  utils/lineage_sdk.py → LineageSDK MRO (注册所有 Util)
  │
  ▼ Thrift RPC
MetaGraph (ad.metagraph.tiktok)
```

### 三个仓库功能

| 仓库 | 代码组 | 功能 | 线上角色 |
|------|--------|------|---------|
| **oceancloud_sdk** | `ad/oceancloud_sdk` | SDK 封装层：实体类 + Util 方法 + Thrift RPC 客户端 | 被依赖库，部署在 FaaS 容器内 |
| **des_rpc_i18n** | `academy/des_rpc_i18n` | FaaS 网关：Flask 路由 + handler → SDK 调用 | 线上 FaaS 服务 |
| **oceancloud_cli** | `ad/oceancloud_cli` | CLI 客户端：click 命令 + http_client + client 业务逻辑 | 本地 CLI 工具 |

### 新增顶点类型的修改规则

每次新增一种顶点类型（如 LaunchReview），**三个仓库都要改**，按顺序：

**1. oceancloud_sdk（纯封装层）**
- `data/vertex/entity/<entity>.py` — 新建实体类 (Pydantic, extra_dict)
- `data/vertex/batch_entity/batch_<entity>.py` — 新建批量容器
- `utils/<entity>_util.py` — 新建 Util (fetch_all, fetch_by_id, related)
- `utils/lineage_sdk.py` — MRO 注册新 Util
- **不要在 SDK 仓库加 FaaS 路由** — FaaS 路由在 des_rpc_i18n

**2. des_rpc_i18n（线上 FaaS 路由）**
- `libs/lineage_api/handlers.py` — 新建 handler 函数 (调 SDK 方法)
- `bytefaas/faas_sg.py` — 新建 Flask 路由 + import handler

**3. oceancloud_cli（CLI 命令）**
- `core/http_client.py` — 新建 fetch 方法 (HTTP 调 FaaS，必须支持 limit 参数)
- `core/<entity>.py` — 新建核心模块 (list_all/get/related)
- `core/client.py` — 新建业务方法 + bg_id 推导 + fallback
- `cli/cli.py` — 新建 click 命令组 (list/get/related)
- `pyproject.toml` — bump version (小版本递增，如 0.5.0→0.5.1)
- `CHANGELOG.md` — 添加版本条目

### 依赖顺序 & 上线流程

```
Step 1: oceancloud_sdk MR 合入 → 触发构建发布到 bytedpypi (版本号自动+1)
  ↓
Step 2: 更新 des_rpc_i18n/requirements.txt 的 SDK 版本号 → FaaS MR 合入 + 部署
  ↓
Step 3: oceancloud_cli MR 合入
```

SDK 和 des_rpc_i18n 可以并行 review，但 **SDK 必须先部署**，否则 FaaS import 新方法会报 ImportError。

### 版本与依赖

| 仓库 | 版本来源 | 需手动改？ |
|------|---------|:---:|
| **oceancloud_sdk** | `BUILD_VERSION` 环境变量自动生成 | ❌ |
| **des_rpc_i18n** | ByteFaaS 部署平台管理 | ❌ |
| **oceancloud_cli** | `pyproject.toml` 手动管理 | ✅ |

**⚠️ des_rpc_i18n/requirements.txt 硬锁 SDK 版本**（如 `bytedance.oceancloud_sdk==0.0.313`）。SDK 发新版后必须同步更新，否则 FaaS 部署后 import 新方法报 ImportError。

### 易错点

1. **oceancloud_sdk 不应包含 FaaS 代码**：faas/app.py/main.py/Dockerfile 等不属于 SDK，FaaS 路由在 des_rpc_i18n
2. **SDK 新增不影响线上流量**：纯新增方法/类，不覆盖已有方法，部署安全
3. **版本号必须 bump**：CLI 每次 merge 前 pyproject.toml + CHANGELOG.md 都要更新
4. **bg_id 前缀**：EF=`fea_`, RF=`raw_fea_academy_`/`raw_fea_elements_`, UE=`ue_`, LR=`lr_`, Tag=`tag_`, DataFlow=`dataflow_`, Model=`model_{region}:`
5. **need_edges 参数**：chain query 端点必须传 `need_edges=True`，否则边数据为空
6. **des_rpc_i18n requirements.txt**：SDK 发新版本后必须同步更新，否则 FaaS import 新方法报 ImportError
7. **http_client.py 的 list 方法必须支持 limit 参数**：与 fetch_all_models(limit=0) 保持一致

## MR 代码审查（★★★★★）

每次提 MR 前必须跑代码审查，不依赖 AIME 机器人的自动扫描。

### 触发方式

```bash
# 方式 1: 审查 MR（推荐）
/agent code-reviewer https://code.byted.org/ad/oceancloud_cli/merge_requests/31

# 方式 2: 审查本地 diff
/agent code-reviewer HEAD~3..HEAD

# 方式 3: 审查当前分支 vs master
/agent code-reviewer origin/master..HEAD
```

### 审查维度

| 维度 | 检查内容 | 适用 |
|------|---------|------|
| **安全** | SQL 注入、命令注入、硬编码 token、路径遍历、正则 DoS、不安全反序列化、SSRF | 所有项目 |
| **正确性** | 异常吞没、类型安全、返回值一致性、并发安全、资源泄漏、死代码、off-by-one | 所有项目 |
| **项目规范** | CLAUDE.md 声明的命名/参数/禁用模式、版本 bump、依赖锁定、新端点缺测试 | 读取 CLAUDE.md |
| **代码质量** | 重复代码、未使用 import、过度嵌套、魔法数字、注释过时 | 所有项目 |

### 正确的审查时序（★★★★★）

```
代码写完 → code-reviewer 审查 → 修完所有 CONFIRMED → 提 MR → AIME 自动扫
              ↑                                        ↑
         MR 之前，你主动跑                          MR 之后，GitLab 自动触发
```

**必须先跑 code-reviewer 再提 MR**。原因：
1. 提前发现 CONFIRMED 问题，MR 干净，reviewer 看到的是已修过的代码
2. 减少 MR 往返轮次（不提→被打回→修→再提）
3. AIME 只覆盖通用规则，项目特有规范（bg_id 前缀、need_edges 等）只有 code-reviewer 能查

### 审查流程

1. **获取 diff** — MR URL（GitLab API）或本地 git diff
2. **并行 4 维度审查** — 每个维度一个子 Agent
3. **Adversarial verify** — 每个 finding 一个反方 Agent 尝试反驳
4. **ReportFindings 输出** — CONFIRMED 必须修，PLAUSIBLE 建议修
5. **修完所有 CONFIRMED 后再提 MR**

### 与 AIME 的关系

| | code-reviewer | AIME |
|---|---|---|
| 触发时机 | **MR 提交前**（你主动跑） | MR 创建后（GitLab 自动触发） |
| 覆盖面 | 业务逻辑 + 项目特有规范 | 语法/框架层面 |
| 误报率 | 较低（adversarial verify 过滤） | 较高（通用规则） |
| 可定制 | 可在 CLAUDE.md 追加审查规则 | 不可定制 |

**先 code-reviewer 后 AIME**：code-reviewer 提前拦截项目特有问题 → MR 干净 → AIME 补扫通用规则。
