# Website

[中文](README.zh-CN.md)

The code of <https://jianzipu.brinsleymorrison.com>: a page about the plugin and one about the font, both in English and Chinese. It is plain HTML, CSS and JavaScript without any packages. A small script puts the pages together:

```shell
node website/build.mjs --serve
```

This shows the website on <http://localhost:4173> and builds it again whenever you reload a page. Without `--serve` it only writes `website/dist`.

## Where things are

```text
build.mjs           Builds the pages. Wraps plugin/Guqin/jianzipu.js, so the popup and the palette on the website follow the plugin
src/text/           All text, one file for each language
src/pages/          The structure of the pages
src/js/, src/css/   The popup, the guqin and its sound, the characters that write themselves, the style
src/data/           Brush strokes taken from the font, made by tools/assets.py
public/             Pictures, fonts and the files for Cloudflare, copied as they are
tools/              Scripts that make src/data and public
```

The texts of the two languages belong together. If you change one, please change the other too.

## When something changes

After a change to the font, run this and commit the results:

```shell
pip install -r website/tools/requirements.txt
python website/tools/assets.py
```

After new Chinese text, the fonts need the new characters. `website/tools/fonts.py` says where to get the originals.

The version number and the download link are those of the last version with a date in `CHANGELOG.md`. If the plugin is already further, the website says that its popup and palette are from a version to come. The install steps and the known limits in `src/text` are written by hand, so compare them with the README before a release.

The website belongs to [brinsleymorrison.com](https://www.brinsleymorrison.com). The header has a small link back to it, and the footer has the same layout and links as the one there. If the menu, the social links or the privacy page change there, change them in `src/layout.mjs` and under `brinsley` in `src/text` as well.

## Pictures

The guqin, the close-up and the handbook are 3D renders. `tools/guqin.py` builds the instrument in Blender, `tools/pages.py` prints the pages of the book, and `tools/images.py` makes the sizes that the website loads:

```shell
pip install bpy pillow
python website/tools/pages.py renders
python website/tools/guqin.py top renders/top.png 3600 160
python website/tools/guqin.py close renders/close.png 2560 110
python website/tools/guqin.py book renders/book.png 2400 90 renders
python website/tools/images.py renders
```

The red markers on the guqin are drawn by `src/js/strings.js`. Its measures are the ones in `tools/guqin.py`, so change both together. The score of 酒狂 and the full text in the book are not in this repository, only the finished pictures.

`tools/share.mjs` takes the pictures for link previews. It needs Playwright.

## Hosting

The website is made for [Cloudflare Pages](https://pages.cloudflare.com). The addresses that Vercel gives out don't open in mainland China. After every change on `main`, the workflow [`website.yml`](../.github/workflows/website.yml) builds the website and uploads it. Cloudflare can't fetch it from GitHub by itself, because [it doesn't support repositories with SHA-256 commits](https://developers.cloudflare.com/pages/platform/known-issues/#git-configuration) like this one.

The workflow needs a Cloudflare API token that may edit Cloudflare Pages and read the account settings. It is saved in the repository as the secret `CLOUDFLARE_API_TOKEN`. `SITE_URL` in the workflow is the address of the website, because search engines and link previews need whole addresses.

Visitors from mainland China who open `/` or `/font` are sent to the same page in Chinese. `public/_worker.js` does this, and `public/_routes.json` keeps it away from all other addresses. The language link in the menu still leads to the English pages, because the worker leaves everybody alone who comes from the website itself. The same goes for links from brinsleymorrison.com, which has its own English and Chinese pages. `node tests/test-website.mjs` tests it.

Another host can serve `website/dist` as well, but without the redirect.

## Licences

The code is under the GPL v3 like the plugin. The fonts are under the SIL Open Font License 1.1, see [OFL.txt](public/fonts/OFL.txt). The icons in the footer are from [Ionicons](https://ionic.io/ionicons), under the MIT licence.
