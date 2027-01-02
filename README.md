<p align="center">
  <picture><source media="(max-width: 640px)" srcset="./assets/studio-mobile.svg"><img src="./assets/studio.svg" width="100%" alt="Hi, I'm Xiaoke Lv (吕肖珂) · AI Agent &amp; LLM Systems Engineer · M.S. in Mathematics @ UESTC"></picture>
</p>

<p align="center">
  <a href="https://lv-xiaoke.github.io/lv-xiaoke/"><picture><source media="(max-width: 640px)" srcset="./assets/atlas-mobile.webp"><img src="./assets/atlas.webp" width="100%" alt="Explore My Universe · 打开交互式 3D 项目星图"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/stablyai/orca/pulls?q=is%3Apr+is%3Amerged+author%3Alv-xiaoke" title="Orca · View merged PRs by lv-xiaoke"><picture><source media="(max-width: 640px)" srcset="./assets/upstream/orca-mobile.svg"><img src="./assets/upstream/orca.svg" width="49%" alt="Orca · 修复主机状态显示、排序提示、浏览器与智能体问题。查看 lv-xiaoke 在该项目已合并的 PR。"></picture></a>
  <a href="https://github.com/farion1231/cc-switch/pulls?q=is%3Apr+is%3Amerged+author%3Alv-xiaoke" title="CC Switch · View merged PRs by lv-xiaoke"><picture><source media="(max-width: 640px)" srcset="./assets/upstream/cc-switch-mobile.svg"><img src="./assets/upstream/cc-switch.svg" width="49%" alt="CC Switch · 补全手输模型 ID 的参数，导出用量统计与请求日志。查看 lv-xiaoke 在该项目已合并的 PR。"></picture></a><br>
  <a href="https://github.com/kubernetes/kubernetes/pulls?q=is%3Apr+is%3Amerged+author%3Alv-xiaoke" title="Kubernetes · View merged PRs by lv-xiaoke"><picture><source media="(max-width: 640px)" srcset="./assets/upstream/kubernetes-mobile.svg"><img src="./assets/upstream/kubernetes.svg" width="49%" alt="Kubernetes · 支持从 fpath 自动加载 kubeadm 的 Zsh 补全脚本。查看 lv-xiaoke 在该项目已合并的 PR。"></picture></a>
  <a href="https://github.com/2dust/v2rayN/pulls?q=is%3Apr+is%3Amerged+author%3Alv-xiaoke" title="v2rayN · View merged PRs by lv-xiaoke"><picture><source media="(max-width: 640px)" srcset="./assets/upstream/v2rayn-mobile.svg"><img src="./assets/upstream/v2rayn.svg" width="49%" alt="v2rayN · 更新订阅时保留本地 Mux 设置，修复 macOS 上的 Xray TUN 路由问题。查看 lv-xiaoke 在该项目已合并的 PR。"></picture></a><br>
  <a href="https://github.com/rohitg00/agentmemory/pulls?q=is%3Apr+is%3Amerged+author%3Alv-xiaoke" title="AgentMemory · View merged PRs by lv-xiaoke"><picture><source media="(max-width: 640px)" srcset="./assets/upstream/agentmemory-mobile.svg"><img src="./assets/upstream/agentmemory.svg" width="49%" alt="AgentMemory · 将项目覆盖率排除在自动修复之外。查看 lv-xiaoke 在该项目已合并的 PR。"></picture></a>
  <a href="https://github.com/codexu/note-gen/pulls?q=is%3Apr+is%3Amerged+author%3Alv-xiaoke" title="NoteGen · View merged PRs by lv-xiaoke"><picture><source media="(max-width: 640px)" srcset="./assets/upstream/note-gen-mobile.svg"><img src="./assets/upstream/note-gen.svg" width="49%" alt="NoteGen · 支持一键展开或折叠全部大纲标题。查看 lv-xiaoke 在该项目已合并的 PR。"></picture></a>
</p>

<p align="center">
  <a href="https://lv-xiaoke.github.io/lv-xiaoke/"><strong>3D Atlas</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/lv-xiaoke?tab=repositories&amp;type=source">Projects</a> &nbsp; · &nbsp;
  <a href="#user-content-open-source">PRs</a> &nbsp; · &nbsp;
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

<!-- contributions:start -->

<p align="center">
  <a href="https://github.com/search?type=pullrequests&amp;q=author%3Alv-xiaoke+is%3Apr+is%3Apublic+-user%3Alv-xiaoke+is%3Amerged"><strong>30 merged PRs</strong></a> · 14 projects · <a href="https://github.com/lv-xiaoke?tab=repositories">Repositories</a>
</p>

## <a name="open-source-contributions"></a><img src="./assets/oss/chest.svg" width="34" align="absmiddle" alt="">Open source

<table>
<thead><tr><th align="left" width="230">Project</th><th align="right" width="148">Stars</th><th align="left" width="562">Pull requests &amp; status</th></tr></thead>
<tbody>
<tr>
<td><a href="https://github.com/stablyai/orca"><img src="./assets/oss/orca.svg" width="32" align="absmiddle" alt=""> Orca</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 230,442</td>
<td><details open><summary><strong>6 PRs</strong> <img src="./assets/oss/gem-cyan.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-cyan.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-cyan.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-cyan.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-cyan.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-cyan.svg" width="14" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/stablyai/orca/pull/99941" title="fix(diff): show new files in open Source Control section diffs · Merged 2027-01-01">#99941</a> fix(diff): show new files in open Source Control section diffs</summary><a href="https://github.com/stablyai/orca/pull/99404" title="fix(markdown-preview): find phrases across inline formatting · Merged 2026-12-31">#99404</a> fix(markdown-preview): find phrases across inline formatting<br><a href="https://github.com/stablyai/orca/pull/69864" title="fix(antigravity): prevent false /compact success for custom agents · Merged 2026-12-23">#69864</a> Prevent false /compact success for custom agents.<br><a href="https://github.com/stablyai/orca/pull/76101" title="fix(bots): hide the reorder indicator outside Manual sort · Merged 2026-12-21">#76101</a> Hide the reorder indicator outside Manual sort.<br><a href="https://github.com/stablyai/orca/pull/76102" title="fix(bots): show disconnected hosts in the collapsed Bots bar · Merged 2026-12-21">#76102</a> Show disconnected hosts in the collapsed Bots bar.<br><a href="https://github.com/stablyai/orca/pull/69789" title="fix(browser): skip extension frame lookup on failed loads without frame IDs · Merged 2026-12-15">#69789</a> Skip frame lookups when failed loads lack a frame ID.</details></td>
</tr>
<tr>
<td><a href="https://github.com/farion1231/cc-switch"><img src="./assets/oss/cc-switch.svg" width="32" align="absmiddle" alt=""> CC Switch</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 165,741</td>
<td><details open><summary><strong>2 PRs</strong> <img src="./assets/oss/gem-purple.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-purple.svg" width="14" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/farion1231/cc-switch/pull/11104" title="feat(pi): fill empty limits when a typed model ID loses focus · Merged 2026-12-30">#11104</a> Fill missing limits after a user types a model ID.</summary><a href="https://github.com/farion1231/cc-switch/pull/10732" title="feat(usage): export usage statistics and request logs to Excel and CSV · Merged 2026-12-28">#10732</a> Export usage stats and request logs to Excel and CSV.</details></td>
</tr>
<tr>
<td><a href="https://github.com/kubernetes/kubernetes"><img src="./assets/oss/kubernetes.svg" width="32" align="absmiddle" alt=""> Kuber&#8203;netes</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 128,126</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-blue.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/kubernetes/kubernetes/pull/145067" title="kubeadm: support autoloading zsh completions from fpath · Merged 2026-12-18">#145067</a> Autoload kubeadm completions from the zsh fpath.</td>
</tr>
<tr>
<td><a href="https://github.com/2dust/v2rayN"><img src="./assets/oss/v2rayn.svg" width="32" align="absmiddle" alt=""> v2rayN</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 124,346</td>
<td><details open><summary><strong>3 PRs</strong> <img src="./assets/oss/gem-blue.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-blue.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-blue.svg" width="14" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/2dust/v2rayN/pull/11000" title="fix: avoid false update notices when a core version probe fails · Merged 2026-12-31">#11000</a> fix: avoid false update notices when a core version probe fails</summary><a href="https://github.com/2dust/v2rayN/pull/10948" title="fix(tun): avoid zero-based IPv4 routes on macOS with Xray exclusions · Merged 2026-12-28">#10948</a> Avoid zero-based IPv4 routes on macOS with Xray TUN exclusions.<br><a href="https://github.com/2dust/v2rayN/pull/10922" title="fix(subscription): preserve local Mux settings when refreshing matching nodes · Merged 2026-12-26">#10922</a> Keep local Mux settings when refreshing subscriptions.</details></td>
</tr>
<tr>
<td><a href="https://github.com/ruvnet/ruflo"><img src="./assets/oss/ruflo.svg" width="32" align="absmiddle" alt=""> Ruflo</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 85,972</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-cyan.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/ruvnet/ruflo/pull/5481" title="fix(federation): pin plugin command examples and bump to 0.4.2 · Merged 2026-12-30">#5481</a> Pin the federation runtime in plugin examples.</td>
</tr>
<tr>
<td><a href="https://github.com/CherryHQ/cherry-studio"><img src="./assets/oss/cherry-studio.svg" width="32" align="absmiddle" alt=""> Cherry Studio</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 55,070</td>
<td><details open><summary><strong>5 PRs</strong> <img src="./assets/oss/gem-rose.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-rose.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-rose.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-rose.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-rose.svg" width="14" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/CherryHQ/cherry-studio/pull/30738" title="fix(composer): stop replaying dismissed slash queries before existing text · Merged 2026-12-30">#30738</a> Keep dismissed slash menus closed while typing.</summary><a href="https://github.com/CherryHQ/cherry-studio/pull/30724" title="fix(pi-runtime): route bare NUL output redirects to /dev/null in Windows Git Bash · Merged 2026-12-29">#30724</a> Fix NUL redirects in Windows Git Bash.<br><a href="https://github.com/CherryHQ/cherry-studio/pull/30720" title="docs(api-gateway): show how to list models and send a local chat request · Merged 2026-12-29">#30720</a> Show how to call the local gateway in Python.<br><a href="https://github.com/CherryHQ/cherry-studio/pull/30717" title="docs(website): link to the archived V1 guides from the version comparison · Merged 2026-12-29">#30717</a> Link to the archived V1 guides.<br><a href="https://github.com/CherryHQ/cherry-studio/pull/30723" title="fix(protocol): keep the AppImage URL handler pointed at the original executable · Merged 2026-12-29">#30723</a> Keep AppImage URL handlers working after remounts.</details></td>
</tr>
<tr>
<td><a href="https://github.com/rohitg00/agentmemory"><img src="./assets/oss/agentmemory.svg" width="32" align="absmiddle" alt=""> Agent&#8203;Memory</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 31,238</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-green.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/rohitg00/agentmemory/pull/2086" title="fix(diagnostics): exclude project coverage from automatic repairs · Merged 2026-12-27">#2086</a> Exclude project coverage from automatic repairs.</td>
</tr>
<tr>
<td><a href="https://github.com/monicahq/monica"><img src="./assets/oss/monica.svg" width="32" align="absmiddle" alt=""> Monica</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 26,528</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-purple.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/monicahq/monica/pull/8463" title="fix(possessions): require a return before marking an item sold · Merged 2026-12-30">#8463</a> Require a return before marking a loaned item as sold.</td>
</tr>
<tr>
<td><a href="https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep"><img src="./assets/oss/aris.svg" width="32" align="absmiddle" alt=""> ARIS</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 21,619</td>
<td><details open><summary><strong>5 PRs</strong> <img src="./assets/oss/gem-indigo.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-indigo.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-indigo.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-indigo.svg" width="14" align="absmiddle" alt=""><img src="./assets/oss/gem-indigo.svg" width="14" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/pull/606" title="docs(setup): walk through paper writing on Windows · Merged 2026-12-30">#606</a> Walk through writing a paper on Windows.</summary><a href="https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/pull/605" title="feat(research-wiki): link index entries to their Markdown notes · Merged 2026-12-30">#605</a> Link research wiki entries to their Markdown notes.<br><a href="https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/pull/604" title="docs(research-wiki): show how to ingest from local TeX and code · Merged 2026-12-30">#604</a> Show how to build wiki notes from local TeX and code.<br><a href="https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/pull/603" title="docs(feishu): distinguish bot chats from ARIS checkpoint replies · Merged 2026-12-30">#603</a> Clarify how Feishu chats and workflow replies differ.<br><a href="https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/pull/575" title="fix(feishu-notify): report skipped delivery when the bridge is down · Merged 2026-12-28">#575</a> Report skipped Feishu notifications when the bridge is down.</details></td>
</tr>
<tr>
<td><a href="https://github.com/darkroomengineering/lenis"><img src="./assets/oss/lenis.svg" width="32" align="absmiddle" alt=""> Lenis</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 18,138</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-rose.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/darkroomengineering/lenis/pull/674" title="fix(react): reflect the initial undefined Lenis context instance · Merged 2026-12-28">#674</a> Allow an undefined Lenis instance in the React context type.</td>
</tr>
<tr>
<td><a href="https://github.com/ageron/handson-ml3"><img src="./assets/oss/repo.svg" width="32" align="absmiddle" alt=""> handson-ml3</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 14,776</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-green.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/ageron/handson-ml3/pull/258" title="docs: clarify the channel requirement for DepthPool in chapter 14 · Merged 2027-01-01">#258</a> docs: clarify the channel requirement for DepthPool in chapter 14</td>
</tr>
<tr>
<td><a href="https://github.com/rybbit-io/rybbit"><img src="./assets/oss/rybbit.svg" width="32" align="absmiddle" alt=""> Rybbit</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 13,538</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-green.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/rybbit-io/rybbit/pull/1431" title="fix(server): remove stale source map reference from replay script · Merged 2026-12-28">#1431</a> Remove a broken source map reference from the replay script.</td>
</tr>
<tr>
<td><a href="https://github.com/codexu/note-gen"><img src="./assets/oss/note-gen.svg" width="32" align="absmiddle" alt=""> NoteGen</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 13,187</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-rose.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/codexu/note-gen/pull/1398" title="feat(#1319): collapse or expand all headings in the outline · Merged 2026-12-26">#1398</a> Expand or collapse all headings in the outline.</td>
</tr>
<tr>
<td><a href="https://github.com/gibbok/typescript-book"><img src="./assets/oss/typescript-book.svg" width="32" align="absmiddle" alt=""> Type&#8203;Script Book</a></td>
<td align="right"><img src="./assets/oss/star.svg" width="18" align="absmiddle" alt=""> 10,375</td>
<td><strong>1 PR</strong> <img src="./assets/oss/gem-indigo.svg" width="18" align="absmiddle" alt=""> <img src="./assets/merged.svg" width="16" align="absmiddle" alt="">&nbsp;Merged<br><a href="https://github.com/gibbok/typescript-book/pull/321" title="Sync three TypeScript examples in the Simplified Chinese edition · Merged 2026-12-26">#321</a> Sync three examples in the Chinese edition.</td>
</tr>
</tbody></table>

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
  <a href="https://lv-xiaoke.github.io/lv-xiaoke/activity.html?v=20260427"><picture>
    <source media="(max-width: 640px)" srcset="./docs/activity-mobile.svg">
    <img src="./docs/activity.svg" width="100%" alt="Starfall Run · A dragon collects gems. Open the calendar to explore daily commit totals.">
  </picture></a>
</p>

<p align="center">
  <a href="https://lv-xiaoke.github.io/lv-xiaoke/activity.html?v=20260427#commits">Daily commits</a> · <a href="./docs/activity-daily.csv">CSV</a>
</p>

<!-- Stack artwork uses Devicon v2.17.0 (https://github.com/devicons/devicon), MIT license in assets/DEVICON-LICENSE.txt. -->
