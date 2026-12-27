# Hi, I'm Xiaoke Lv (吕肖珂)

**M.S. in Mathematics @ UESTC** · **AI Agent & LLM Systems Engineer**

专注于 **AI Agent 运行时可靠性、多智能体编排（Multi-Agent）与企业级 RAG 系统工程**，关注长程工具调用链、有状态协议（MCP）容错、检索评测闭环与高可靠后端架构。

- **Languages:** Python · TypeScript · Java · Go · SQL
- **Agent & LLM Engineering:** LangGraph · MCP (Model Context Protocol) · Hybrid RAG (Dense + BM25 + RRF) · Context Engineering · Agent Eval
- **Backend & Infrastructure:** FastAPI · Spring Boot · PostgreSQL (`pgvector`) · Redis · Kafka · Docker · Linux

---

## Featured Projects

| Project | Stack | Highlights |
| :--- | :--- | :--- |
| **[enterprise-rag-qa](https://github.com/lv-xiaoke/enterprise-rag-qa)**<br>企业业务多步协同智能体助手 | `Python` `LangGraph` `FastAPI` `Chroma` `SSE` | 基于 `StateGraph` 构建意图路由、缺参追问与多步工具调用闭环；实现 BGE + BM25 + RRF 混合检索、`ContextVar` 权限隔离与跨重启会话恢复；配套 **114 项自动化测试** 与 **40 场景 / 46 轮确定性评测基线**。 |
| **[enterprise-rag-platform](https://github.com/lv-xiaoke/enterprise-rag-platform)**<br>企业私有知识库问答平台 | `FastAPI` `React` `TypeScript` `pgvector` `Docker` | 支持多租户资源隔离、PDF 解析切分、阈值向量检索、引用快照溯源（文件/页码/分块）与可取消 POST SSE 流式输出；检索基线 **Recall@3 97.22% / MRR@3 95.83%**，通过 **92 项前后端与 E2E 测试**。 |
| **[code_platform](https://github.com/lv-xiaoke/code_platform)**<br>CodeTop Local 本地算法工作台 | `Python` `FastAPI` `React` `SQLite` `Docker` | 支持 Python / C++17 / Java 21 / Node.js 多语言本地及容器隔离执行、高频题筛选、学习记录备份恢复与 AI 助教；已发布跨平台桌面安装包（`v1.6.0`）。 |
| **[lesson-video-studio](https://github.com/lv-xiaoke/lesson-video-studio)**<br>知帧 · AI 教学视频制作工作台 | `Next.js` `TypeScript` `Remotion` `Python` `SQLite` | 本地优先的四步教学视频流水线（LLM 讲稿生成 → 分镜编排 → 多引擎 TTS / 本地 ZipVoice 音色克隆 → Remotion 预览与后台 MP4 渲染导出）。 |
| **[zhiguang](https://github.com/lv-xiaoke/zhiguang)**<br>知光 · 高并发知识社区系统 | `Java 21` `Spring Boot` `Redis/Lua` `Kafka` `Spring AI` | 实现 RS256 双 Token + Redis 白名单认证、自定义 SDS 紧凑二进制计数与 Lua 原子更新、Outbox + Canal + Kafka 异步事件流及 Spring AI 智能摘要问答。 |

---

## Open Source Contributions

仅展示已合入上游主干（Merged）的外部开源贡献（由 GitHub Actions 每日自动同步）：

<!-- contributions:start -->

| Project | Stars | Pull Request | Merged |
| :--- | ---: | :--- | :--- |
| [stablyai/orca](https://github.com/stablyai/orca) | 215,736 | [#76102](https://github.com/stablyai/orca/pull/76102) fix(bots): show disconnected hosts in the collapsed Bots bar | 2026-12 |
| [stablyai/orca](https://github.com/stablyai/orca) | 215,736 | [#76101](https://github.com/stablyai/orca/pull/76101) fix(bots): hide the reorder indicator outside Manual sort | 2026-12 |
| [stablyai/orca](https://github.com/stablyai/orca) | 215,736 | [#69864](https://github.com/stablyai/orca/pull/69864) fix(antigravity): prevent false /compact success for custom agents | 2026-12 |
| [stablyai/orca](https://github.com/stablyai/orca) | 215,736 | [#69789](https://github.com/stablyai/orca/pull/69789) fix(browser): skip extension frame lookup on failed loads without frame IDs | 2026-12 |
| [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) | 127,930 | [#145067](https://github.com/kubernetes/kubernetes/pull/145067) kubeadm: support autoloading zsh completions from fpath | 2026-12 |
| [2dust/v2rayN](https://github.com/2dust/v2rayN) | 123,833 | [#10922](https://github.com/2dust/v2rayN/pull/10922) fix(subscription): preserve local Mux settings when refreshing matching nodes | 2026-12 |
| [codexu/note-gen](https://github.com/codexu/note-gen) | 13,170 | [#1398](https://github.com/codexu/note-gen/pull/1398) feat(#1319): collapse or expand all headings in the outline | 2026-12 |
| [gibbok/typescript-book](https://github.com/gibbok/typescript-book) | 10,370 | [#321](https://github.com/gibbok/typescript-book/pull/321) Sync three TypeScript examples in the Simplified Chinese edition | 2026-12 |

<!-- contributions:end -->
