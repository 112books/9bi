---
title: "Com crear un compte d'editor"
description: "Com obtenir accés per publicar al web de 9 Barris Imatge"
robotsNoIndex: true
hiddenInRss: true
sitemap:
  disable: true
url: "/guia/crear-compte/"
---

{{< guia-tabs >}}

Per poder publicar al web, tots els editors entren al **Gestor de continguts** amb el seu **token personal de GitHub**. Això garanteix que només les persones convidades poden publicar i que cada article queda identificat amb el seu autor.

## Si ets administrador/a del web

1. A **GitHub**, entra al repositori del web (`112books/9bi`).
2. Ves a **Settings → Collaborators → Add people**.
3. Escriu el nom d'usuari de GitHub de la persona editora i concedeix-li accés de **Write** (pot crear i editar articles).
4. La persona rebrà una invitació per correu i haurà d'**acceptar-la** (des de GitHub, secció **Notifications**, o des del correu).

## Si ets editor/a (primer cop)

1. Crea un compte a **GitHub** (https://github.com/signup) i tria **un nom d'usuari senzill**, p. ex. `jpbarris` (el teu usuari apareix com a autor del web).
2. Accepta la **invitació de col·laborador** que rebràs (al correu de GitHub o a la secció **Notifications** de github.com).
3. Genera el teu **token personal**: GitHub → Settings → Developer settings → **Personal access tokens → Tokens (classic)** → Generate new token, amb l'àmbit **`repo`** marcat. Copia'l (només es mostra un cop).
4. Entra al gestor: **https://9barrisimatge.org/admin/**
5. Fes **login amb el token**: botó **"Sign In with Token"** i enganxa el token que acabes de copiar.
6. Ja pots començar a escriure articles. Continua a [Com publicar un article](/guia/publicar-article.html).

Notes de seguretat:
- El token equival a accés d'escriptura al repositori: **no el comparteixis** amb ningú i no el publictis.
- Si creus que algú té el teu token, revoca'l i genera'n un de nou (mateix lloc: Settings → Developer settings).

Si no tens cap compte de GitHub i no saps com crear-lo, demana ajuda a l'administració del col·lectiu.
{.guide-note}

## Si necessites ajuda per començar: connexió remota

Si és el teu primer cop i vols que algú del col·lectiu t'acompanyi (veure la teva pantalla i, si cal, fer els primers clics), fem servir **RustDesk**, un programa lliure de control remot. Instal·la'l abans de la sessió: així no perdem temps.

Descarrega'l sempre de la pàgina oficial: **https://rustdesk.com/download**. Tria el paquet segons el sistema i l'arquitectura (els Mac amb xip d'Apple necessiten el paquet **aarch64**; els PC normals, **x86_64**).

### Windows

1. Baixa el fitxer **`.exe`** i obre'l (també hi ha una versió **portable**, que funciona sense instal·lar res).
2. Si en obrir-lo surt l'avís del Windows SmartScreen, fes clic a **Més informació → Executa igualment**.
3. Segueix l'assistent d'instal·lació i, si et demana permís d'administrador, accepta'l.

### macOS

1. Baixa el fitxer **`.dmg`** i obre'l.
2. Arrossega **RustDesk** a la carpeta **Aplicacions**.
3. Obre'l. Si macOS diu que no es pot executar, ves a **Ajustos del Sistema → Privadesa i seguretat** i fes clic a **«Obre igualment»**.
4. Perquè et puguem veure la pantalla, concedeix-li **Gravació de pantalla** a **Ajustos del Sistema → Privadesa i seguretat**; perquè et puguem clicar, afegeix-hi també **Accessibilitat**. Tanca i torna a obrir RustDesk després de donar els permisos.

### Linux

1. Baixa el paquet de la teva distribució:
   - **Debian, Ubuntu, Linux Mint…** → `.deb`
   - **Fedora, openSUSE…** → `.rpm`
   - **Qualsevol distribució** → `.AppImage`, que no s'instal·la
2. Instal·la'l:
   - `.deb`: doble clic, o al terminal `sudo apt install ./rustdesk-*.deb`
   - `.rpm`: doble clic, o `sudo dnf install ./rustdesk-*.rpm`
   - `.AppImage`: fes-lo executable (botó dret → Propietats → Permet executar) i obre'l
3. Si tens Flatpak, també el trobaràs a Flathub: `flatpak install flathub com.rustdesk.RustDesk`

### Com fem la sessió

1. Obre RustDesk i passa'ns el teu **ID** (9 xifres) i la **contrasenya temporal**. Millor per correu, telèfon o el grup privat: no els publiquis en canals oberts.
2. Tu acceptes la connexió i veus a la pantalla tot el que fa qui t'ajuda.
3. En acabar, tanquem la sessió. La contrasenya és temporal: no activem mai l'accés desatès.

No gravem la pantalla ni enviem captures amb dades de tercers.
{.guide-note}
