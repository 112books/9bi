# Tasques de 9 Barris Imatge

Font única de tasques del projecte (des del 2026-09-27). **Els pendents ja no s'escriuen al `CLAUDE.md`.**

- **Pendents**: aquí, amb ID fix (`T-NN`), prioritat, data d'alta i termini.
- **Fetes**: quan es tanca una tasca, passa a «Fetes» amb data, temps i commit.
- **Detall de cada sessió** (hora a hora, què s'ha verificat): el registre diari `AAAA-MM-DD.md` d'aquesta mateixa carpeta.
- Aquesta carpeta és **pública** (el repositori de GitHub ho és): mai cap secret, contrasenya ni token.
- Històric del backlog anterior, tal com era al `CLAUDE.md`: [`arxiu-backlog-claude-2026-09-27.md`](arxiu-backlog-claude-2026-09-27.md).

Prioritats: 🔴 crític · 🟠 abans de l'exposició · 🟡 quan puguem · ⚪ idea / sense data.

## Pendents

| ID | P | Tasca | Alta | Termini | Estat / notes |
|---|---|---|---|---|---|
| T-06 | 🟡 | Desactivar Blogger | 21/09 | — | En espera, decisió de l'usuari: **de moment no s'apaga**. DNS ja apunten a 9barrisimatge.org |
| T-07 | 🟡 | Editors al CMS: convidar col·laboradors amb Write, comprovar que els no-admin només veuen els seus posts i si algú ja ha iniciat el seu usuari | 21/09 | — | **15/11: primer editor real.** Ismael Utrilla (`ismaelutrilla-bot`, 110 articles) va enviar el formulari `/incorpora-te/`, acceptat i convidat amb **Write** a `9bi` i a `9bi-intern`; afegit a `CMS_AUTHORS`. Els no-admin ja **només veuen els seus articles** (filtre per autor a `static/admin/index.html`, commit `5e53a3b0fb`) i l'autor per defecte és el seu. **Pendent**: repetir l'alta amb la resta d'editors i, sobretot, l'avís que el filtrat és cosmètic (tothom amb Write pot editar-ho tot) |
| T-09 | 🟡 | Enllaços d'àlbums morts (Picasa → Google Photos), autor per autor | 18/09 | — | En marxa. Pipeline verificat (`scripts/albums_fix.py recull/validate/apply`); 10 fitxes de Joan Linux aplicades als posts (commit `b42e04f85`). CMS: camp `album` readonly + `filter` per amagar les corregides. 1.178 pendents de 1.189 fitxes a `recuperacio/`. |
| T-14 | ⚪ | Publicació automàtica a Instagram i Facebook + enllaços al web | 18/09 | — | Mateix patró que T-13 (`modules/telegram/`: RSS de `/posts/` + `state.json` + cron) |
| T-18 | 🟡 | Auditoria d'accessibilitat | 17/09 | — | **Informe** a `drafts/2026-10-02-auditoria-accessibilitat.md`. **Aplicades (02/10)** les correccions sense canvi visual: botó PDF fora del `tablist` del concurs, `aria-label` a les navegacions (menú, paginació, entrada anterior/següent); la 404 ja tenia `<main>` (fals positiu del servidor de proves). **Pendent de decisió de disseny**: contrast (etiquetes, Arxiu, vermell petit del concurs) i nivell de títol de la FAQ |
| T-19 | ⚪ | 5a pestanya de «Qui som»: Història de la fotografia a Nou Barris | 18/09 | — | Recerca feta, galeria en suspens |
| T-20 | ⚪ | Membres: completar els Instagram que falten | 18/09 | — | |
| T-23 | ⚪ | Revisió jurídica final de l'adequació RGPD | 18/09 | — | |
| T-26 | ⚪ | Control de fitxers del Concurs Cordoncillo (bases, històric…) | 18/09 | — | |
| T-31 | 🟡 | Projectes (Fase 2): fitxes públiques a `/projectes/` (13-B, retrat gegant) | 01/10 | — | **Publicada** (PR #12). 02/10: taula de sessions per ruta (1B, 2B, 3, 4) amb articles, apilada al mòbil; etiqueta `13-B` afegida a 5 posts; projecte nou **Els Inoblidables** (Residència Porta, 2015). Falta: revisió en viu de l'usuari i dades no publicades (coordinació, estat de la ruta oberta del 23/10/2016). 02/10: **Els Inoblidables en esborrany** (`draft: true`, decisió de l'usuari: àlbums de Picasa morts i pendent de confirmar si es pot publicar); Retrat gegant passa a `aturat`, **text pendent que el dicti l'usuari**. 02/10: **to propi i fil d'Ariadna** (franja suau vermell 9bi, «Inici › Projectes › …», xips d'estat/responsable/dates) i **`/projectes/proposa/`** (formulari que envia al servei de contacte amb assumpte «Proposta de projecte»; botó a la llista i a cada fitxa). **Pendent provar l'enviament real** |
| T-33 | 🟡 | Enllaços `album_url` morts fora de Picasa (casalprospe, ulls.info, linuxbcn.homeip, cybercasal9b, dropbox, posterous…): substituir o treure el botó «Veure tot l'àlbum» | 04/10 | — | Detectat revisant les cobertes externes mortes. T-09 cobreix només els de Picasa/Picasaweb |
| T-38 | 🟡 | El build local no passa amb el `hugo` de `~/bin` (0.173.0): les plantilles fan servir `.Language.LanguageDirection`, `.Language.LanguageCode` i `.Site.Data`, marcades com a obsoletes (0.156–0.163) i ja retirades a la 0.173. El CI va fixat a la 0.164.0 i passa | 02/01 | — | Detectat en la sessió del 02/01; el build surt net amb `hugo-0.168.0`. Actualitzar les plantilles abans de pujar la versió del CI |
| T-36 | 🟡 | Trofeus del 37è concurs amb l'Escola Massana (disseny de l'alumnat del CFGS de Modelisme Industrial) | 10/12 | — | **Briefing i acord arxivats** al repo privat (`intern/concurs/trofeus-massana/`, commits `303f33f` i següents). Briefing: **4 trofeus**, **500 €**, placa 80 × 30 mm, dimensions ≤ 500 mm, treball del **30/03 al 30/04/2027**. **Correu enviat** a Jaume Mendieta el 10/12 (entitat signant + seguiment fotogràfic). **Pendent**: resposta de la Massana; emplenar l'acord (NIF de PECA2 **G-64781123**, persona representant), corregir «Modeslime» i les dates en blanc, i designar qui signa |

### Tancades sense fer

| ID | Tasca | Data | Motiu |
|---|---|---|---|
| T-22 | Reobrir l'issue #2522 de Codeberg (quota) | 04/10 | Ja no cal: el repositori vell `linuxbcn/9bi` s'ha esborrat i la distribució viu en un repo nou i lleuger (`taro-photo-app`) |
| T-28 | Staging a Codeberg amb els CSS trencats | 04/10 | El repositori i l'staging vells s'han esborrat; el distribuïble nou no en té |
| T-01 | Llista definitiva d'obres de la votació (número, títol, autor, categoria) | 30/11 | No cal (decisió de l'usuari): la votació va obrir amb la numeració 1–100 i el Casal identifica cada foto pel número; el recompte dona un número guanyador que es comunica al Casal. Anotat al protocol intern |
| T-02 | Rotar `admin_secret` i `secret` de la votació | 27/09 | Decisió de l'usuari: risc acceptat, no es rota |
| T-15 | Butlletí, correu per a cada membre + genèric, i grup de correu | 28/09 | Decisió de l'usuari: el pla de correu només permet 10 comptes. Cada membre fa servir el seu correu personal i el col·lectiu es comunica (i vota) pel grup privat de Telegram. El butlletí queda aparcat: les novetats ja surten al canal públic de Telegram |

## Fetes

### Registre per tasca (des del 2026-09-25)

| Data | ID | Tasca | Temps | Commit |
|---|---|---|---|---|
| 02/01 | — | **El destacat a la portada passa a ser un selector Sí/No (per defecte No)**: a les 19 col·leccions d'articles el camp `pinned` deixa de ser una casella i passa a ser el desplegable «Destacar a la portada» amb **No** (`no`, per defecte) i **Sí** (`si`); `hint` curt; el hook `preSave` de `static/admin/index.html` desa `weight: -1` amb Sí, esborra el `weight` amb No i normalitza els valors antics (`true`/`false`) a `si`/`no`; 14 posts passats de `pinned: false` a `pinned: 'no'`; guia, `CLAUDE.md` i el comentari de `layouts/index.html` actualitzats. El 36è Concurs ja el va desmarcar l'usuari des del gestor. Verificat amb build net, desplegament verd i `/admin/config.yml` en viu | ~10 min | `659b309509` |
| 19/12 | — | **Pendents resolts i /concurs/ amb els guanyadors per defecte**: pestanya «Guanyadors» primera i oberta en entrar (6 pestanyes: Guanyadors, L'edició 2027, L'edició 2026, El vot del públic, Història del concurs, Els trofeus); pestanya nova «L'edició 2027» amb l'avís («Propera edició · 2027» + «Aviat prepararem la 37a edició…»); pestanya «El vot del públic» i eyebrow del 2026 en passat; `gestio/RECERCA.md` amb els guanyadors de 2026, 2025, 2024, 2021 i 2019 a la cronologia. El CSS `.avis-concurs*` es queda (decisió de l'usuari) | ~40 min | `f7855cf81e` |
| 19/12 | — | **El 36è concurs passa a l'històric i fora l'avís flotant**: treta la crida `{{ partial "avis-concurs.html" . }}` de `layouts/baseof.html` (el partial i el CSS `.avis-concurs*` es queden per a la propera edició); bloc nou **2026 · XXXVI edició** a la pestanya *Guanyadors* de `/concurs/` amb la taula de guanyadors i les 4 fotos convertides a WebP ≤ 1600 px a `/images/concurs/`; fila 2026 de la taula «Història del concurs» amb enllaços als articles dels guanyadors i del lliurament. Verificat amb build net i navegador real | ~35 min | `472a38ccec` |
| 16/12 | — | **Tancament de la votació del públic del 36è concurs**: còpies de `data.db` i `config.ini`, export CSV signat, `/admin/tancar` (`tancada = 1`, `tancada_a = 2026-12-16 14:37:11`) i verificació posterior (`/health` 200, cap vot nou). Recompte: **58 vots** (0 en paper), 58 dispositius, 16 obres, **0 anomalies**; guanyadora **l'obra 015 amb 21 vots**. Desat al repo privat (`concurs/votacio-2026/`, commit `fd62818`) amb l'esborrany del missatge a en Ru | ~35 min | (servidor) |
| 16/12 | — | **Web: el cartell i l'avís flotant deixen de convidar a votar**: `/concurs/votacio/` diu «La votació del públic ja està tancada» i el peu passa a passat («Votació tancada el 15 de desembre de 2026»); l'avís flotant (`layouts/_partials/avis-concurs.html`) perd el bloc «Vot del públic» i queda només amb el lliurament de premis i concert del 18/12. Verificat en viu | ~15 min | `e8c5ecef8` |
| 16/12 | — | **Estadístiques: el comptador ja inclou el dia d'avui**: GoatCounter tracta `end` com a exclusiu a `/stats/hits` i `/stats/total`, i els dos scripts hi passaven la data d'avui (es perdia el dia). Corregit a `scripts/fetch_9bi_analytics.py` (end = demà només per a hits i total) i `scripts/goatcounter_popular.py`. Verificat en viu: l'`analytics.json` ja porta el 16/12 (23 visites) i el total puja de 4.215 a 4.238 | ~15 min | `f7ff962d2` |
| 16/12 | — | **CI: el cron de les estadístiques passa a cada hora** (abans cada 6 h): `.github/workflows/deploy.yml`, `0 */6 * * *` → `0 * * * *`, i `CLAUDE.md` actualitzat. Verificat: el cron consta al workflow remot i el run del push surt bé | ~10 min | `1e68092a1` |
| 16/12 | T-35 | **Seguiment de la votació**: els 403 s'aturen (últim el 12/12; cap el 13, 14 ni 15) i els vots pugen de 14 (07/12) a **58** | ~5 min | — |
| 16/12 | T-37 | **Peu del cartell**: «només es podia votar un cop» (el sistema és un vot per dispositiu, no per fotografia) | ~5 min | `e8c5ecef8` |
| 07/12 | — | **Taro Photo App v1.0.3 publicada a Codeberg**: inclou el bloc de geolocalització al formulari de votació i l'arranjament del canvi d'idioma; `CHANGELOG.md` amb l'entrada 1.0.3 (sense migració de BBDD). Snapshot d'un commit (`8427b3fe22`, 241 fitxers) a `taro/main` + tag `v1.0.3`; build de verificació previ amb `DRY_RUN=1` | ~25 min | `ef8d013d97` (worktree) |
| 07/12 | — | **Taro: mòdul de votació sincronitzat** amb el 9bi: `app.py` idèntic (bloc de geolocalització i ordre de l'i18n), `i18n/{ca,es,en}.ini` al dia i typo «per poder Voting» corregit al `ca.ini` | ~10 min | `ada62ff8af` |
| 07/12 | — | **Votació: l'idioma triat ja no el tapa el català**: `get_i18n` carregava el català al final i sobreescrivia es i en; ara el català va primer com a base. Verificat a producció amb `?lang=ca/es/en` | ~20 min | `9c082f49fd` |
| 07/12 | — | **Votació: bloc de geolocalització (opció A)**: sense ubicació confirmada el botó «Envia el vot» queda inactiu, surt un bloc amb els passos per a iPhone i Android (fonts oficials d'Apple i de Google) i, si s'intenta enviar, no es fa el POST. Desplegat a `vots-cordoncillo` amb còpies de seguretat i reinici; cap vot tocat | ~1 h 15 min | `471ec5607e` |
| 07/12 | — | **CMS: què és la miniatura de portada**: l'ajuda de «Fotografia principal» passa a dir que és *la* miniatura (portada, «Avui fa…», llistes per autor, xarxes) i la de «Foto de capçal» que **no** surt a la portada. A les 19 col·leccions, amb `config.json` regenerat | ~15 min | `82877ca233` |
| 23/11 | — | **Guia: com instal·lar RustDesk** (suport remot per als editors): secció nova a `/guia/crear-compte/` amb descàrrega oficial i instal·lació a Windows, macOS i Linux, permisos del sistema i passos de la sessió; client del Mac verificat a la **1.5.3** (última) i `gestio/RUSTDESK.md` actualitzat | ~30 min | `a0de746f2`, `d481a5c98` |
| 23/11 | — | **/concurs/: fites passades en blanc i negre**: cada fita del calendari porta `data-date`; un script compara amb la data d'avui i afegeix `is-past`, que el CSS posa en escala de grisos (tot el pas). Amb el 23/11 queden en B/N el 25 set i el 20 nov | ~15 min | `d3fdc9141` |
| 15/11 | — | **RustDesk documentat** com a eina de suport remot (`gestio/RUSTDESK.md`: regles de sessió, privacitat i alternatives) i **neteja d'originals**: 11 imatges que havien fet de portada i ja no referenciava ningú (145 MB → 131 MB a `static/images`) | ~25 min | (aquest commit) |
| 15/11 | T-34 | **Miniatura de portada automàtica**: `scripts/portades_miniatures.py` — si `cover.image` apunta a un original de `/images/`, genera un WebP de ≤640 px a `/images/covers/<hash>.webp` (nom derivat del contingut, com les 2.973 existents) i reescriu només aquella línia del front matter, amb comprovació que no canviï res més. Pas nou al CI (abans del build) i el commit automàtic final ara també desa `content/posts` i `static/images/covers`. Aplicat als **11 articles** que penjaven originals: **13,7 MB → 508 KB** | ~50 min | `2e99a11385` |
| 15/11 | — | **Cada autor veu només els seus articles**: `CMS_MANUAL_INIT` + `static/admin/config.json` (generat de `config.yml` per `scripts/cms_config_json.py`, pas nou al CI) + filtre per `author` i autor per defecte a les 19 col·leccions d'articles per als logins de `CMS_AUTHORS`; `CMS_MASTERS` ho veu tot. Verificat en producció: tu **78** entrades del 2026, Ismael **9** | ~1 h 30 min | `5e53a3b0fb` |
| 15/11 | — | **Guia de publicació = reflex de la fitxa**: taula de 16 camps en l'ordre del formulari amb què s'hi posa i per a què serveix + blocs de foto de capçal, adreça web (`slug`), títol SEO/descripció i pes de la foto | ~40 min | `ae1eea34f9` |
| 15/11 | T-07 | **Alta del primer editor**: formulari verificat al servidor (10:41:54), invitacions Write a `9bi` i `9bi-intern`, `CMS_AUTHORS`; el seu primer article publicat (`652a88e5c9`, `a0ee8b98e2`) surt signat amb el nom correcte | ~1 h | `91ef96bb39` |
| 26/10 | — | **Recompte de posts automàtic**: `scripts/actualitza_recompte.py` (idempotent, `--dry-run`) + step al CI que compta els posts de `content/posts` i desa «Posts actuals» a `CLAUDE.md` i les mencions «N posts» (`CLAUDE.md` + comentari de `config.yml`); recompte verificat a **3.017** posts i **19** carpetes d'anys (la doc en deia 20) | ~1 h | `c2755fc377` |
| 25/10 | — | **ALT a les cobertes**: `cover.alt` (amb recaiguda al títol) a la portada, «Avui fa…», mosaic per autor i `/projectes/`; camps nous al CMS (`alt`, `header_image` + `header_image_alt`) a les 19 col·leccions d'articles | ~1 h 15 min | `ffac82cb5c`, `290ff73dd5` |
| 25/10 | — | **Articles destacats**: la casella del CMS («Destaca'l al capdamunt») es desa com a `weight: -1` perquè `.Paginate` ignora qualsevol altre ordre; el post del 36è concurs queda primer a la portada | (inclòs a dalt) | `ffac82cb5c` |
| 25/10 | — | **Guia per a editors**: ALT de la foto principal i com destacar un article a `/guia/publicar-article.html` | ~20 min | `b5a2d49e3b` |
| 04/10 | — | **Miniatures de portada i cobertes externes mortes**: les 3 cobertes noves passen a WebP 640 px (−90% de pes a la portada) i s'auditen les 19 cobertes externes (6 recuperades, 13 sense coberta amb placeholder) | ~1 h 30 min | `d3b79bef9c`, `cac4f3a152` |
| 04/10 | — | **Script `scripts/publish-taro.sh`**: publica una versió nova de Taro a Codeberg (build de verificació + snapshot d'un sol commit + `push --force` + tag `vX.Y.Z`), amb `DRY_RUN=1` | ~15 min | `81c0bc2490` |
| 04/10 | T-32 | **Distribució de Taro a LinuxBCN**: la documentació del distribuïble i la pàgina `/ca/projectes/taro-photo-app/` ja s'apunten mútuament; la pàgina és en línia amb el repositori nou | ~30 min | `5a09705` |
| 04/10 | T-29 | **Taro Photo App publicat a Codeberg**: branca neta sense contingut ni internals del 9bi; snapshot d'un sol commit (`24ae3471da`, 241 fitxers, ~4 MiB); `main` i tag `v1.0.0` a `codeberg.org/linuxbcn/taro-photo-app`. `INSTALL.md`, `CHANGELOG.md` i README amb la URL de LinuxBCN. Build de Hugo net i Python compilat | ~2 h | — |
| 02/10 | T-24 | **Gillius en woff2**: `GilliusADF-{Regular,Bold}.woff2` generats amb fontTools (mateixos glifs, 37→19 KB); el CSS els carrega primer i deixa l'OTF de reserva; preload passat a woff2. Els OTF es conserven (els fa servir la votació). Provat: el navegador baixa només els woff2 | ~10 min | (aquest commit) |
| 02/10 | T-11 | **Cerca a les pàgines d'autor**: quadre de cerca a `/author/<slug>.html` que només busca entre les entrades d'aquell autor (camp `author` afegit a `index.json`, filtre a `fastsearch.js`, scripts carregats a les pàgines d'autor). Provat: Pedro Click + «concurs» → 18 resultats, tots seus; `/search/` igual; 375 px sense desbordament | ~25 min | (aquest commit) |
| 02/10 | T-10 | **Etiquetes per freqüència**: verificat que ja estava fet — `/search/` i `/tags/` ordenen les 1.684 etiquetes de més a menys (`ByCount`) | ~5 min | — |
| 02/10 | T-21 | **Seguretat CI/CD**: verificat que ja estava fet — accions del workflow fixades per SHA, els 11 `.dl-*` ja no hi són, `deploy.sh` rebutja credencials a la URL i `app.py` les redacta, `modules/taro/.gitignore` coherent. Únic canvi: `modules/autopublica/tools/deploy.sh` fa el build en un directori temporal nou (`mktemp` + `trap`), com la versió de Taro; provat amb un remot local | ~15 min | (aquest commit) |
| 02/10 | T-27 | **Reunions (Fase 1) tancada**: l'usuari ha creat l'acta real del 01/10 des de `/admin/intern/` (repo privat `9bi-intern`, commit `a8bc079`) | — | PR #11 |
| 01/10 | T-31 | **Projectes (Fase 2)**: `content/projectes/` (13-B amb 3 sessions dels posts, retrat gegant en idea), fitxa pública amb sessions i reportatges de l'etiqueta, enllaç al peu, col·lecció al CMS. Provat en navegador (escriptori i 375 px) | ~45 min | `dc193fe` |
| 30/09–01/10 | T-27 | **Admin intern (Fase 1)**: documentació interna moguda al repo privat `112books/9bi-intern`, `/admin/intern/` (actes amb assistents, acords, tasques, visibilitat) i `tasques.html` (tasques obertes + acta nova amb les obertes). Fusionat amb la PR #11 | ~2 h | `f5d0383`…`78bd705`, merge `5035f5c` |
| 30/09 | — | **Redirecció de l'URL del post de Naya** (canvi de títol al CMS) | ~10 min | `e36dc4c8ba` |
| 30/09 | — | **SEO al CMS**: `seoTitle` + títol SEO automàtic (sense data) i `description` com a meta descripció; plantilles `seo-title`/`head`/`opengraph`/`twitter_cards` | ~20 min | `3af5e5b920` |
| 30/09 | — | **Autor per defecte segons el login** (`CMS_AUTHORS` + hook `preSave`) | ~10 min | `3af5e5b920` |
| 30/09 | — | **URLs estables**: `slug` explícit als 4 posts sense slug + hook per als articles nous | ~12 min | `cfbd4d2c3b` |
| 30/09 | — | **Ajuda planera del camp slug** al CMS | ~4 min | `0d473080fa` |
| 30/09 | — | **Regressió del slug buidat pel CMS**: restaurat + alias + hook que el recupera | ~8 min | `c1781d476d` |
| 30/09 | — | Documentació, registre d'hores i sincronització | ~8 min | — |
| 28/09 | T-30 | 6 títols llargs escurçats (T-08) i convenció de Joan Linux `any-mes-dia - títol` aplicada als 26 posts seus del lot | ~25 min | `d2cc9eacf9`, `d6cd104746` |
| 28/09 | — | **Estadístiques**: `hits_by_day` es construeix amb els dies de `/stats/total` (abans la suma del top-50 no quadrava: 159 vs 166). Verificat en viu: total 166 = suma dels dies. Etiqueta «total any» → «total període» | ~30 min | `27d4b914ff` |
| 28/09 | T-08 | Títols: 20 posts que eren «Sense títol» + 75 títols repetits desambiguats (95 posts en total) i esborrat el post buit del 2008. Només el camp `title`; URL intactes. Build: 8.707 pàgines | ~1 h 20 min | `699e52a1b5` |
| 28/09 | T-12 | Proves de vot fetes per l'usuari des del telèfon; **el sistema va bé** (queda la prova final amb la llista definitiva, lligada a T-01) | — | — |
| 28/09 | T-04 | Certificat SSL: **renovat el 28/09** (automàtic), vàlid fins al **27/12/2026**, SAN per `vots-cordoncillo`, `formularis`, `linuxbcn.com` i `www`; `/health` 200 als dos serveis | ~10 min | — |
| 28/09 | — | **Versió distribuïble de Taro** (branca local `distribucio`): contingut del 9bi eliminat, plantilla amb marcadors `[POSA-HI: …]`, logo de l'aplicació i README de personalització. Build net | ~1 h 30 min | `90ebcc6379`, `af8a537d6f` |
| 28/09 | — | **Codeberg**: esborrada la branca `pages` (el build vell); el compte queda a l'espera del GC. GC demanat a l'issue #2522 | ~5 min | — |
| 28/09 | — | **GoatCounter**: `/stats/` usa el total oficial de `/stats/total` (159 → 166 en viu). Documentat que l'API no exposa usuaris únics | ~20 min | `16bdec539` |
| 28/09 | — | Qui som (història): enllaços a Eva Orti, Elena Bulet i Humberto Rivas, Joan «Linux» a Nou Barris9, Mónica Rosselló treta de la taula | ~20 min | `b9cd90bd1`, `2a44e715b` |
| 28/09 | T-16 | Comentaris a les entrades amb moderació prèvia (mòdul `formularis`: avís a info@, revisió signada, publicació via l'API de GitHub) + pàgina de revisió amb l'aspecte del 9bi + paràgraf a `/privacitat/`. Desplegat al servidor i provat en real: formulari → correu → «Descarta» OK. **«Publica» pendent de provar amb el primer comentari real** | ~1 h | `d4b7c6a45`, `f4cb6d8c1` |
| 28/09 | T-25 | 399 títols en majúscules normalitzats: l'usuari els va triar un per un en una pàgina de revisió (382 propostes, 17 de propis). Només el camp `title`; les 8.708 pàgines HTML tenen les mateixes URL abans i després | ~35 min | `969076cc4` |
| 28/09 | T-17 | Botons discrets per compartir cada entrada (WhatsApp, Telegram, Facebook, correu, copia, menú del sistema al mòbil) + correcció del botó «Copia» del concurs | ~24 min | `7e5406ec6` |
| 28/09 | — | Enllaços RSS del web al feed de les entrades (`/posts/index.xml`) | ~5 min | `0cbbed841` |
| 28/09 | T-13 | Autopublicació al canal de Telegram @NouBarrisImatge: script al servidor, feed de `/posts/`, arxiu (3.008 entrades) marcat com a publicat, cron cada 30 min, prova real OK. Docs a `modules/telegram/README.txt` | ~33 min | `33d5a437d` + docs |
| 27/09 | — | `/mes-visitats/` amb el top 10 real: l'script cridava un endpoint de GoatCounter que no existeix (400) i es publicaven dades velles | ~10 min | `428593971` |
| 27/09 | — | Pàgines de gràcies dels formularis amb el disseny del web (`/contacte/gracies/`, `/incorpora-te/gracies/`) i redirecció 303 des del servidor, desplegada | ~15 min | `b1e399dd8` |
| 27/09 | T-05 | Cartell de `/concurs/votacio/` amb el text propi del 36è concurs (fora la còpia de «demostració Taro») | ~5 min | `e6346bcef` |
| 27/09 | T-04 | Avís de calendari `.ics` per a la caducitat del certificat | ~5 min | `e6346bcef` |
| 27/09 | T-03 | Consentiment RGPD al servidor (codi + proves, 9bi i Taro; proves de 9bi reparades). **Desplegat 19:20**: POST sense casella → 400 en viu | ~15 min | `e6346bcef` |
| 27/09 | — | Registre de tasques fora del `CLAUDE.md` (aquest fitxer) | ~10 min | `e6346bcef` |
| 27/09 | — | Data d'activació de la votació (01/12–15/12) i verificació del QR | 7 min | `c244a17bd` |
| 27/09 | — | Documentació, registre d'hores i sincronització | 12 min | `42c8f6c84` |
| 27/09 | — | Desplegament de la votació al servidor (BBDD buida, `/admin/obres` 200) | 8 min | `42c8f6c84` |
| 27/09 | — | Proveïdor únic: LinuxBCN a tota la documentació pública | 7 min | `42c8f6c84` |
| 27/09 | — | Protecció TLS als quatre `.htaccess` (sense bucles de 301) | 8 min | `42c8f6c84` |
| 27/09 | — | Quatre bugs reals corregits + bateria de proves | 2 h 38 min | `42c8f6c84` |
| 27/09 | — | Manual del paquet distribuïble Taro | 18 min | `42c8f6c84` |
| 27/09 | — | Llicència AGPL, llicències de tercers i avisos SPDX | 26 min | `42c8f6c84` |
| 27/09 | — | Cerca: límit de 100 resultats, tolerància 0.3 i data a cada resultat | — | `bf7f1ba12` |
| 27/09 | — | Qui som: pestanya «als mitjans», enllaç directe a cada pestanya | — | `7b592a2f5`, `c8360f4b5` |
| 27/09 | — | SEO: JSON-LD vàlid i metadades socials | — | `359d3f717` |
| 25/09 | — | Loop de tasques: seguretat i SEO | en curs (no tancat) | — |
| 25/09 | — | Pestanyes de la guia en dues files | no tancat | — |
| 25/09 | — | Avís flotant del 36è concurs | no tancat | — |
| 25/09 | — | Per què l'aplicació es diu Taro (crèdits) | 15 min | — |
| 25/09 | — | Lateral nativa del Sveltia + àlbums enllaçats al login | 20 min | — |
| 25/09 | — | Rail propi del CMS | 25 min | — |
| 25/09 | — | Pàgines fixes al CMS + peu reduït | 35 min | — |
| 25/09 | — | Miniatures al backend del CMS | 35 min | `a04d62d56` |

### Totals per dia

Els dies anteriors al 25/09 només tenen el total al registre diari (el detall hi és per blocs).

| Data | Temps | Registre |
|---|---|---|
| 02/01 | ~26 min (selector Sí/No ~10 min, rebase i desplegament ~8 min, documentació i sincronització ~8 min) | [2027-01-02.md](2027-01-02.md) |
| 19/12 | ~1 h 10 min (guanyadors a l'històric i avís flotant ~35 min; guanyadors per defecte, pestanya 2027 i pendents ~40 min) | [2026-12-19.md](2026-12-19.md) |
| 01/12 | ~20 min (calendari dels premis i tancament de T-01 ~15 min, obertura de la votació per a la prova ~5 min) | [2026-12-01.md](2026-12-01.md) |
| 30/11 | ~2 h 15 min (diagnòstic de la votació ~25 min, full per a en Ru ~20 min, cartell QR en PDF ~25 min, protocol del muntatge ~10 min, numeració 1–100 i obertura ~20 min, fita de l'1/12 en gris ~15 min, vot del públic en present ~10 min, tancament i documentació final ~15 min) | [2026-11-30.md](2026-11-30.md) |
| 15/11 | ~5 h 30 min (alta d'editor ~1 h, diagnòstic del token ~40 min, guia ~40 min, filtre per autor ~1 h 30 min, audit de portades ~15 min, miniatures automàtiques ~50 min, RustDesk i neteja ~25 min) | [2026-11-15.md](2026-11-15.md) |
| 26/10 | ~1 h 15 min (tancament ~15 min + recompte automàtic de posts ~1 h) | [2026-10-26.md](2026-10-26.md) |
| 25/10 | ~1 h 50 min (sessió de matí, ~09:50–11:40, estimat) | [2026-10-25.md](2026-10-25.md) |
| 30/09 | ~1 h 12 min (sessió de matí, ~09:28–10:40) | [2026-09-30.md](2026-09-30.md) |
| 28/09 | ~3 h 05 min (sessió al núvol, 08:35–11:40, inici estimat) | [2026-09-28.md](2026-09-28.md) |
| 27/09 | ~5 h 41 min (sessió 2 ~4 h 55 min + sessió 3 46 min) | [2026-09-27.md](2026-09-27.md) |
| 25/09 | ≥ 2 h 10 min (3 tasques sense tancar) | [2026-09-25.md](2026-09-25.md) |
| 22/09 | ~5 h (amb pauses) | [2026-09-22.md](2026-09-22.md) |
| 20/09 | ~1 h 17 min | [2026-09-20.md](2026-09-20.md) |
| 19/09 | ~1 h 45 min | [2026-09-19.md](2026-09-19.md) |
| 18/09 | 1 h 09 min (el registre té més sessions sense total) | [2026-09-18.md](2026-09-18.md) |
| 17/09 | 1 h 58 min | [2026-09-17.md](2026-09-17.md) |
