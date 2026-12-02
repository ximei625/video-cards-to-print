# Video Cards To Print

把抖音 / 视频号 / 小红书某个账号的作品，逐个采集并制作成**可打印的 A4 学习卡片**。

适用于这类需求：

> "把博主每个作品做成卡片，排版到 A4 打印，贴在场景处学习。"
> "把每个视频最后那张总结卡片上的全部句子提取出来。"

本仓库是 WorkBuddy 的 `video-cards-to-print` Skill 源码，已在三个平台端到端实测。

---

## 能做什么

1. 打开账号主页，按平台特点采集每个作品的**结尾总结卡片**
2. 逐字转写卡片上的**全部英文句子 + 中文翻译**（不是只抓一句）
3. 生成 `cards_data.json`
4. 渲染为**黑白 A4 打印版**（PDF + HTML），虚线裁切框，剪下来即可贴
5. 逐页渲染 PDF 验收：数量、完整性、溢出/裁切

打印版默认：A4 横版、每页 12 张（4 列 × 3 行）、按句数自动缩字号。纯黑白设计，靠字号 / 字重 / 线型 / 留白分层，不依赖颜色。

---

## 三平台实测状态

| 平台 | 入口 | 登录要求 | 取结尾卡片的最佳方式 |
|---|---|---|---|
| 视频号 | 微信 PC 客户端 → 搜一搜 → 账号标签 → 账号名 | 客户端自带登录态 | feed 自动连播，整段录屏 + 亮度检测 |
| 抖音 | Chrome 网页版 `douyin.com` → 搜索 → 主页 6 列网格 | **必须登录**（未登录弹登录墙） | 点开视频 → **拖进度条到 ~90% 直接截图**（最快） |
| 小红书 | Chrome 网页版 `xiaohongshu.com` → 搜索 → 主页 3 列网格 | **必须登录** | 点视频笔记 → **自然播放 + 录屏**抓最后 2–4 秒（拖动会重置） |

> 重要发现：同一博主三平台同步发布时，可能是**同一批作品且卡片逐字一致**（实测 Jerry叔叔场景英语三平台都是 25 个作品）。先核对内容再复用，一次提取即可三平台通用。

> 抖音 / 小红书的登录必须由用户本人扫码完成，Skill 不代扫、不索要验证码。

---

## 安装

把整个目录放到 WorkBuddy 的用户级 Skill 目录：

```
C:\Users\<你的用户名>\.workbuddy\skills\video-cards-to-print\
```

之后直接对 WorkBuddy 说"把某某博主的作品做成卡片打印"，它会自动调用。

---

## 文件结构

```
SKILL.md                          主工作流（触发条件、步骤、验收清单）
references/workflow_details.md    三平台实测细节、坐标、URL 形态、踩坑记录
scripts/gui_utils.py              DPI 感知的鼠标键盘与窗口管理
scripts/record_frames.py          后台按秒截屏
scripts/detect_cards.py           亮度检测卡片帧 + 审阅图 + 高清裁剪
scripts/build_print_cards.py      JSON → 黑白 A4 PDF/HTML
assets/screenshots/               三平台入口与总结卡片实测截图
```

---

## 数据格式

`cards_data.json`：

```json
{
  "cards": [
    {
      "title": "坐电梯",
      "lines": [
        ["This is an elevator.", "这是一部电梯。"],
        ["Let's take the elevator.", "我们坐电梯吧。"]
      ]
    }
  ]
}
```

## 排版脚本用法

```bash
python scripts/build_print_cards.py \
  --data cards_data.json \
  --out ./output \
  --title "场景英语卡片" \
  --per-page 12 --cols 4 --rows 3 \
  --orientation landscape
```

生成 `<标题>-<N>卡<P>页A4.pdf` 和同名 `.html`。

依赖：`playwright`（用本机 Chrome 渲染）、`pymupdf`（验收渲染）、`Pillow`（帧处理）。

---

## 核心纪律

- **必须看到视频结尾自带的总结卡片再转写**，不能只凭字幕猜。
- 不确定的字句放大原帧逐字核对，**严禁凭印象编造**。
- 卡片数必须等于主页作品数，缺哪张补录哪张。
- PDF 生成后逐页渲染检查，再交付。
- 黑白打印禁止靠颜色区分信息。

详细踩坑记录（DPI 坐标漂移、悬浮 tooltip 推移布局、弹窗抢焦点、亮背景误报等）见 `references/workflow_details.md`。
