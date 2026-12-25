# 网站

[English](README.md)

这里是项目网站 <https://jianzipu.brinsleymorrison.com/zh> 的代码，一页讲插件，一页讲字体，都有英文和中文。网站只用 HTML、CSS 和 JavaScript，不依赖任何包，页面由一个小脚本拼出来：

```shell
node website/build.mjs --serve
```

运行以后打开 <http://localhost:4173>，每次刷新都会重新生成。不加 `--serve` 就只写出 `website/dist`。

## 目录

```text
build.mjs           生成页面。它直接用 plugin/Guqin/jianzipu.js，所以网站上的弹窗和面板会跟着插件变
src/text/           全部文字，每种语言一个文件
src/pages/          页面结构
src/js/、src/css/   弹窗、古琴和它的声音、会自己写的减字，还有样式
src/data/           从字体里取出来的笔画，由 tools/assets.py 生成
public/             图片、字体和 Cloudflare 用的文件，原样复制
tools/              生成 src/data 和 public 的脚本
```

两种语言的文字要一起改。

## 改了东西以后

改过字体，运行下面的命令，把结果也提交上去：

```shell
pip install -r website/tools/requirements.txt
python website/tools/assets.py
```

加了新的中文，网页字体里也要补上新字，原字体从哪里下载写在 `website/tools/fonts.py` 开头。

版本号和下载链接取自 `CHANGELOG.md` 里最近一个写了日期的版本。如果插件本身的版本更新，网站会说明弹窗和面板来自还没发布的版本。`src/text` 里的安装步骤和已知限制是手写的，发布新版本之前请对照一下 README。

这个网站是 [brinsleymorrison.com](https://www.brinsleymorrison.com) 的一部分。页眉有一个返回那边的小链接，页脚的布局和链接也跟那边一样。那边的菜单、社交账号或隐私政策的地址改了，这里的 `src/layout.mjs` 和 `src/text` 里的 `brinsley` 也要跟着改。

## 图片

古琴、琴弦近景和琴谱都是三维渲染的。`tools/guqin.py` 在 Blender 里搭出琴，`tools/pages.py` 排书页，`tools/images.py` 生成网站要用的几种尺寸：

```shell
pip install bpy pillow
python website/tools/pages.py renders
python website/tools/guqin.py top renders/top.png 3600 160
python website/tools/guqin.py close renders/close.png 2560 110
python website/tools/guqin.py book renders/book.png 2400 90 renders
python website/tools/images.py renders
```

琴上的红色标记由 `src/js/strings.js` 画，尺寸和 `tools/guqin.py` 是对应的，要改就一起改。《酒狂》的乐谱和书页上的全文不在仓库里，这里只有做好的图片。

`tools/share.mjs` 用来截取分享链接时显示的图片，需要 Playwright。

## 托管

网站放在 [Cloudflare Pages](https://pages.cloudflare.com) 上，因为 Vercel 分配的网址在大陆打不开。`main` 上每次有改动，[`website.yml`](../.github/workflows/website.yml) 这个工作流会生成网站并上传。Cloudflare 没法自己从 GitHub 取代码，因为这个仓库的提交用的是 SHA-256，[它还不支持](https://developers.cloudflare.com/pages/platform/known-issues/#git-configuration)。

工作流需要一个 Cloudflare API 令牌，权限是编辑 Cloudflare Pages 和读取账户设置，以 `CLOUDFLARE_API_TOKEN` 为名存在仓库的 secrets 里。工作流里的 `SITE_URL` 是网站的地址，搜索引擎和分享预览要用完整的地址。

在大陆打开 `/` 或 `/font`，会自动转到对应的中文页面。这件事由 `public/_worker.js` 做，`public/_routes.json` 让它只管这两个地址。从网站自己的页面点过去的不会被转走，从 brinsleymorrison.com 点过来的也一样，因为那边本来就分中英文页面，所以菜单里的语言链接照样能打开英文版。测试用 `node tests/test-website.mjs`。

别的服务也可以直接放 `website/dist`，只是没有自动跳转。

## 许可证

代码和插件一样采用 GPL v3，字体采用 SIL 开放字体许可证 1.1，见 [OFL.txt](public/fonts/OFL.txt)。页脚的图标取自 [Ionicons](https://ionic.io/ionicons)，采用 MIT 许可证。
