# 深工坊 DeepKit · 公开食谱与官方校验清单

这里是「深工坊 DeepKit」的零源码公开辅助仓库，只存放公开食谱、自动化拉取脚本和安装包校验值；桌面程序本身为闭源发布，不包含任何私有源码或二进制安装包。

- 实时 AI 额度重置看板（免注册免费打开即看）：https://deepkit.top/reset/
- 官网与首批直链下载：https://deepkit.top

## 首批 5 款 Windows 便携版工具（64 位）

1. **DueRun 准点办**（`DueRun-1.0-personal-030556e-win64.zip`，约 7.19 MB）
   - 作用：免费绿色桌面定时总管家。把散落在不同 AI 工具、命令行和本地脚本里的定时活统一接管到右下角托盘，关掉聊天窗口照样按时跑；外部新增任务必须亲手点确认卡，脚本被悄悄改过会自动拦停。
   - 官方直链：https://deepkit.top/downloads/DueRun-1.0-personal-030556e-win64.zip
   - SHA-256：`1333082429d0f391d4ae2888e30d330d7f9394582f20c8a5b56fdee44a5ac552`
2. **deepWebGW 轮渡**（`deepWebGW-portable-2026.12.26-line8-v3.zip`，约 12.15 MB）
   - 作用：免费体验 2 个通道，¥68.80 买断解锁不限通道。把 12 家国内外网页 AI（国内 6 家直连，海外 6 家走自备代理；同时启用上限 8 家）变成本机统一接口，仅对本机开放并带随机密钥保护。
   - 官方直链：https://deepkit.top/downloads/deepWebGW-portable-2026.12.26-line8-v3.zip
   - SHA-256：`778b315dff73ef439f74c2de178c161551b4385bdf67f14b2217b44dd3a15005`
3. **DeepPrism 深比**（`DeepPrism-portable-2026.12.26-line8-v3.zip`，约 4.49 MB）
   - 作用：免费可用 2 个角色同屏对比，¥68.60 买断解锁 8 个角色并行与完整导出。同一个问题让多个 AI 同台作答、保留少数派反例提醒，点来源直接跳回原文段落高亮。
   - 官方直链：https://deepkit.top/downloads/DeepPrism-portable-2026.12.26-line8-v3.zip
   - SHA-256：`d6a177e72655f8c922edfb0b8e7d632e3b4d916dc471e7cee2ca73d9fb26bf81`
4. **PrintEmo 打印易**（`PrintEmo-1.4.2-win64-portable.zip`，约 5.10 MB）
   - 作用：标签与套打桌面工具，支持模板设计器与常见机构多设备授权，离线校验、解压即用。
   - 官方直链：https://deepkit.top/downloads/PrintEmo-1.4.2-win64-portable.zip
   - SHA-256：`497b2eafc6a8a0d98ba09d6706722e516c01af55fde656cc4bad868244585306`
5. **唤金**（`hj-portable-2026.12.26-line10-v2.zip`，约 4.67 MB）
   - 作用：唤金贴边伴随桌面效率工具，绿色便携包解压即用。
   - 官方直链：https://deepkit.top/downloads/hj-portable-2026.12.26-line10-v2.zip
   - SHA-256：`13aad8f3676176247cb5e2ce29d17bb8b4a7ae104f095877c74b15288d70708c`

## 仓库里有什么

1. `recipes/pull_reset_alert.py`：零依赖 Python 脚本，定时拉取公开额度重置快照并在有新变动时输出提醒文案，可直接交给准点办托管。
2. `recipes/01_duerun_quota_reset_watch.md`：手把手把「AI 额度重置看板」接进准点办，每 15 分钟安静巡检并弹窗提醒。
3. `recipes/02_duerun_morning_5h_window_align.md`：用准点办把早间 5 小时额度窗口和本机定时小活排整齐。
4. `SHA256SUMS.txt`：首批 5 款官方下载包的完整字节校验值，下载后可在本地核对未被篡改。

## 诚实边界说明

1. 首批桌面工具仅支持 Windows 10/11（64 位），绿色便携包解压即用。
2. 准点办本身不自带大模型，按时运行的是你本机已有的脚本或命令行工具。
3. 轮渡（deepWebGW）的海外 6 家站点需自备稳定代理；代理断开自动停用，不回退直连；网页通道仅供本人账号合规自用。
4. 深比（DeepPrism）标出的分歧与少数派反例属于待核验提示，重要事实请亲自点开原文核实。
5. 看板中的「官方预告」尚未正式落地，请以「已确认重置」为准；看板不会代领补偿卡，也不会接触你的账号。

## 许可说明

本仓库内的 `recipes/` 与文档采用 MIT 许可（详见 `LICENSE`）。各桌面工具安装包属于闭源商业软件，版权归深工坊所有。
