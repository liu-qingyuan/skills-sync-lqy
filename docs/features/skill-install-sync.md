---
{
  "paths": [
    "scripts/sync_installed_project_skills.py",
    "setup",
    "scripts/tests/test_skill_maintenance.py"
  ],
  "fingerprint": "sha256:ba085d6d6e30752484efbd50edcbd6d0d2d67be3bb5c99cc240b52335b9443e6"
}
---

# 已安装 skills 同步与初始化

## 当前行为

只更新已有同名 installable skills，整目录复制，支持 dry-run；符号链接安装跟随其目标，跳过并在输出中列出，不删除链接；项目事实、明确关闭决定和门禁资产在安装目录外保留；仅同步 skills 不会直接安装 hooks，首次默认启用由后续 setup 或实施交付处理，工具升级仍需 install。根 ./setup 仍仅复制架构 AGENTS，不同内容先备份，不安装 hooks、改标签或启动 Ralph。

## 限制与剩余

不合并已安装 skill 的本地定制、不新增未安装 skill、不自动移除已退役 skill、不自动更新项目工具或复核业务事实。Windows 无符号链接权限时跳过链接安装用例。
