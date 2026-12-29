# 当前版本维护说明

当前文稿与题面阅读目录为tasks/；实际运行时的冻结原件仍按内部映射追溯，不按当前展示题号猜测原始路径。

生成与检查需要本机Python和Node.js命令可用。Node.js只执行离线总表脚本的合成DOM检查，不访问网络或启动产品。

- 生成当前文稿、语义校验和离线包：python -B build_current_evaluation.py
- 发布回归测试：python -B -m unittest discover -s tests -q
- 日志、工作区与评分测试：python -B -m unittest discover -s obs/tests -q

发布检查会对照冻结来源检查逐轮结果、H分、统计及排名，检查证据引用和指纹，并逐行运行总表脚本核对证据目标。原始证据与已锁定评分保持原样。

[项目修正记录](PROJECT-AUDIT.md) · [内部映射](preflight/current-20261229/provenance.json)
