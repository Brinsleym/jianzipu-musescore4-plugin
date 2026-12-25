// SPDX-License-Identifier: GPL-3.0-only
import { font, home } from "../layout.mjs"

export const name = "missing", path = "/404", hidden = true, languages = ["en"]

export const render = (t, { lang }) => `<section class="wrap missing">
<p class="jzp" aria-hidden="true">\\fanz</p>
<h1>${t.missing.heading}</h1>
<p><a href="${home(lang)}">${t.missing.home}</a><br><a href="${font(lang)}">${t.missing.font}</a><br><a href="/zh" lang="zh-Hans">中文首页</a></p>
</section>`
