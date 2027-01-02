# CLAUDE.md — 9 Barris Imatge

Documentació per a sessions de Claude. Només fets verificats dels fitxers del projecte.

> **Historial de sessions**: [`gestio/SESSIONSLOG.md`](gestio/SESSIONSLOG.md)
> **Recerca** (fotògrafs, concurs Cordoncillo): [`gestio/RECERCA.md`](gestio/RECERCA.md)
> **Tasques pendents**: [`.taques/TASQUES.md`](.taques/TASQUES.md)

- **Demanar permís abans d'inventar**: cal demanar permís per vols inventar creativament coses (textos, funcionalitats, disseny, etiquetes…). Quan hem consensuat un pla cal aplicar-lo sense tonteries (sense re-verificar el que ja està verificat i registrat), a no ser que puguis trencar res — en aquest cas aturar i avisar abans.

## REGLA PRIMERA (obligatòria)

- **No implementar mai res pel meu compte.** Ni contingut, ni textos, ni disseny, ni enllaços, ni estructures noves. Els suggeriments són benvinguts, però **cal presentar-los i esperar una aprovació explícita de l'usuari abans de tocar cap fitxer.**
- **No inventar fets** (dates, dades, textos, noms) ni afegir frases "de farciment" no demanades.
- **No canviar el disseny** (colors, bandes, marges, tipografia, ordre, components) sense aprovació explícita, tant per fer canvis nous com per revertir els existents.
- Si quelcom és ambigu, **preguntar**; no assumir ni improvisar.
- El rigor per sobre de la velocitat: verificar sempre a `content/` i `layouts/` abans de donar per fet què hi ha.
- **Serveis externs**: abans de provar un servei extern nou, cal estudiar-ne totes les condicions d'ús i documentar-ho a `gestio/` o `drafts/` (lligó de la quota de Codeberg, 2026-09-21).

## Protocol d'inici de sessió (obligatori)

A l'inici de **cada** sessió, abans de treballar:

1. **Sincronitzar els repositoris**: `git fetch github --prune` i comprovar que `main` estigui al dia (el remot `origin` apunta al Codeberg vell, esborrat).
2. **Iniciar la gestió d'hores**: activar/enregistrar el temps (skill `time-tracker`, `.taques/`).
3. **Recompte del web**: nombre de posts i membres (GoatCounter per a usuaris).

## Loop de tasques (definit per l'usuari, 2026-09-24)

Quan l'usuari demani «loop de tasques» o «seguim amb les tasques pendents»:

1. **Llistar** les tasques pendents de `.taques/TASQUES.md` amb l'estat real verificat (no assumir res). En tancar-ne una, moure-la a «Fetes» amb data, temps i commit.
2. **Pensar la millor manera** de fer la tasca i **fer-la** (amb aprovació explícita abans de tocar fitxers/disseny).
3. **Verificar** (build + navegació real + desplegament). **Si no passa la verificació, arreglar-ho** i repetir.
4. **Si no es pot seguir per faltar una decisió**: congelar la tasca (anotar el que falta i per què), avisar, i passar a la següent.
5. Repetir fins acabar la llista.

## El projecte

Lloc web estàtic del **Col·lectiu 9 Barris Imatge** (Barcelona), migrat de Blogger a Hugo + PaperMod i publicat a GitHub Pages.

## Estat real (verificat el 2026-10-04)

- Producció: `https://9barrisimatge.org/`, desplegada per `.github/workflows/deploy.yml` des del push a `main`.
- Repositori de producció i CMS: **GitHub `112books/9bi`** (`main`). Publicació: `git push github main`.
- Remotes locals: `github` = GitHub (`https://github.com/112books/9bi.git`, producció); `taro` = Codeberg (`ssh://git@codeberg.org/linuxbcn/taro-photo-app.git`, distribuïble); `origin` apunta al repo vell `linuxbcn/9bi`, **esborrat el 2026-10-04**.
- **Taro Photo App (distribució)**: `https://codeberg.org/linuxbcn/taro-photo-app` (`main` + tags `v1.0.0`, `v1.0.1`, `v1.0.2`, `v1.0.3`). Repositori net amb el web, el bundle `modules/taro/`, el mòdul opcional de Telegram, `INSTALL.md` i `CHANGELOG.md`, sense contingut ni dades del 9bi. Branca local de treball `taro-neta` (worktree `tmp/taro-neta`); es publica amb `scripts/publish-taro.sh X.Y.Z`.
- Tema PaperMod vendored a `themes/PaperMod/`.
- **Posts actuals**: 3.026 (3.006 migrats de Blogger + 20 articles nous), 19 carpetes d'anys (2008–2026).

## Comandes

- Servei local: `hugo server -D` → http://localhost:1313
- Build: `hugo --minify` → `public/`
- Stats locals: `python3 scripts/fetch_9bi_analytics.py` (requereix `GOATCOUNTER_API_KEY`)
- Més visitats: `python3 scripts/goatcounter_popular.py --days 30` (requereix `GOATCOUNTER_API_KEY`)
- Recompte de posts: `python3 scripts/actualitza_recompte.py` (`--dry-run` per veure-ho sense escriure); el CI també l'executa en cada publicació
- Miniatures de portada: `python3 scripts/portades_miniatures.py` (`--dry-run` per veure què faria); el CI les genera i les desa a cada publicació
- Config del gestor en JSON: `python3 scripts/cms_config_json.py` (genera `static/admin/config.json` de `config.yml`; el CI també el passa)
- Publicar Taro: `scripts/publish-taro.sh X.Y.Z [nota]` (build + snapshot d'un commit + push a Codeberg; `DRY_RUN=1` per comprovar-ho sense publicar)

## Versions (verificades)

- Hugo **0.164.0 extended** (fixada a `.github/workflows/deploy.yml`)
- Sveltia CMS **5.26.1** (autoallotjat a `static/admin/sveltia-cms.js`, amb els `chunks/` al costat). El bundle, els chunks i l'`index.html` els governa el repo `112books/sveltia-catala` (privat) i es reparteixen amb `./scripts/rollout.sh`; aquí no es toquen a mà.

## Configuració (`hugo.toml`)

- `baseURL` **https://9barrisimatge.org/** (producció) · title "9 Barris Imatge" · `locale ca` · `timeZone Europe/Madrid`
- `uglyURLs = true` · `[permalinks] posts = "/:year/:month/:slug"` · `[pagination] pagerSize = 8`
- `[markup.goldmark.renderer] unsafe = true` · `[markup.goldmark.parser.attribute] block = true`
- Taxonomies: `tag → tags`, `category → categories`, `author → author`
- `params`: `defaultTheme = "dark"`, ShowPostAuthors=true, ShowBreadCrumbs=false, ShowReadingTime=false, ShowShareButtons=false, ShowPostNavLinks=true, ShowCodeCopyButtons=true, ShowWordCount=false, comments=false
- `menu.main`: Inici(/), Arxiu(/archive/), Qui som(/qui-som/), El Concurs(/concurs/), FAQ(/faq/), Cerca(/search/), Contacte(/contacte/) — **la Guia NO hi és** (interna, a `/guia/`, `noindex`)
- `menu.footer`: Arxiu 9bi, Etiquetes/Tags, Més visitats, Estadístiques del web, Cerca, Projectes

## Estructura de fitxers (verificada)

```
content/
├── posts/YYYY/                  # posts en subcarpetes per any; URL depèn del front matter (permalinks /:year/:month/:slug)
├── qui-som.md, concurs.md, contacte.md, privacitat.md, avis-legal.md, cookies.md, credits.md
├── subvencions.md               # url: /qui-som/subvencions/ (pàgina filla)
├── search.md (layout "search"), archive.md (layout "archives")
├── mes-visitats.md (layout "popular" + hiddenInRss: true)
├── guia/                        # _index.md + 7 subpàgines: robotsNoIndex + hiddenInRss + sitemap.disable
├── projectes/<slug>/index.md    # projectes públics (estat, responsable, sessions, etiqueta del blog); 13-b, retrat-gegant
└── (documentacio/ ja no hi és: actes i concurs intern al repo PRIVAT 112books/9bi-intern, des del 2026-10-01)
layouts/
├── baseof.html                  # SOBREESCRIT: clau de caché del footer
├── single.html                  # SOBREESCRIT: h1 amb visualTitle si el front matter el porta; header_image a tot l'ample
├── index.html                   # portada en mosaic (grid de fotos, paginat)
├── archives.html                # arxiu + índex d'anys a la dreta
├── taxonomy.html                # SOBREESCRIT: núvol d'etiquetes (/tags/)
├── 404.html                     # SOBREESCRIT: 404 útil amb cerca directa
├── author/term.html             # pàgina de posts per autor (mosaic paginat)
├── projectes/{list,single}.html  # /projectes/: llista i fitxa (sessions amb només les columnes amb dades + mosaic de l'etiqueta); sense tasques
├── _shortcodes/membres.html     # taula de membres (actius + antics)
├── _shortcodes/rel.html         # {{< rel "/ruta" >}} → relURL base-aware
├── _default/popular.html        # llista de més visitats (llegeix data/popular.json)
├── _markup/render-image.html    # reescriu rutes d'imatge que comencen per «/» amb relURL
└── _partials/
    ├── header.html              # SOBREESCRIT: icones SVG per .Identifier + sticky + franja vermella
    ├── footer.html              # SOBREESCRIT: banda accent + 5 columnes + CC + count-up + reveal
    ├── post-share.html          # botons de compartir per entrada (WhatsApp, Telegram, FB, correu, copia)
    ├── post-comments.html       # llista de comentaris + formulari (moderació prèvia)
    ├── seo-title.html           # títol SEO: seoTitle o title sense prefix de data
    ├── head.html                # SOBREESCRIT: usa seo-title.html
    ├── extend_head.html         # preload de fonts + GoatCounter → 9bi.goatcounter.com
    ├── extend_footer.html       # BUIT
    └── extend_post_content.html # botó "Veure tot l'àlbum de fotos" (si album_url)
assets/css/extended/custom.css  # mosaic, tipografies, peu, formulari, membres, 404, concurs…
static/admin/{config.yml,config.json,index.html,sveltia-cms.js}  # config.json: generat de config.yml (no editar)
static/images/                  # imatges (media_folder del CMS)
static/stats/                   # dashboard /stats/ (Chart.js + analytics.json, noindex)
data/membres/                   # un fitxer .yml per membre (autor, nom, malnom, web, instagram, actiu)
data/popular.json               # top visites (generat per goatcounter_popular.py)
data/comentaris/                # comentaris aprovats (JSON per post, creats via API GitHub)
intern/                         # clon local del repo PRIVAT 112books/9bi-intern (documentació interna; a .gitignore)
gestio/SESSIONSLOG.md           # historial detallat de sessions
gestio/RECERCA.md               # recerca: fotògrafs de NB, cronologia concurs Cordoncillo
.github/workflows/deploy.yml    # CI/CD: push a main + cron cada hora
.taques/TASQUES.md              # font única de tasques pendents
```

## Front matter (convencions reals)

- **Posts**: `title`, `date` (ISO), `year` (any), `author`, `slug` (obligatori, estable), `tags` (llista), `cover.image` (opcional, `/images/covers/…`), `album_url` (opcional), `videos` (opcional, llista d'URLs de YouTube o Vimeo), `description` (opcional = meta SEO), `seoTitle` (opcional = títol SEO sense prefix data)
- **Cobertes**: `cover.image` ha d'apuntar a una miniatura WebP de com a màxim 640 px dins `/images/covers/`. Des del 2026-11-15 és automàtic: `scripts/portades_miniatures.py` (al CI, abans del build) converteix tota portada que apunti a un original de `/images/` i reescriu només la línia `image:` del bloc `cover:`
- **ALT**: `cover.alt` (opcional) és el text alternatiu de la foto principal; si falta, s'usa el títol. El mateix ALT surt a la portada, a «Avui fa…», a les llistes per autor i a `/projectes/`. `header_image` + `header_image_alt` (opcionals) mostren una foto de capçal a l'article
- **Destacat**: al gestor és el selector «Destacar a la portada» (Sí / No, per defecte No), que desa `pinned: si` + `weight: -1` (i en triar No esborra el `weight`). Les dues coses posen l'article primer al mosaic de la portada. El `weight` és imprescindible: `.Paginate` reordena la col·lecció que rep per l'ordre per defecte (pes → data), així que `sort`/`where`/concatenacions a la plantilla no serveixen. Només afecta la portada
- **Àlbum de fotos** (`album_url`): enllaç extern (Google Photos, Picasa, Flickr…). Es mostra el botó «Veure tot l'àlbum de fotos» al final de l'article i, des del 2026-12-06, la **foto principal de la fitxa** també enllaça a l'àlbum i s'obre en pestanya nova (`layouts/single.html`, classe `.cover-album-link`). Només si hi ha `cover.image` i la portada no està amagada a la fitxa; als mosaics el clic continua portant a l'article. En passar-hi el ratolí (o amb focus de teclat) la foto fa un zoom suau i apareix l'etiqueta «Àlbum de fotos →» a dalt a la dreta; als dispositius tàctils no es mostra
- **Pàgines**: `title`, `description`, `url` (ruta final explícita)
- **Guia**: `robotsNoIndex: true` + `hiddenInRss: true` + `sitemap.disable: true`
- **Documentació**: `draft: true`

## Sveltia CMS (`static/admin/config.yml`)

- Backend `github`: repo `112books/9bi`, branca `main`. Entrada: PAT classic (scope `repo`) via «Sign In with Token».
- `media_folder: static/images` · `public_folder: /images`
- **31 col·leccions**: 19 d'articles per any (`posts-YYYY`, carpetes físiques `content/posts/YYYY/`, `sortable_fields: date desc`), `web-pages` (13 pàgines fixes, camps tècnics com a `hidden`), `guia`, `projectes` (`content/projectes/{{slug}}/index.md`, sessions com a llista), `membres`, 8 col·leccions «Àlbums per arreglar».
- **Gestor intern** `static/admin/intern/` (repo **privat** `112books/9bi-intern`): col·leccions `actes` (assistents, acords, tasques amb `id`/estat, visibilitat) i `concurs`, i `tasques.html` (tasques obertes llegides per l'API de GitHub amb el token de la sessió). Detall a `gestio/SESSIONSLOG.md` (2026-09-30 v2).
- **Cap col·lecció «Tots els articles»**: els 3.026 posts feien trigar el carregament; s'usa la cerca immediata del Sveltia.
- **Rail propi** (`static/admin/index.html`): lateral nativa amagada (`#nc-root .primary-sidebar { display:none !important }` + `MutationObserver`); `<aside class="cms-rail">` amb desplegable d'anys 2026→2008, «Documentació interna» (→ `/admin/intern/`), Àlbums (per login a `CMS_ALBUMS`), Administració.
- **`CMS_AUTHORS`**: mapeja login GitHub → nom d'autor (hook `preSave`). Cal afegir cada editor nou. Ara: `112books` → Joan «Linux» i `ismaelutrilla-bot` → Ismael Utrilla.
- **Filtre per autor** (2026-11-15): el gestor arrenca amb `CMS_MANUAL_INIT`. `static/admin/index.html` llegeix el login de la sessió (`sveltia-cms.user`) i, si és a `CMS_AUTHORS` i **no** a `CMS_MASTERS` (`["112books"]`), carrega `static/admin/config.json` (generat de `config.yml` per `scripts/cms_config_json.py`), hi afegeix a les 19 col·leccions d'articles `filter: {field: author, value: <nom>}` i el nom com a `default` de l'Autor, i inicialitza amb aquesta config. Després del primer login es recarrega un sol cop. Si res no carrega, `CMS.init()` normal. **És cosmètic**: amb Write al repositori, un editor podria editar-ho tot.
- **Miniatures de portada** (2026-11-15): `scripts/portades_miniatures.py` converteix a WebP ≤640 px les portades que apunten a originals i reescriu només `cover.image`; el CI les genera i les desa. Aplicat als 11 articles que penjaven originals (13,7 MB → 508 KB).
- **`CMS_ALBUMS`**: mapeja login → col·lecció de recuperació. Ara: `112books` → `recuperacio-joan-linux`.
- **ALT i destacat** (2026-10-25): a les 19 col·leccions d'articles, «Fotografia principal» porta el camp `alt`, i hi ha `header_image` + `header_image_alt` i el selector `pinned` (Sí / No, per defecte No; era una casella fins al 2026-12-16). El hook `preSave` de `static/admin/index.html` desa `pinned` com a `weight: -1` (i el treu en triar No). Guia per editors: «Text alternatiu (ALT) de la foto» i «Destacar un article al capdamunt de la portada» a `/guia/publicar-article.html`.
- **Camp «Vídeos»**: a les 19 col·leccions d'articles, `videos` (llista opcional d'URLs de YouTube o Vimeo); `layouts/_partials/extend_post_content.html` en renderitza un reproductor responsiu per element, al final de l'article, i encara accepta el camp antic `video` (singular). Immune a l'editor enriquit. Guia pública: secció «Vídeos de YouTube o Vimeo».
- **Sense peu propi**: el peu del CMS (filet vermell + CC + «Powered by LinuxBCN…») es va eliminar el 2026-10-01 (commit `cfd0e3ba86`) perquè xocava amb l'editor del cos; el CSS mort que quedava a `/admin/intern/` es va treure el 2026-10-02.

## CI/CD (`.github/workflows/deploy.yml`)

- Trigger: **push a `main`** + cron `0 * * * *` (cada hora, per refrescar /stats/ i /mes-visitats/; des del 2026-12-16) + `workflow_dispatch`
- Steps: checkout → Hugo 0.164.0 → `cms_config_json.py` (pip `pyyaml`) → `actualitza_recompte.py` → `portades_miniatures.py` (pip `pillow`) → `fetch_9bi_analytics.py` (si `GOATCOUNTER_API_KEY`) → `goatcounter_popular.py` → `hugo --minify --environment production` → deploy GitHub Pages → commit de `CLAUDE.md`, `static/admin/config.yml`, `content/posts` i `static/images/covers` (si han canviat)
- **Recompte automàtic** (2026-10-25): `scripts/actualitza_recompte.py` reescriu la línia «Posts actuals» de `CLAUDE.md` i les mencions «N posts» (`CLAUDE.md` + comentari de `static/admin/config.yml`). El CI el passa a cada publicació i desa el resultat amb `GITHUB_TOKEN` (step `continue-on-error`, que no torna a disparar el workflow; fa `pull --rebase` si el CMS ha publicat mentrestant).
- **Avisos no bloquejants**: Node.js 20 obsolet a les accions; `ubuntu-latest` migrarà a Ubuntu 26 el 19/10/2026. (T-21 pendent: SHA-pin de les accions.)

## Servidor (Dinahosting — `linuxbcn0`)

- Host: `vl28359.dinaserver.com` (82.98.166.123). SSH: compte **`linuxbcn0`**, key `id_ed25519`.
- **`konsento`/`naubostik` és un compte diferent — no tocar mai.**
- Dinahosting acaba el TLS davant d'Apache i envia `X-Forwarded-Proto`. **No usar `%{HTTPS}` sol** per redirigir (bucle 301); cal comprovar les dues condicions als `.htaccess`.
- Regla del proveïdor: **cap document públic ha de dir «Dinahosting»**. LinuxBCN ofereix l'allotjament com a servei propi.
- **Serveis actius**:
  - `vots-cordoncillo.linuxbcn.com` → `~/apps/vots-cordoncillo/` (port 8301). S'obre **01/12/2026 00:00**, es tanca **15/12/2026 23:59:59**. Geofence: lat 41.441623, lon 2.179794, radi 500 m (Casal de Barri de Prosperitat). **BBDD** recreada el 30/11 amb les 100 obres; els vots s'hi acumulen (no esborrar `data.db` mentre la votació sigui oberta). Des del **30/11** la llista d'obres és la **numeració 1–100** (`rang = 1..100 | Obra %03d`), sense títol ni autor: el Casal identifica cada foto pel número (decisió de l'usuari), i el recompte dona un número guanyador que es comunica al Casal.
  - `formularis.linuxbcn.com` → `~/apps/formularis/` (port 8302). SMTP: `9barrisimatge-org.correoseguro.dinaserver.com:465`.
  - Certificat SSL: vàlid fins al **20/01/2027** (renovat el 22/10/2026; SAN: vots-cordoncillo, formularis, sbb, linuxbcn.com, www).
  - Telegram: `~/apps/telegram/telegram_post.py`, cron 30 min, llegeix `/posts/index.xml`. `state.json` amb 3.008 guids marcats — **no tocar ni esborrar**.
  - Comentaris: `~/apps/formularis/comentaris.py`, `github_token` fine-grained (Contents RW de `112books/9bi`).

## Decisions clau (per no repetir debats)

- **Col·lectiu, mai «associació»**: el nom legal és «Col·lectiu 9 Barris Imatge».
- **Slug estable**: el camp `slug` no s'ha de tocar un cop publicat; el canvi trenca l'URL. Hi ha un avís al CMS i un hook que el recupera si queda buit.
- **Antics membres** (no «veterans»): el terme per al grup `actiu: false`.
- **No hi ha col·lecció «Tots els articles»** al CMS: massa lent amb 3.026 posts.
- **`analytics.json` al repo és el fallback**: la versió desplegada es genera en cada CI run. Si GoatCounter retorna buit, el script **conserva el fitxer existent** (no actualitza). Diagnòstic si /stats/ va enrere: comprovar el secret `GOATCOUNTER_API_KEY` a GitHub Actions i els logs del workflow.
- **Codeberg = distribució de Taro, no backup**: la producció del web és GitHub. Codeberg allotja el distribuïble `linuxbcn/taro-photo-app` (repo nou i lleuger, snapshot d'un sol commit per versió); el vell `linuxbcn/9bi` es va esborrar el 2026-10-04.

## Problemes coneguts / pendents

> Font única: [`.taques/TASQUES.md`](.taques/TASQUES.md).

- **T-07 🟡**: convidar editors al CMS amb accés Write (primer editor real: Ismael Utrilla, 2026-11-15).
- **macOS i noms del CMS**: si un post creat des del gestor porta accents al nom del fitxer, `git status` en pot mostrar un duplicat fantasma (normalització Unicode). Per afegir-lo: `git -c core.precomposeunicode=false add content/posts`. Passa al post «Ella també hi era» (2026-11-15), renombrat a NFC al commit `ebd765064a`.
- La resta a TASQUES.md.
