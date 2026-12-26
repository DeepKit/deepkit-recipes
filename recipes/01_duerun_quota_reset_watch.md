# 食谱 1：用准点办每 15 分钟自动盯 AI 额度重置

不想总开着浏览器刷群、也不想关掉对话窗就断提醒，可以把公开拉取脚本交给「准点办」托管。

## 准备工作

1. 电脑系统为 Windows 10/11（64 位），已安装 Python 3.9 或更高版本。
2. 从官网下载并解压「准点办」（DueRun 便携版），放到固定目录（例如 `D:\Tools\DueRun`）。
3. 把本仓库的 `recipes/pull_reset_alert.py` 复制到 `D:\Tools\DeepKitRecipes\pull_reset_alert.py`。

## 先做一次联通测试

打开终端运行下面这句，能看到「联通测试」中文输出就说明环境通了：

```powershell
python -X utf8 D:\Tools\DeepKitRecipes\pull_reset_alert.py --test
```

再跑一次初始化，它会把当前已有的公开条目记下来，避免第一次运行刷屏：

```powershell
python -X utf8 D:\Tools\DeepKitRecipes\pull_reset_alert.py --state D:\Tools\DeepKitRecipes\reset_state.json
```

## 交给准点办定时托管

1. 打开准点办，点击新建定时任务（或把下面参数交给你的 AI 助手生成确认卡）。
2. 任务名称：`AI额度重置公开提醒`。
3. 执行频率：间隔 `15 分钟`。
4. 执行命令：`python -X utf8 D:\Tools\DeepKitRecipes\pull_reset_alert.py --state D:\Tools\DeepKitRecipes\reset_state.json`。
5. 在准点办弹出的确认卡上亲手点一次确认，任务才会生效；之后关掉聊天窗口也会照常运行。

## 边界提醒

1. 该脚本只读取 `https://deepkit.top/reset/status.json` 的公开快照，无需登录、不碰你的任何账号。
2. 脚本文件若被悄悄修改，准点办会自动拦停，需要你重新确认。
3. 「官方预告」尚未正式落地，收到提醒后请以「已确认重置」和官方页面为准。
