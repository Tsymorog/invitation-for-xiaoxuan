# 私人晚餐邀请函 · 沉浸式互动网页

一封在掌心慢慢展开的晚餐邀约。纯静态 HTML / CSS / JavaScript，无框架、无构建步骤、无后端、无外部依赖，手机优先并兼容桌面浏览器。

![桌面端 · 去背竖放信封的初始状态](docs/preview-envelope.jpg)

> **在线地址（GitHub Pages）**：[https://tsymorog.github.io/invitation-for-xiaoxuan/](https://tsymorog.github.io/invitation-for-xiaoxuan/) — 已部署在仓库 [Tsymorog/invitation-for-xiaoxuan](https://github.com/Tsymorog/invitation-for-xiaoxuan)，每次推送到 `main` 由 `.github/workflows/deploy.yml` 自动发布。已在 390×844（DPR 2）移动视口中验证开封、音乐与触摸流程。
>
> 另有同一内容的 deed.page 匿名镜像（右下角带托管方自动注入的小徽标，所以音乐按钮放在左下角避让）：[https://xiaoxuan-dinner-1227.deed.page/](https://xiaoxuan-dinner-1227.deed.page/)。

> **信封视觉更新**：开头信封已改为去背景的透明抠图，并透视校正为竖直摆放——两条长边平行竖边框，两条短边平行横边框（656 × 976 RGBA）。原斜放素材完整留档在 `docs/envelope-original.png`；页面其余结构、背景、动画、音乐与邀请函均保持不变。

> **背景音乐更新**：已替换为项目方提供的《暖暖》钢琴版。源 MP3 为 221.47 秒、64 kbps / 32 kHz 立体声，前 3.04 秒与尾约 2 秒为数字静音。页面采用 3.0–219.5 秒之间的音乐主体（不改旋律与编配），重新编码为 **216.54 秒 / 32 kHz / 96 kbps CBR 立体声 MP3**；这样点击后渐入立刻开始、循环时不再额外等待约 7 秒。`TARGET_GAIN` 相应由 0.62 调为 **0.90**，以匹配这首更轻柔的钢琴录音。

## 体验设计

- **场景**：以信封的香槟米白、火漆的铜红、邀请函的灰紫为主色。背景由暖色径向光、低对比同心光晕、细线纸边、轻微颗粒与少量浮尘组成；所有氛围动效都保持低对比、慢节奏。
- **第一阶段 · 未启封**：页面只显示已去背、竖直摆放的信封（原纸底完全透明、直接透出页面氛围，不留方形相框；投影由 CSS `drop-shadow` 跟随轮廓生成）、顶部的小皇冠与英文引题，以及下方呼吸的提示「轻触火漆，开启这份邀约」。邀请函在 DOM 中但完全不显示。只有点击火漆印章（或其触摸区域）才会触发开启；点击信封其他位置、空白处均无效。
- **第二阶段 · 开封**：因为是单张平面图，**没有强行拆分成假的翻盖 3D**。动作顺序为：火漆按压反馈 → 火漆光环荡开 → 一道被信封透明轮廓 `mask-image` 裁好的柔光扫过信封 → 信封被轻轻托起、微虚焦并渐隐 → 邀请函从下方上浮（30px）、由 0.955 轻微放大到 1、由透明到清晰。全过程 2.4 秒。
- **第三阶段 · 音乐**：点击火漆的同一次用户手势内开始播放（符合手机自动播放策略）。使用 Web Audio 的 `GainNode` 做 **3.4 秒音量渐入**，避免 iOS Safari 不支持修改 `HTMLMediaElement.volume` 的问题；若 Web Audio 不可用则回退到原生音量渐变。暂停有 0.45 秒淡出，继续有 0.9 秒淡入。循环播放不会重新开始。
- **第四阶段 · 邀请函**：原图按 1333:2000 等比完整展示，不裁切、不重排、不覆盖文字。桌面端按视口高度自动适配；手机端用满可用宽度并在极短视口内可滚动。页面不提供任何额外的装饰压在原图上。
- **音乐按钮**：邀请函完全展开后，左下角出现低调的圆形玻璃质感按钮。播放时显示两条缓慢呼吸的暂停线并带一圈极淡的扩散光晕；暂停后切换为继续播放三角形。
- **异常兜底**：音乐播放被拒绝/失败时，邀请函仍完整展开；顶部出现一条低调提示，左下角音乐按钮变成重试键。中途重复点击火漆无效；`prefers-reduced-motion` 时去掉位移、缩放与背景游动，只保留快速交叉淡入淡出（约 0.68 秒）；关闭 JavaScript 时通过 `<noscript>` 直接呈现完整邀请函。

![桌面端 · 邀请函展开后](docs/preview-invitation.jpg)

## 文件目录

```text
dinner-invitation/
├─ index.html                        页面结构与可访问性文本
├─ css/
│  └─ styles.css                     全部视觉、响应式与动效
├─ js/
│  └─ app.js                         开封流程、Web Audio 渐入/暂停/重试
├─ assets/
│  ├─ images/
│  │  ├─ envelope.png                ★ 图一：去背竖放的信封（656×976 RGBA，替换入口）
│  │  ├─ invitation.jpg              ★ 图二：邀请函（替换入口，原素材为 JPEG）
│  │  ├─ paper-grain.png             原创生成的纸面颗粒纹理
│  │  ├─ favicon.png                 取自信封火漆的信封局部图标
│  │  └─ apple-touch-icon.png        主屏幕图标
│  ├─ audio/
│  │  └─ background-music.mp3        ★ 当前背景音乐《暖暖》钢琴版（替换入口）
│  └─ fonts/
│     ├─ cormorant-garamond-latin.woff2
│     ├─ noto-serif-sc-ui.woff2
│     └─ licenses/                   两份 SIL OFL 1.1 授权文本
├─ tools/
│  └─ generate-placeholder-music.py  上一版占位曲的合成脚本（当前不加载，不会覆盖现用音乐）
├─ docs/
│  ├─ envelope-original.png          原始图一附件留档（未改动，仅溯源）
│  └─ preview-*.jpg                  README 预览图（本轮更新后重拍）
├─ .github/workflows/deploy.yml     GitHub Pages 自动部署
├─ manifest.webmanifest              PWA 名称与图标元数据
├─ .nojekyll                         让 GitHub Pages 原样发布静态文件
└─ README.md
```

## 替换自己的素材（不需要改任何代码）

用**同名、同格式、同画面比例**的新文件直接覆盖下列文件即可；页面通过相对路径引用，刷新即可生效。

| 素材 | 固定路径 | 当前规格 |
| --- | --- | --- |
| 图一 · 信封 | `assets/images/envelope.png` | 656 × 976，RGBA PNG，透明背景，竖放；有效主体 640 × 960（2:3）＋四周 8px 透明留白 |
| 图二 · 邀请函 | `assets/images/invitation.jpg` | 1333 × 2000，JPEG（附件原始编码即 JPEG，故用 `.jpg`） |
| 背景音乐 | `assets/audio/background-music.mp3` | 《暖暖》钢琴版；216.54 秒，32 kHz 立体声，96 kbps CBR MP3（源文件首尾静音已裁去） |

- 图片请保持原有画面比例。当前火漆可点击区域按透明信封画布实测：中心在 **34.05% / 48.89%** 处，交互圆直径约为画布宽度的 30%（约为印章主体宽度的 1.4 倍）。如果换成同一 656×976 画布的版本可直接覆盖；如果换成重新构图的信封图，需要同步修改 `css/styles.css` 中 `.seal-button` 的 `left` / `top` / `width`，以及 `.envelope-aura` 的中心位置。
- 音频文件名以 `.mp3` 结尾；建议使用浏览器通用的立体声 MP3。替换后音乐体验（渐入、暂停淡出、继续淡入、循环、失败重试）无需任何改动。若新曲与当前曲响度差异较大，可调整 `js/app.js` 的 `TARGET_GAIN`；若源文件首尾有长段静音，建议先裁去，否则 3.4 秒渐入会在静音中提前完成，循环时也会多出一段等待（当前音乐已按此处理）。
- **邀请函**仍是附件的逐字节副本（SHA-256：`cd4592e6…c4641f`），未做任何改动。
- **信封**按本轮需求处理为去背竖放的透明素材：以自动蒙版为起点，向主体内缩约 0.9px 去掉纸底混色，用四条边线拟合出的角点做透视校正，映射到 640×960 的 2:3 竖版（长边竖直、短边水平），四周加 8px 透明留白，输出 656×976 RGBA PNG（SHA-256：`61f519eb…542d95`）。原有折线、半透明纸带、纹理、颜色与玫瑰火漆均保留；没有重绘。原附件图一（961×959，SHA-256：`5c33cabc…e30dbb0`）原封不动保存在 `docs/envelope-original.png`。
- 其余 `paper-grain.png`、`favicon.png`、`apple-touch-icon.png` 是为本页原创生成或从原信封局部裁出的装饰资源，不与素材替换相关。

当前 `background-music.mp3` 由项目方提供的《暖暖》钢琴版 MP3 处理而来：原文件 221.47 秒、64 kbps / 32 kHz 立体声、首尾共约 5 秒静音；页面用版本仅裁取 3.0–219.5 秒（去掉首尾静音，不改乐曲内容），重新编码为 96 kbps / 32 kHz 立体声 MP3，最终 216.54 秒、2,598,480 bytes（SHA-256：`e5476da0…698e6d`）。原始文件仍保留在项目外。

上一版原创占位曲的合成脚本仍保留在 `tools/generate-placeholder-music.py`（66 bpm、D 大调、3/4 拍、22 小节，毛毡钢琴/弦乐铺底/钟琴/房间混响），**但页面已不引用它**。该脚本现在只写入 `tools/placeholder-music-generated.mp3`，不会覆盖当前背景音乐。若需要重跑：

```bash
python -m pip install numpy lameenc
python tools/generate-placeholder-music.py
```

## 本地运行 / 预览

需要一个本地 HTTP 服务（不要依赖直接双击 `index.html`，某些浏览器会限制 `file://` 下的音频/字体加载）：

```bash
cd dinner-invitation
python -m http.server 4173
# 浏览器打开 http://127.0.0.1:4173/
```

也可以使用 VS Code 的 Live Server，或任意静态文件服务器，例如 `npx serve .`。手机调试时让手机与电脑处于同一 Wi‑Fi，把地址中的 `127.0.0.1` 换成电脑的局域网 IP（如 `http://192.168.1.20:4173/`）。

## 免费部署上线

### 方案 A · GitHub Pages（已内置自动工作流）

1. 在 GitHub 新建一个公开仓库，例如 `dinner-invitation`。
2. 把本文件夹**里面的内容**上传到仓库根目录（确保仓库根目录直接有 `index.html` 和 `.github/workflows/deploy.yml`，不要把 `dinner-invitation` 再套一层子目录）。
3. 打开仓库 **Settings → Pages → Build and deployment → Source**，选择 **GitHub Actions**。
4. 推送到 `main`（或在 Actions 页面手动运行 `Deploy to GitHub Pages`）。工作流会直接把整个静态站点上传并发布，无需构建命令。
5. 部署完成后链接为 `https://<你的用户名>.github.io/<仓库名>/`；如果仓库名是 `<你的用户名>.github.io`，链接就是 `https://<你的用户名>.github.io/`。

```bash
cd dinner-invitation
git init -b main
git add .
git commit -m "Initial private dinner invitation"
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
```

工作流只使用 GitHub 官方 Pages Actions，无第三方依赖；仓库里的 `.nojekyll` 会让静态文件原样发布。页面 meta 默认加了 `noindex`：它可以通过链接打开，但不会被搜索引擎收录；如希望公开可搜索，删掉 `index.html` 里的 `robots` 一行即可。

### 方案 B · Netlify Drop / Cloudflare Pages（不写构建命令）

- **Netlify Drop**：登录 Netlify → Sites → Add new site → Deploy manually → 把整个 `dinner-invitation` 文件夹拖进去。Build command 留空，Publish directory 为项目根目录。几秒后会得到一个 `https://…netlify.app` 的 HTTPS 链接。
- **Cloudflare Pages**：Workers & Pages → Create → Pages → Connect to Git → 选仓库；Framework preset 选 None，Build command 留空，Build output directory 填 `/`。

以上方式均为纯静态托管，不需要服务器、数据库或环境变量。部署后的链接可直接发微信/短信给访客，手机浏览器打开即可。

## 验收与测试记录

在 Windows + Microsoft Edge（Chromium）中实测通过：

- 视口：1440×900、1920×1080、1366×768、1280×720、768×1024、390×844(Dpr2)、360×640、320×568、844×390 横屏。无横向溢出；桌面和常规手机一屏完整显示邀请函，短横屏可在邀请函区域内滚动到底。
- **本轮信封更新验收**：656×976 RGBA，透明像素占 3.54%（透明留白与圆角），主体约 640×960；四条边线的拟合倾角均在 0.03° 以内（长边竖直、短边水平）；深蓝测试底复核无原纸底残块、无相框，四角未裁切。1440×900 / 768×1024 / 390×844(DPR2) / 844×390 / 320×568 重拍确认居中；火漆热区中心实测 34.05% / 48.89%，与印章重合；开封、透明轮廓蒙版光带、音乐与 `prefers-reduced-motion` 回归通过。
- 初始状态 `invitationStage` 为 `display:none`，信封可见；点击信封空白处不会触发；点击/点按火漆一次后 2.5 秒进入 `open` 状态。
- 开封期间与完成后重复点击原火漆位置不会重启动画或重置音乐。
- 新音乐：浏览器解码 `duration=216.54s`、32 kHz 源、立体声；首个可闻采样约在 0.105s，此时增益仍仅约 0.03，从轻处开始；测得增益 0.14s≈0.038、0.53s≈0.141、1.52s≈0.403、2.52s≈0.668、3.52s≈0.90（最终正常音量 0.90）。
- 循环：把 `currentTime` 设为结尾前 0.2 秒，0.7 秒后已回到曲首约 0.7 秒处，`state=playing`；首尾均为近零电平，无爆音。
- 暂停：0.45 秒后 `paused=true`、增益=0、时间停止；继续：0.9 秒渐入回 0.90；快速「暂停中→继续」不会丢播放状态。
- 模拟 `HTMLMediaElement.play()` 被拒（NotAllowedError）：邀请函照常展开，出现提示「音乐暂时无法播放，可轻触音乐按钮重试」并显示重试按钮；恢复后重试成功渐入。
- 键盘：Tab → 火漆按钮（可见焦点环）→ Enter 开封 → 焦点移至邀请函区域 → Tab 到音乐按钮 → Space 暂停/继续。
- `prefers-reduced-motion: reduce`：环境光游动、浮尘、印章呼吸和位移动画停止，约 0.68 秒完成纯透明度过渡并进入最终状态；音乐功能不受影响。
- 关闭 JavaScript：`<noscript>` 样式直接显示完整邀请函（无动画/音乐），不会白屏。
- axe-core 4.10.2 自动审计：封存与展开状态均 **0 项违规**；按钮均有语义与动态 `aria-label`；图像有完整中文 alt；页面自身运行时无外部请求、无 console error（在线演示页的托管方徽标由 deed.page 注入，不属于项目资源）。

![手机端 · 邀请函](docs/preview-mobile.jpg)

## 可调参数速查

| 想改什么 | 位置 |
| --- | --- |
| 最终音量（当前 0.90 = 90%，适配《暖暖》较柔和的源电平） | `js/app.js` 的 `TARGET_GAIN` |
| 开封总时长 / 邀请函入场延迟 / 入场时长 | `css/styles.css` 顶部 `--t-unseal` / `--t-invite-delay` / `--t-invite`；同时让 `--t-settle` 略大于前两者之和（JS 会读取它），`prefers-reduced-motion` 里的同名变量也各自有覆盖 |
| 音乐渐入 / 暂停 / 继续时长 | `js/app.js` 的 `OPEN_FADE_IN`（3.4s）、`PAUSE_FADE_OUT`（0.45s）、`RESUME_FADE_IN`（0.9s） |
| 信封整体大小 | `css/styles.css` 的 `--env-size`（竖版画布宽度，默认 `min(70vw, 44svh, 440px)`；高度约为宽度的 1.488 倍。短横屏为 `min(56vw, 56svh, 400px)`） |
| 火漆点击区域 | `css/styles.css` 的 `.seal-button` 的 `left`（34.05%）、`top`（48.89%）、`width`（30%） |
| 文案 / 页面标题 / 分享描述 | `index.html` 的 `<title>`、description、og 标签以及 `aria-label` |

## 字体与素材授权

- **Cormorant Garamond**（英文引题）与 **Noto Serif SC**（提示文字的中文字形子集）：SIL Open Font License 1.1，授权全文见 `assets/fonts/licenses/`。字体已本地子集化，无任何 Google Fonts 运行时请求。
- **两张邀请素材**：由项目方提供，版权归原权利人所有。
- **纸纹、图标、上一版占位曲**：为本项目原创生成，可随项目一起使用或替换。
- **背景音乐《暖暖》钢琴版**：由项目方提供，版权归原权利人所有；页面只按用户要求裁去首尾静音并转码，不额外分发原始文件。

## 浏览器支持

面向现代浏览器：iOS Safari 15.4+ / Safari 15.4+ / Chrome / Edge / Firefox 当前版本。使用 `svh`、`inert`、Web Audio、CSS 自定义属性与 `prefers-reduced-motion`；对不支持 `svh` 的浏览器保留了 `vh` 回退，对不支持 Web Audio 的浏览器保留原生音量渐变，对不支持的 `inert` 则仍通过 `aria-hidden` + `visibility` 隐藏已开启的信封。
