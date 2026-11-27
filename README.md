# 智习 · AI 刷题助手

一个用于 IT 工作室考核的综合小项目：输入想练的主题和难度，由 AI（或内置题库）出题，作答后自动判分并给出逐题解析。

**项目覆盖考核要求的方式**：前端 + 后端 + AI 调用 + Git 流程全部覆盖，Docker 作为可选补充；没有 API Key、甚至断网时也能完整演示整条链路。

---

## 1. 项目需求与功能

| 痛点 | 本项目做法 |
| --- | --- |
| 想刷题但找不到合适的题 | 输入任意主题，AI 即时出题；内置题库兜底：高等数学 26 道、概率论 7 道、Python 5 道、计算机网络 5 道、通用 5 道 |
| 做完题不知道错在哪 | 判分后逐题给出解析，AI 模式下针对错题生成个性化讲解 |
| 练过就忘 | 首页展示最近 5 次练习记录（浏览器 localStorage） |
| 现场演示怕网络/Key 出问题 | 自动降级：AI 调用失败 → 内置题库 + 规则解析，功能不中断 |

页面流程：**配置主题 → 逐题作答 → 提交 → 查看得分与解析 → 再练一套**

## 2. 技术栈与考核点对应

| 板块 | 选型 | 体现位置 |
| --- | --- | --- |
| 前端 | Vue 3 + Vite（Composition API） | `frontend/src/`，三个视图组件 + 统一 API 层 |
| 后端 | Python + FastAPI + Pydantic | `backend/app/main.py`、`models.py`、`services/` |
| AI | DeepSeek（OpenAI 兼容接口，标准库 urllib 调用） | `backend/app/services/ai_client.py` |
| Git | 本地仓库 + 功能分支 + 合并 + 多次提交 | 见第 8 节 |
| Docker | 后端 Dockerfile + compose 编排（可选） | `backend/Dockerfile`、`docker-compose.yml` |

> 密钥只放在后端环境变量里，前端看不到，符合基本安全实践。

## 3. 目录结构

```
ai-quiz-assistant/
├── README.md                 # 本文件
├── 答辩指南.md                # 展示话术 + 关键代码点 + 追问预案
├── .gitignore
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env.example          # 复制为 .env 后填 Key（可选）
│   └── app/
│       ├── main.py           # FastAPI 入口与接口
│       ├── config.py         # 配置读取（自解析 .env）
│       ├── models.py         # Pydantic 数据契约
│       ├── handwritten.py    # ★ 留给你手写的两个小函数
│       ├── data/
│       │   └── extended_bank.json # 扩展题库（可编辑、可热加载、可新增）
│       ├── services/
│       │   ├── ai_client.py       # DeepSeek 请求与 JSON 容错解析
│       │   ├── question_bank.py   # 内置基础题库（稳定不动）
│       │   ├── bank_manager.py    # 题库模块：合并/分类/抽题/统计/新增
│       │   └── quiz_service.py    # 出题/判分主流程
│       └── tests/test_quiz.py
└── frontend/
    ├── package.json
    ├── vite.config.js        # /api 代理到 8000
    ├── index.html
    └── src/
        ├── main.js
        ├── App.vue           # 状态机：setup / quiz / result / bank
        ├── api.js            # fetch 封装
        ├── styles.css
        ├── utils/
        │   └── mastery.js    # localStorage 掌握状态
        └── components/
            ├── QuizSetup.vue    # 配置：学科/知识点/抽题模式/题数
            ├── QuizResult.vue   # 结果 + 题目刷完后的刷新入口
            └── BankManager.vue  # 题库管理页：统计/新增/批量导入/重置
```

## 4. 快速开始

需要：Python 3.10+、Node.js 18+。

> **最快方式（本机）**：直接双击项目根目录的 `start-dev.bat`，它会自动启动后端和前端两个窗口，然后浏览器打开 <http://localhost:5173>。脚本会自动读取当前 WorkBuddy 的 Node 版本，不受版本升级影响。关掉那两个「Quiz」窗口即可停止服务。

下面是手动启动方式（换机器时用）：

**① 启动后端**

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash；PowerShell 用 .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

打开 <http://localhost:8000/docs> 可以看到自动生成的接口文档。

**② 启动前端（另开一个终端）**

```bash
cd frontend
npm install
npm run dev
```

打开 <http://localhost:5173>。前端 `/api` 请求会由 Vite 代理转发到后端 8000 端口。

**③ （可选）开启 AI 出题**

```bash
cd backend
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY，重启后端
```

不填 Key 时页面右上角显示「题库模式」，功能完全可用；填了显示「AI 模式」。

## 5. API 接口

| 方法 | 路径 | 说明 | 请求体示例 |
| --- | --- | --- | --- |
| GET | `/api/health` | 健康检查，返回是否启用 AI | — |
| GET | `/api/topics` | 学科、题数与知识点分类 | — |
| GET | `/api/bank/stats` | 题库总览（分学科/分类/难度/题型/来源） | — |
| POST | `/api/bank/questions` | 新增题目到扩展题库 | `{"topic":"概率论","difficulty":"easy","type":"single","stem":"...","options":["A","B","C","D"],"answer":"A","explanation":"..."}` |
| POST | `/api/bank/reload` | 热加载题库文件 | — |
| POST | `/api/quiz/generate` | 出题，返回题目 + `exhausted` 标记 | `{"topic":"概率论","category":"随机事件","mode":"unmastered","mastered_keys":[],"count":8}` |
| POST | `/api/quiz/grade` | 判分，逐题结果带 `key`/`category` | `{"session_id":"xxx","answers":[{"question_id":1,"answer":"A"}]}` |

参数由 Pydantic 校验：`count` 1~20，难度 `easy/medium/hard`，题型 `single/judge`，抽题模式 `all/unmastered/mixed`；不合法直接返回 422。
题库现有 **154 道题**（内置 48 + 扩展 106）、31 个知识点分类；详细说明见 `题库功能方案.md`。

## 6. 核心链路

```
浏览器 Vue 组件
  → src/api.js (fetch /api/...)
  → Vite dev proxy → FastAPI 路由
  → quiz_service.create_quiz()
      ├─ AI 可用 → ai_client.generate_questions() → DeepSeek → 解析 JSON → 校验
      └─ 失败/无 Key → bank_manager.sample() → 按学科/知识点/掌握状态分层抽题
  → 返回 session_id + 题目 + exhausted（题量不足标记）
浏览器作答 → POST /api/quiz/grade
  → quiz_service.grade_quiz() → handwritten.calculate_score() 判分
      └─ 错题尝试 ai_client.generate_explanations()，失败用题库解析
  → Vue 结果页渲染 → 按题目 key 更新 localStorage 掌握状态
  → 题目刷完时提供：重新抽题 / 重置掌握 / 新增题目
```

关键点：**AI 是增强项而不是依赖项**，任何第三方故障都通过 `try/except + 降级` 转化为可用结果。

## 7. 测试

```bash
cd backend
pytest -q
```

16 个用例覆盖健康检查、主题列表、完整出题判分链路、不存在的 session、参数校验，概率论题库未变、高数题库规模与覆盖度、高数全流程、中文学科名匹配，两条单选答案取值回归测试（按下标提交 `A/B/C/D` 判对、旧前端提交选项文本时按位置反推兜底），以及题库模块相关测试：154 题规模与来源标记、知识点筛选、未掌握模式耗尽标记、出题接口透传耗尽状态、新增题目与热加载（用临时文件，不污染真实题库）。

## 8. Git 流程

项目已初始化本地仓库并完成多次提交：后端骨架、前端界面、文档与修正。前端在 `feature/frontend` 分支开发后合并回 main（快进合并，所以历史是线性的）。查看：

```bash
cd ai-quiz-assistant
git log --oneline --all
git status
```

推送到你自己的 Gitee / GitHub 私有仓库（把 URL 换成你自己的）：

```bash
git remote add origin https://gitee.com/你的用户名/ai-quiz-assistant.git
git branch -M main
git push -u origin main
```

如果仓库里已有 README 造成冲突，先执行 `git pull origin main --allow-unrelated-histories` 再 push。

## 9. Docker（可选加分项）

```bash
docker compose up --build
```

只启动后端（8000）；前端仍在本地 `npm run dev`。镜像构建过程写在 `backend/Dockerfile` 里。

## 10. ★ 手写代码区

考核明确要求「必须有手写代码的部分」。`backend/app/handwritten.py` 里的两个函数（`normalize_answer`、`calculate_score`）是专门留给你的：

1. 打开文件，删掉这两个函数的函数体；
2. 按文件里的算法说明自己敲一遍（各约 5 行）；
3. 跑 `pytest -q` 确认全绿，再跑一遍完整演示。

参考实现就写在同文件里（读懂后删掉重写），详细讲解见 `答辩指南.md`。其余代码可解释为「AI 辅助生成 + 我逐段读懂并验证」。

## 11. 常见问题

- **页面提示「后端未连接」**：后端没启动，或端口被占用；确认 8000 端口可访问 `http://localhost:8000/api/health`。
- **页面显示题库模式**：正常现象，没有配置 DeepSeek Key；演示时可以直接说这是刻意设计的离线降级能力。
- **提交后 404「题目会话不存在」**：后端重启过，内存里的 session 清空了，重新出题即可。
- **想部署到服务器**：构建 `npm run build` 后用 Nginx 托管 `dist/`，并设置 `VITE_API_BASE_URL` 指向后端域名。
