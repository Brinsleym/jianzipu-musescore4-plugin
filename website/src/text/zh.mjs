// SPDX-License-Identifier: GPL-3.0-only
import { FONT_REPO, REPO, doc } from "../layout.mjs"

export default {
    skip: "跳到正文",
    menu: "主菜单",
    nav: { font: "字体", guide: "使用指南", language: "English" },
    brinsley: {
        menu: "布林斯利（Brinsley Morrison）", back: "返回 brinsleymorrison.com", compositions: "作品", blog: "博客", about: "关于我",
        email: "电子邮件", privacy: "隐私政策"
    },
    about: "关于这个项目",
    missing: { title: "找不到页面", description: "没有这个页面。", heading: "没有这个页面", home: "插件", font: "字体" },

    home: {
        title: "Jianzipu Notation：在 MuseScore 里写古琴减字谱",
        description: "MuseScore Studio 4 的免费插件，用来写古琴减字谱。有减字面板，有和力度记号一样的弹窗，还有专门做的楷体字体。",
        heading: "在 MuseScore 里写古琴减字谱",
        lead: "Jianzipu Notation 是 MuseScore Studio 4 的免费插件。把减字放到音符上，下面会打开一个弹窗，在里面选弦、指法和徽位就行。",
        download: "下载 Windows 版",
        guide: "看使用指南",
        version: version => `${version} 版，需要 MuseScore Studio 4.7 以上`,
        square: "红色米字格里的一个减字",
        listen: "弹一下这个音",
        popup: "插件的弹窗",
        try: "这就是插件里的弹窗，直接在浏览器里运行，目前只有英文界面。点一点试试，上面的字和下面的琴会跟着变。",
        guqin: "从上往下看的一张古琴，黑红色的漆，七根弦，外侧一排十三个白色的徽",
        seen: "弹琴的人看到的方向：一弦离自己最远，白点是十三个徽，从右往左数。",

        parts: {
            heading: "减字怎么读",
            list: [
                ["大", "大", "左手大指按弦。"],
                ["七九", "七九", "按在七徽九分，离八徽只差一点。"],
                ["乚", "挑", "右手食指向外弹。挑字减笔以后只剩这个弯钩。"],
                ["六", "六", "弹的是六弦。"]
            ],
            text: `<p>琴面外侧的白点叫徽，两个徽之间分作十分。七徽九分，就是从七徽往八徽走了十分之九。</p>
<p>减字里没有写一个音要弹多长。老琴谱都不记节奏，要靠弹的人自己打谱，所以现在出版的琴谱大多在减字上面配五线谱或者简谱。能在制谱软件里直接写减字，就方便多了。</p>`
        },

        piece: {
            close: "古琴琴弦的近景，深色漆面上有细细的断纹和白色的徽",
            heading: "《酒狂》前八小节",
            text: `<p>《酒狂》相传为阮籍所作。下面是开头八小节，用这个插件写好以后从 MuseScore 里导出。</p>
<p>点“播放”，浏览器会照着减字把每个音算出来：弹哪根弦，按在什么位置，定弦是 C&nbsp;D&nbsp;F&nbsp;G&nbsp;A&nbsp;c&nbsp;d。只有节奏取自五线谱。这个声音只有网页上有，插件不会改变 MuseScore 的播放。</p>`,
            play: "播放这八小节", stop: "停止",
            score: "《酒狂》前八小节的五线谱，每个音符下面都有减字",
            credits: "减字依据《神奇秘谱》（1425），徽位按现代谱本标注，节奏依据姚丙炎的打谱。第一到第四小节弹两遍。"
        },

        inside: {
            heading: "在 MuseScore 里编辑",
            text: `<p>减字面板和 MuseScore 自带的面板放在一起。把字拖到音符上，或者先选中音符再点减字，下面就会打开弹窗。已经选上的是绿色，再点一下就去掉。碰到撮，弹窗上方有两个按钮，可以分别改两根弦。</p>
<p>同一行的减字排在一条线上，位置不够时小节会自动加宽。配色、提示、键盘操作和撤销都跟 MuseScore 一样。</p>
<p>以前用 Frank Leng 的 <a href="https://github.com/franklenglw/Guqin">Guqin JianZiPu Editor</a> 写的谱子还能用，里面的字也可以在弹窗里改。</p>`,
            alt: "MuseScore Studio 里的《酒狂》，左边是减字谱面板，第二小节的撮下面开着弹窗",
            caption: "同一份谱子在 MuseScore Studio 里的样子，弹窗正停在反复和断句那一页。"
        },

        palette: {
            heading: "面板里有什么",
            text: "最前面是七根弦，然后是右手技法、写在音与音之间的符号，最后是反复和断句的记号。指着或者点一下哪个字，就会显示它的意思。",
            more: "展开 More（更多）里的字", less: "收起 More（更多）里的字",
            string: "#弦", stop: "。"
        },

        signs: {
            heading: "照琴谱的习惯写反复",
            text: `<p>这是《酒狂》的第 19、20 小节，要弹两遍。左上角的“<span class="kai">「</span>”是反复的起点，小圈“<span class="kai">。</span>”表示一句结束，最后竖排的“<span class="kai">从「再作</span>”就是回到“<span class="kai">「</span>”再弹一遍。</p>
<p>这三个记号在弹窗的最后一页，哪个字都能加。它们只是画在谱上，想让 MuseScore 反复播放，还要另外加它自带的反复小节线。</p>`,
            alt: "两小节带反复记号的五线谱，下面有七个减字，第一个字左上角有起点记号，最后一个字后面有小圈和竖排的小字"
        },

        fontcall: {
            heading: "专门做的字体",
            text: facts => `面板、弹窗和谱面上的减字都用 Jianzipu Kai，这是给这个插件做的一款楷体。里面有 ${facts.drawings} 个部件，会按空间挑合适的来拼，左手指、徽位、技法和弦数放进一个字里也不会碰在一起。`,
            link: "看看这款字体"
        },

        install: {
            heading: "在 Windows 上安装",
            steps: download => [
                `<a href="${download}">下载 zip</a>，解压。`,
                "关掉 MuseScore，双击 <b>Install.cmd</b>，不需要管理员权限。",
                "打开一份乐谱，在 <b>Palettes</b>（符号面板）里右键点最上面那个面板的名字，选 <b>Load palette…</b>（加载面板…），打开 <code>Documents\\MuseScore4\\Plugins\\Guqin\\Jianzipu notation.mpal</code>。只要做一次。"
            ],
            text: (lang, coming) => `<p>需要 MuseScore Studio 4.7 以上。目前只在 Windows 10 的 4.7.8 上测试过。macOS 和 Linux 可以<a href="${doc(lang, "installation", "macos-和-linux")}">手动复制文件</a>，不过还没有人告诉我们结果。</p>
<p>减字只能放在音符上，休止符上放不了。<span class="kai">滚</span>和<span class="kai">短锁</span>还没有做。碰到别的问题，可以先看<a href="${doc(lang, "installation", "常见问题")}">安装说明里的常见问题</a>。</p>${coming && `
<p>这一页上的弹窗和面板已经是 ${coming} 版的，这一版还没有发布。下载的版本里缺哪些字，可以看<a href="${REPO}/blob/main/CHANGELOG.zh-CN.md">更新记录</a>。</p>`}`
        }
    },

    font: {
        title: "Jianzipu Kai：古琴减字谱楷体字体",
        description: "Jianzipu Notation 插件用的字体。输入拼写就能得到减字，可以看看笔画是怎么做出来的，也可以下载下来用在自己的琴谱和文章里。",
        heading: "Jianzipu Kai，<br>写减字谱的楷体",
        lead: "插件里的减字都出自这款字体。它是楷体，字的结构照着印刷的琴谱来，不用 MuseScore 也能单独使用。",
        download: "下载字体",
        source: "GitHub 上的源文件",
        note: "一个 TTF 文件，采用 SIL 开放字体许可证，免费使用",
        again: "再写一遍这个字",
        strip: "点一个字，看它重新写一遍。",

        book: {
            alt: "木桌上摊开的一本书，米色的书页上有黑色边框，一列一列印着减字，标题是酒狂，旁边放着一张古琴和一支毛笔",
            heading: "排成老琴谱的样子",
            text: "书页上是《酒狂》的开头，从右往左竖排。书是三维模型，上面的字是用 Jianzipu Kai 排的。"
        },

        tester: {
            heading: "打一个减字",
            text: "输入一小段拼写，字体会把它变成减字，在 LibreOffice Writer 和网页里都可以。改改下面的拼写，或者从例子开始。",
            label: "拼写", size: "字号", examples: "例子",
            names: ["六弦挑", "撮", "历", "带上滑", "长一点的一行"],
            unknown: "字体里没有这个拼写对应的减字，所以显示的是字母。",
            parts: [["\\6", "六弦"], ["t", "挑，右手食指向外弹"], ["/da", "左手大指"], ["^7", "七徽"], ["/9", "九分"]],
            all: lang => `<a href="${doc(lang, "how-it-works", "减字怎么保存")}">全部拼写</a>`
        },

        stretch: {
            heading: "笔画变短，粗细不变",
            text: "撮里的<span class=\"kai\">五</span>，宽度可能只有平时的三分之一。直接把写好的字压窄，竖笔会变细，笔锋也会变尖。这款字体给每一笔都留了一条行笔的线，空间小的时候只把这条线缩短，笔画的粗细和起笔收笔的形状都不变。",
            label: "字的宽度", ours: "Jianzipu Kai", plain: "同一个字直接压窄"
        },

        letters: {
            heading: facts => `${facts.letters} 个字，拆成 ${facts.strokes} 笔`,
            text: "笔画取自台湾数位发展部的全字庫正楷體（TW-Kai）。拆开的就是下面这些字，指着或者点一下哪个字，它就会写一遍。",
            write: "写“#”"
        },

        built: {
            heading: "一个撮，五个部件",
            text: facts => `<p>一般的减字由两个部件拼成，上面是左手指和徽位，下面是技法和弦数。撮通常有五个：中间的框架，还有左右两边各一个左手指法、一个弦数。字体里一共有 ${facts.drawings} 个部件，拼字的时候挑出放得下的那几个。</p>
<p>项目的测试会检查 83 万多个字，确认哪个都没有少部件。</p>`,
            list: ["撮的框架，两根弦一起弹", "左手中指按在十徽八分", "七弦，挑", "左手大指按在十一徽六分", "二弦，勾"],
            label: "拆开看"
        },

        table: {
            heading: "八种技法，七根弦",
            text: "这 56 个字都是分别画的，所以弦数可以按技法留出的空间来写。<span class=\"kai\">四</span>放在<span class=\"kai\">打</span>的钩旁边就写得窄，放在<span class=\"kai\">抹</span>下面就写得宽。",
            string: n => `${"一二三四五六七"[n - 1]}弦`
        },

        sizes: {
            heading: "印在谱上其实很小",
            text: "谱子里的减字是 18 磅，大约 6 毫米。如果你的屏幕按实际大小显示，第一行就是印出来的样子。",
            unit: "磅"
        },

        use: {
            heading: "自己拿去用",
            text: lang => `<p>这款字体可以免费使用，用在要卖的琴谱和书里也行。如果改了字体再发给别人，要沿用同一个<a href="${FONT_REPO}/blob/main/OFL.txt">许可证</a>。</p>
<p>用在网页上只需要 CSS，浏览器会自己把拼写变成减字。这个网站用的就是<a href="/fonts/JianzipuKai.woff2" download>这个 WOFF2 文件</a>。</p>`,
            history: `<p>笔画取自 <a href="https://data.gov.tw/dataset/5961">TW-Kai</a>（全字庫正楷體）。拉丁字母取自<a href="https://github.com/lxgw/LxgwWenKai">霞鹜文楷</a>，霞鹜文楷又是以 <a href="https://github.com/fontworks-fonts/Klee">Klee</a> 为基础的，各个部件该放在哪里也参考了它的字形。拼写用的是 Yijun Hu 为 <a href="https://github.com/Adrakaris/guqin-jianzipu-font">Noto Qin Jianzipu</a> 定的那一套。</p>
<p>画字体的脚本和以前的版本都在<a href="${FONT_REPO}">字体自己的仓库</a>里。</p>`
        }
    },

    credits: ({ lang }) => `<div class="prose">
<p>这个插件是在 Frank Leng 给 MuseScore 3 写的 <a href="https://github.com/franklenglw/Guqin">Guqin JianZiPu Editor</a> 和 Yijun Hu 的 <a href="https://github.com/Adrakaris/guqin-jianzipu-font">Noto Qin Jianzipu</a> 字体的基础上做的。这是独立项目，与 MuseScore 官方无关，也未获其认可。</p>
<p>代码采用 GNU GPL v3，字体采用 SIL 开放字体许可证 1.1。插件、字体和这个网站都是在 AI 协助下完成的，如果觉得哪个减字或者解释不对，请<a href="${REPO}/issues/new/choose">提一个 issue</a>。</p>
</div>
<ul>
<li><a href="${REPO}">插件的 GitHub 仓库</a></li>
<li><a href="${FONT_REPO}">字体的 GitHub 仓库</a></li>
<li><a href="${doc(lang, "usage")}">使用指南</a></li>
<li><a href="${doc(lang, "characters")}">减字一览</a></li>
<li><a href="${REPO}/blob/main/CHANGELOG.zh-CN.md">更新记录</a></li>
</ul>`
}
