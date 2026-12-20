# DSH T1 Run-04 验收与取证

- Run ID: `t1-dsh-trial-20261220T061523Z-c72320`
- Dispatch: `dispatch-0f85eb6d283741d7b508bed9d6b6d632`
- 正式入口：VMware Tools `vmrun`，DSH headless CLI
- DSH 版本：`0.2.2-rc.5`；VM package manifest SHA-256 见证据清单
- 配置模型：`deepseek-flash`；服务端实际模型 ID 未返回
- 权限：`workspace-write`；approval `never`；独立工作区与 DSH_HOME
- 冻结题面 SHA-256：`8151338994e0bafbc9b18a41afb69f087b75be1561b78e7a512debcf474be054`
- 冻结输入 aggregate SHA-256：`57f596aa9bdd47135b1506dba28d2ae358bb8b6f944acadc5756711c1c38de57`（6 个输入完整）
- 产品进程退出码：0；顶层调用/完成结果：3/3；失败结果：0
- Checker：通过；inventory 6/6、extract 5/5；新增两个要求 CSV，6 个输入未改变
- evidence ZIP SHA-256：`32a6f34687a1f77ca8aa8d1a68504550733fa549db14b26403c785845bb7490f`

## 技能与子调用

本轮加载 `@deepseek-ai/dsh-base` 与 `@deepseek-ai/dsh-headless`。base patch 配置 `skill`/`tool-skill` 以及 `subagent`/`subagent_fork` 工具插件；顶层 JSONL 没有 skill 或 subagent 调用。native session 解压后仅有一条 `delegationDepth=0` root header，session 目录无子 session，可确认没有子调用。

候选 skill 清单仍未知。按 DSH skill filesystem 默认根检查：项目 `.dsh/skills`、项目 `.agents/skills`、隔离 DSH_HOME/skills、用户 `.dsh/skills` 均不存在；自定义目录为空、bundledSkillDir 未设置。用户 `.agents/skills` 位于只读工具允许根目录之外，未读取。运行前模型实际看到的 skill catalog 没有留存。

## 无效派发记录

首次派发 `dispatch-419e4245c96d45e09ab48ff74bb2ed9a` 错把模型名设成 `configured`，服务返回 `INVALID_REQUEST`，且没有任何产品工具调用。这是评测输入配置无效，不计产品样本；原始记录留在 `invalid-attempt/`。改为 Run-02/03 使用的 `deepseek-flash` 后，Run-04 正式完成并通过 checker。
