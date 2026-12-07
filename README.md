# LocalTools：零服务器成本的图片/PDF 工具站

LocalTools 是一个纯静态网站，图片和 PDF 都在用户自己的浏览器里处理，你不需要租服务器，也不需要 GPU，托管免费。

| 页面 | 对应的英文搜索词（流量来源） | 说明 |
|---|---|---|
| remove-background.html | remove background / background remover | AI 抠图，支持透明、白底和证件照蓝/红底 |
| compress-image.html | compress image / reduce image size | 批量压缩，可调尺寸 |
| merge-pdf.html | merge pdf / combine pdf | PDF 合并，可调整顺序 |
| jpg-to-pdf.html | jpg to pdf / image to pdf | 图片转 PDF，可选 A4 或 Letter |
| id-photo.html ✨ | passport photo / id photo maker | 证件照：多国标准尺寸、换底色、生成 4×6 寸冲印排版 |
| my-files.html | – | 最近 30 个处理结果，只保存在用户自己的浏览器里 |


## 全球证件照（主打功能）

- `id-photo.html`：根据用户所在时区和浏览器语言**自动选择国家**，也可以手动搜索。选好国家后显示该国所有证件类型，**尺寸、像素、背景色、头部比例全部自动套用**，并附上官方规定和官方链接。
- `passport-photo/`：按国家列出的目录页，加上 **276 个独立证件页面**，每个对应一个长尾搜索词（例如 malaysia-passport-photo.html），都带 FAQ 结构化数据，方便 Google 和 AI 搜索引用。
- 数据来源：[passport-photo-specs](https://github.com/BlondDev-Art/passport-photo-specs)（MIT 许可，© IDPhotoSnap），我们在此基础上做了更正。更正内容写在 `scripts/build_specs.py` 的 `OVERRIDES`，每条附官方来源，例如新加坡 ICA 要求 400×514 px。
- 更新数据的步骤：替换 `data/specs-upstream.json` → 运行 `python3 scripts/build_specs.py && python3 scripts/build_pages.py`，会重新生成所有页面、sitemap.xml 和 llms.txt。

### 让用户回头的功能
- **证件照制作**：护照、签证、求职都会反复用到，用户会收藏网站。
- **My Files**：结果自动保存在用户本地，下次打开就能看到。
- **一键下一步**：比如抠完图直接去做证件照、压缩或转 PDF，把几个工具串成一个流程。
- **记住设置**：用户上次选的质量、格式、尺寸会自动沿用。
- **首页“继续使用”**：显示最近用过的工具和累计处理文件数。
- **可安装、可离线（PWA）**：用户可以装到手机桌面或电脑上，模型下载一次后离线也能用。

网站界面是英文的，因为英文搜索量最大，广告单价（RPM）也最高。

---

## 一、上线（免费，约 15 分钟）

1. 注册 GitHub，新建一个**公开**仓库（例如 `localtools`），把本文件夹里的所有文件上传上去。
2. 在仓库里打开 **Settings → Pages → Source 选 `main` 分支 / root → Save**，几分钟后网站就能通过 `https://你的用户名.github.io/localtools/` 访问。
   - 也可以用 **Cloudflare Pages**：导入这个仓库即可，带宽不限，国内外访问速度更好。
3. **强烈建议买一个独立域名**（一年大约 10 美元），比如 `localtools.app`。在 Pages 设置里绑定后，做 SEO 和申请 AdSense 都容易很多。
4. 全局替换以下占位内容：
   - `YOUR-DOMAIN.com` → 你的域名（出现在 canonical、sitemap.xml、robots.txt 里）
   - `tsoonsiangiqi/localtools` → 你的 GitHub 仓库地址
   - `YOUR-EMAIL@example.com` → 你的邮箱
   - `pro.html` 里的 `YOUR-CHECKOUT-LINK` → 你的收款链接
5. **上线后先在浏览器里把 4 个工具各试一遍。** 去背景功能第一次运行要从 CDN 下载 40 到 80 MB 的模型，这个功能我没能在沙盒里实测（沙盒没有网络），所以一定要自己确认能用。

## 二、拿流量

1. 到 **Google Search Console** 添加网站，提交 `sitemap.xml`；Bing Webmaster Tools 也提交一次。
2. 每增加一个工具就增加一个关键词入口。建议的扩展顺序（都可以纯浏览器实现）：
   - HEIC to JPG、PNG to JPG、resize image、crop image
   - split PDF、PDF to JPG、compress PDF
   - QR code generator、image to text (OCR，用 tesseract.js)
   - 做多语言版本，比如 `/es/`、`/pt/`、`/zh/` 目录
3. 冷启动的发布渠道：Product Hunt；Reddit 的 r/InternetIsBeautiful、r/SideProject、r/privacy（主打“文件不上传”）；Hacker News 的 Show HN；还有 Indie Hackers。
4. 主打“**不上传、保护隐私**”。这是对抗 remove.bg、iLovePDF 等大站的差异化卖点。

## 三、变现

| 方式 | 什么时候开 | 怎么做 |
|---|---|---|
| Google AdSense | 有原创内容、隐私页，且有稳定流量之后 | 审核通过后，把代码贴到每个页面的 `<!-- ADSENSE -->` 位置，填写 `ads.txt` |
| 付费 Pro 版 | 日活过千之后 | 用 Lemon Squeezy 或 Gumroad 生成收款链接（他们代缴税，适合个人），填进 pro.html。Pro 的功能：批量抠图、ZIP 打包、去广告 |
| 联盟推广 | 随时 | 在工具页推荐相关的付费软件 |

> 收入预期要现实：工具站主要靠搜索流量，一般要**3 到 6 个月**才开始有稳定排名。广告收入大约是每千次访问几美元到十几美元，具体取决于国家和行业。收入没有任何保证，赚多少取决于你持续加工具、做 SEO 的投入。

## 四、许可证（重要）

去背景功能用的是 `@imgly/background-removal`，它采用 **AGPL-3.0** 许可：可以商用，但整个网站的源码必须公开。本项目放在公开的 GitHub 仓库里，并在页脚链接了源码，就满足这个要求。请在 GitHub 仓库里点 **Add file → Create new file → 文件名填 LICENSE → Choose a license template → GNU AGPLv3**。

如果以后想闭源，或者想做服务器版，就需要向 IMG.LY 购买商业授权，或者换成其他许可更宽松的模型。

其他依赖：pdf-lib 1.17.1（MIT 许可），已经放在 `assets/vendor/` 里，不依赖 CDN。

## 文件结构

```
index.html               首页
remove-background.html   AI 抠图
compress-image.html      图片压缩
merge-pdf.html           PDF 合并
jpg-to-pdf.html          图片转 PDF
pro.html                 付费版 / 等候名单
privacy.html             隐私政策（AdSense 审核需要）
sitemap.xml robots.txt ads.txt favicon.svg
assets/style.css  assets/common.js  assets/vendor/pdf-lib.min.js
```
