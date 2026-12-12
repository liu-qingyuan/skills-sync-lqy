---
{
  "paths": [
    "skills/matt-lqy-core/setup-matt-pocock-skills-lqy/**",
    ".feature-docs/**",
    "AGENTS.md",
    "docs/agents/feature-docs.md",
    "skills/matt-lqy-core/setup-matt-pocock-skills-lqy/tests/test_feature_docs.py",
    "scripts/tests/test_skill_maintenance.py"
  ],
  "fingerprint": "sha256:988a9575b7dc29db7329ee3715d42c5f5193c4541fd8b179b0a1ea9fde80eae8"
}
---

# Feature 当前事实与本地门禁

## 当前行为

单个标准库工具提供 install/list/check/review；paths/fingerprint 绑定当前事实，旧格式兼容。记录门禁默认开启，不要求预先运行 setup 或写授权标记，包括尚未安装门禁的旧项目。尚无真实能力或业务测试未通过时暂缓，不造记录或装 hooks；条件具备后由单票交付者或整合者在 review 前首次启用并将资产一并交付。明确关闭和 hooks 冲突优先处理。review 只解析指定页，不被其他未完成页阻断；独立页面可并行复核，整合者串行交付。pre-commit 查完整 index，pre-push 查实际 tip，缺失／未归属／过期阻断交付。记录检查通过后，受管 pre-commit 接着运行项目自有、可执行的 `.githooks/pre-commit`（不归门禁管，失败同样拒绝提交），项目加检查不必改受管资产。安装只追加范围，保留事实并拒绝覆盖定制 hooks/资产。工作区按 Git 的存储结果比较：会被 Git 转成 LF 的 CRLF 文本按 LF 计算，`core.fileMode=false` 时文件模式取 index；此时安装把门禁资产以 `+x` 暂存，其他平台 clone 后仍可执行。启动器依次尝试 `python3`、`python`。

## 限制与剩余

默认启用由 skills 在 setup 或已授权实施交付时执行，CLI 不自动调度安装；只读调查和仅同步 skills 不安装 hooks。合同测试和真实 Git 流程测试不等于真实模型接续 smoke。不判断散文真假、不跑业务测试或硬限制 issue 关闭；不提供写锁，同文件和共享 Git/build 不能并发写。hooks 可绕过。clone 需恢复安装；在 macOS 与 Windows（Git for Windows）验证，Linux 未本地验证；Windows 无符号链接权限时跳过链接用例，可执行位用例只在 POSIX 运行。只纳管索引列出的能力。
