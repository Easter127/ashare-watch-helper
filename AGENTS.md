# ashare-watch-helper — Agent 工作约定

> 本文件约束在本仓库上工作的 AI Agent 与协作者。目的是让改动可追溯、产物不入库、本机信息不外泄。

## 工作目录

- 一切改动、构建、提交都在**本仓库根目录**内进行，不要另建工作副本。
- **禁止**在桌面、下载目录、用户目录或系统临时目录里创建项目副本 / 工作副本 / 构建产物。
- 临时脚本与中间产物只放在仓库内已被忽略的目录（`build_work/`）或系统临时目录，结束后清理。
- 会话 / IDE 的工作目录一律选仓库根目录；不要在别处建同名或带序号的目录（如 `22`、`222` 这类无语义命名）。

## 构建

- `python build_exe.py` 打包，产物落在 `dist/`（目标 exe 被占用时自动退到 `dist_2/`）。
- 构建产物（`dist*/`、`build/`、`build_work/`、`*.spec`）一律不提交。

## Git

- 远端：`https://github.com/Easter127/ashare-watch-helper.git`，主分支 `main`。
- **推送前必须先与用户确认**：先给出改动摘要、commit message、CHANGELOG / Release 更新说明草稿，
  得到明确同意后再执行 `git push` / 打 tag / 建 Release。
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/)（`feat:` / `fix:` / `docs:` / `chore:` …），
  不要出现 `Update xxx` 这类无语义提交。
- 版本与更新说明写进 `CHANGELOG.md`（Keep a Changelog 格式）；发版时打 `vX.Y.Z` tag 并创建 GitHub Release。
- 提交内容里不要出现本机绝对路径、用户名等个人信息。

## 代码风格

- 遵循 PEP 8；函数 / 类加 docstring；关键逻辑加中文注释；标识符用英文。
- 路径全程用 `str` 处理，不用 `bytes`，保证中文路径可用。
- 配置文件 `monitor_config.json` 属于用户运行期数据，不入库。
