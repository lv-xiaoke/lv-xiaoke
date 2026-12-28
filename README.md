<p align="center">
  <picture><source media="(max-width: 640px)" srcset="./assets/studio-mobile.svg"><img src="./assets/studio.svg" width="100%" alt="Hi, I'm Xiaoke Lv (吕肖珂) · AI Agent &amp; LLM Systems Engineer · M.S. in Mathematics @ UESTC"></picture>
</p>

<p align="center">
  <a href="https://lv-xiaoke.github.io/lv-xiaoke/"><picture><source media="(max-width: 640px)" srcset="./assets/atlas-mobile.webp"><img src="./assets/atlas.webp" width="100%" alt="Explore My Universe · 打开交互式 3D 项目星图"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/lv-xiaoke/enterprise-rag-qa"><picture><source media="(max-width: 640px)" srcset="./assets/agent-mobile.webp"><img src="./assets/agent.webp" width="55%" alt="Enterprise Agent · 多步调用工具，追问缺失信息，恢复中断的会话。"></picture></a>
  <a href="https://github.com/lv-xiaoke/enterprise-rag-platform"><picture><source media="(max-width: 640px)" srcset="./assets/rag-mobile.webp"><img src="./assets/rag.webp" width="43%" alt="RAG Platform · 上传 PDF，提问并按页码核对答案。"></picture></a><br>
  <a href="https://github.com/lv-xiaoke/code_platform"><picture><source media="(max-width: 640px)" srcset="./assets/codetop-mobile.webp"><img src="./assets/codetop.webp" width="45%" alt="CodeTop Local · 筛选高频面试题，在本地运行代码。"></picture></a>
  <a href="https://github.com/lv-xiaoke/lesson-video-studio"><picture><source media="(max-width: 640px)" srcset="./assets/studio-video-mobile.webp"><img src="./assets/studio-video.webp" width="53%" alt="知帧 · 编写讲稿、配音、预览和导出教学视频。"></picture></a><br>
  <a href="https://github.com/lv-xiaoke/zhiguang"><picture><source media="(max-width: 640px)" srcset="./assets/zhiguang-mobile.webp"><img src="./assets/zhiguang.webp" width="52%" alt="知光 · 知识社区、智能摘要与问答。"></picture></a>
  <a href="#user-content-open-source-contributions"><picture><source media="(max-width: 640px)" srcset="./assets/opensource-mobile.webp"><img src="./assets/opensource.webp" width="46%" alt="Open Source · 查看已合并的开源贡献。"></picture></a>
</p>

<p align="center">
  <a href="https://lv-xiaoke.github.io/lv-xiaoke/"><strong>3D Atlas</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/lv-xiaoke?tab=repositories&amp;type=source">Projects</a> &nbsp; · &nbsp;
  <a href="#user-content-open-source-contributions">PRs</a> &nbsp; · &nbsp;
  <a href="#user-content-tech-stack">Stack</a>
</p>

<details>
<summary><strong>Project index</strong> · 项目介绍与评测</summary>

**Xiaoke Lv（吕肖珂）** · M.S. in Mathematics @ UESTC · AI Agent & LLM Systems Engineer

专注于 **AI Agent 运行时可靠性、多智能体编排与企业级 RAG**，关注长程工具调用、有状态协议（MCP）容错、检索评测与高可靠后端。

**[企业智能体助手 · Enterprise Agent](https://github.com/lv-xiaoke/enterprise-rag-qa)**<br>
结合公司制度与个人记录查报销、写周报。智能体在信息不足时追问，按权限调用工具，重启后能继续对话。演示使用模拟数据。<br>
LangGraph · FastAPI · Chroma · BGE + BM25 + RRF · SSE<br>
[验证记录](https://github.com/lv-xiaoke/enterprise-rag-qa/blob/main/docs/project-one-agent-evaluation.md)涵盖 114 项通过的自动化测试和 40 个场景、46 轮交互的确定性评测。

**[企业知识库 · RAG Platform](https://github.com/lv-xiaoke/enterprise-rag-platform)**<br>
上传制度 PDF，提问后可按文件、页码和原文片段核对回答。支持用户资源隔离、引用快照和可取消的流式输出。<br>
FastAPI · React · TypeScript · PostgreSQL / pgvector · Docker<br>
92 项自动化测试通过。在[基线评测](https://github.com/lv-xiaoke/enterprise-rag-platform/blob/main/docs/evaluation-report.md)的 12 道可回答题上，检索 Recall@3 为 97.22%，MRR@3 为 95.83%。

**[CodeTop Local · 本地算法工作台](https://github.com/lv-xiaoke/code_platform)**<br>
筛选公司高频题、运行代码、向 AI 助教提问并备份学习记录。[桌面版 v1.6.0](https://github.com/lv-xiaoke/code_platform/releases/tag/v1.6.0) 提供 Python 练习，源码还支持 C、C++、Java 和 JavaScript。<br>
Python · FastAPI · React · SQLite · Docker

**[知帧 · Lesson Video Studio](https://github.com/lv-xiaoke/lesson-video-studio)**<br>
从课程提纲起草讲稿，逐节编辑分镜，选择语音合成引擎或本地 ZipVoice，预览并导出带配音的 MP4。<br>
Next.js · TypeScript · Remotion · Python · SQLite

**[知光 · Knowledge Community](https://github.com/lv-xiaoke/zhiguang)**<br>
在知识社区中阅读讨论、生成摘要并追问。后端用 Redis 和 Lua 实现原子计数，通过 Outbox、Canal 和 Kafka 传递异步事件。<br>
Java 21 · Spring Boot · Redis · Kafka · Spring AI

</details>

## <img src="./assets/trophy.svg" width="32" align="absmiddle" alt="">Open Source Contributions

<!-- contributions:start -->

**[10 merged PRs](https://github.com/search?type=pullrequests&q=author%3Alv-xiaoke+is%3Apr+is%3Apublic+-user%3Alv-xiaoke+is%3Amerged)** · **7 projects**

<table>
<thead><tr><th align="left" width="280">Project</th><th align="left" width="410">PRs</th><th width="180">Status</th></tr></thead>
<tbody>
<tr><td><a href="https://github.com/stablyai/orca"><img src="https://github.com/stablyai.png?size=40" width="20" alt="" align="absmiddle"> <strong>Orca</strong></a></td><td><a href="https://github.com/stablyai/orca/pull/76102">#76102</a> <a href="https://github.com/stablyai/orca/pull/76101">#76101</a> <a href="https://github.com/stablyai/orca/pull/69864">#69864</a> <a href="https://github.com/stablyai/orca/pull/69789">#69789</a></td><td align="center"><img src="./assets/merged.svg" width="16" alt="" align="absmiddle"> Merged</td></tr>
<tr><td><a href="https://github.com/kubernetes/kubernetes"><img src="https://github.com/kubernetes.png?size=40" width="20" alt="" align="absmiddle"> <strong>Kubernetes</strong></a></td><td><a href="https://github.com/kubernetes/kubernetes/pull/145067">#145067</a></td><td align="center"><img src="./assets/merged.svg" width="16" alt="" align="absmiddle"> Merged</td></tr>
<tr><td><a href="https://github.com/farion1231/cc-switch"><img src="https://github.com/farion1231.png?size=40" width="20" alt="" align="absmiddle"> <strong>CC Switch</strong></a></td><td><a href="https://github.com/farion1231/cc-switch/pull/10732">#10732</a></td><td align="center"><img src="./assets/merged.svg" width="16" alt="" align="absmiddle"> Merged</td></tr>
<tr><td><a href="https://github.com/rohitg00/agentmemory"><img src="https://github.com/rohitg00.png?size=40" width="20" alt="" align="absmiddle"> <strong>AgentMemory</strong></a></td><td><a href="https://github.com/rohitg00/agentmemory/pull/2086">#2086</a></td><td align="center"><img src="./assets/merged.svg" width="16" alt="" align="absmiddle"> Merged</td></tr>
</tbody></table>

<details>
<summary>View all contributions</summary>

**[stablyai/orca](https://github.com/stablyai/orca)** · 218,012 stars

- [#69864](https://github.com/stablyai/orca/pull/69864) fix(antigravity): prevent false /compact success for custom agents · 2026-12-23
- [#76101](https://github.com/stablyai/orca/pull/76101) fix(bots): hide the reorder indicator outside Manual sort · 2026-12-21
- [#76102](https://github.com/stablyai/orca/pull/76102) fix(bots): show disconnected hosts in the collapsed Bots bar · 2026-12-21
- [#69789](https://github.com/stablyai/orca/pull/69789) fix(browser): skip extension frame lookup on failed loads without frame IDs · 2026-12-15

**[kubernetes/kubernetes](https://github.com/kubernetes/kubernetes)** · 127,950 stars

- [#145067](https://github.com/kubernetes/kubernetes/pull/145067) kubeadm: support autoloading zsh completions from fpath · 2026-12-18

**[farion1231/cc-switch](https://github.com/farion1231/cc-switch)** · 164,531 stars

- [#10732](https://github.com/farion1231/cc-switch/pull/10732) feat(usage): export usage statistics and request logs to Excel and CSV · 2026-12-28

**[rohitg00/agentmemory](https://github.com/rohitg00/agentmemory)** · 31,154 stars

- [#2086](https://github.com/rohitg00/agentmemory/pull/2086) fix(diagnostics): exclude project coverage from automatic repairs · 2026-12-27

**[gibbok/typescript-book](https://github.com/gibbok/typescript-book)** · 10,371 stars

- [#321](https://github.com/gibbok/typescript-book/pull/321) Sync three TypeScript examples in the Simplified Chinese edition · 2026-12-26

**[2dust/v2rayN](https://github.com/2dust/v2rayN)** · 123,899 stars

- [#10922](https://github.com/2dust/v2rayN/pull/10922) fix(subscription): preserve local Mux settings when refreshing matching nodes · 2026-12-26

**[codexu/note-gen](https://github.com/codexu/note-gen)** · 13,176 stars

- [#1398](https://github.com/codexu/note-gen/pull/1398) feat(#1319): collapse or expand all headings in the outline · 2026-12-26

</details>

<!-- contributions:end -->

## <img src="./assets/toolbox.svg" width="32" align="absmiddle" alt="">Tech Stack

<p align="center">
  <picture><source media="(max-width: 640px)" srcset="./assets/stack-mobile.webp"><img src="./assets/stack.webp" width="100%" alt="Python, TypeScript, Java, Go, React, FastAPI, PostgreSQL, Redis, Docker, Linux"></picture>
</p>

<details>
<summary>Languages, frameworks &amp; infrastructure</summary>

- **Languages:** Python · TypeScript · Java · Go · SQL
- **Agent & LLM Engineering:** LangGraph · MCP (Model Context Protocol) · Hybrid RAG (Dense + BM25 + RRF) · Context Engineering · Agent Eval
- **Backend & Infrastructure:** FastAPI · Spring Boot · PostgreSQL (`pgvector`) · Redis · Kafka · Docker · Linux

</details>

<p align="center">
  <img src="./assets/activity.svg" width="100%" alt="Public GitHub activity for lv-xiaoke over the last year, refreshed daily.">
</p>

<!-- Stack artwork uses Devicon v2.17.0 (https://github.com/devicons/devicon), MIT license in assets/DEVICON-LICENSE.txt. -->
