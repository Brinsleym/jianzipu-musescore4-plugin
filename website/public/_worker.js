// SPDX-License-Identifier: GPL-3.0-only
// Cloudflare runs this for the two English pages only, see _routes.json. Visitors in mainland China
// are sent to the Chinese version. Everyone else gets the page they asked for.
const CHINESE = { "/": "/zh", "/font": "/zh/font" }

// Somebody who follows a link on this website chose the page, for example with "English" in the menu.
// So did somebody who comes from brinsleymorrison.com, where the English pages link to the English ones
function chosen(request) {
    if (["same-origin", "same-site"].includes(request.headers.get("Sec-Fetch-Site")))
        return true
    const referrer = request.headers.get("Referer")
    return !!referrer && URL.canParse(referrer) &&
        [new URL(request.url).origin, "https://www.brinsleymorrison.com"].includes(new URL(referrer).origin)
}

export default {
    fetch(request, env) {
        const url = new URL(request.url)
        const chinese = CHINESE[url.pathname]
        if (!chinese || request.cf?.country !== "CN" || chosen(request))
            return env.ASSETS.fetch(request)
        url.pathname = chinese
        // Never kept, because the next request for this address can come from somewhere else
        return new Response(null, { status: 302, headers: { "Location": url.href, "Cache-Control": "no-store" } })
    }
}
