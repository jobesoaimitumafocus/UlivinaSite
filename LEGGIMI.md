# Sito di Ulivina

Preparato il 21/12/2026. Sito statico (solo HTML, CSS e un po' di JavaScript), trilingue IT / ES / EN.

- `docs/` è il sito completo, quello che GitHub Pages pubblica. **Non modificarlo a mano**: viene ricreato ogni volta.
- `generatore/` contiene testi, foto, schermate e impostazioni. Le modifiche si fanno qui.

## Come aggiornare

Dopo ogni modifica, dal Terminale nella cartella `generatore`: `python3 genera.py`
(serve Pillow: `pip3 install pillow`). Poi si salva e si invia su GitHub (commit + push).

| Cosa | Dove |
|---|---|
| Una frase del sito | `generatore/testi.py` |
| Privacy e termini | `generatore/legale.py` |
| Dominio, email, ID App Store, nome legale | `generatore/impostazioni.py` |
| Schermate dell'app | `generatore/schermate/it|es|en/*.png` (1206 × 2622, dati inventati) |
| Colori e impaginazione | `generatore/fissi/assets/css/site.css` (poi alzare `CSS_V` in `genera.py`) |

Le schermate si rifanno dal simulatore con la versione Debug dell'app e gli argomenti
`-uitest-reset -demo -AppleLanguages (es) -AppleLocale es_MX` più `-startTab health|shopping|agenda|home`
oppure `-showTree YES -treePoints 250`.

## Indirizzi

`/it/`, `/es/`, `/en/` · supporto `/it/supporto/`, `/es/soporte/`, `/en/support/` ·
privacy `/it/privacy/`, `/es/privacidad/`, `/en/privacy/` · termini `/it/termini/`, `/es/terminos/`, `/en/terms/`.
`ulivina.com` apre la lingua del browser (italiano, spagnolo o inglese; per le altre lingue inglese) e ricorda la scelta.

Per App Store Connect: **URL privacy** `https://ulivina.com/it/privacy/` (o la lingua della scheda),
**URL supporto** `https://ulivina.com/it/supporto/`, **URL marketing** `https://ulivina.com/`.

## Il giorno del lancio

In `impostazioni.py` scrivere il numero dell'app in `APP_ID` e lanciare `genera.py`: i pulsanti «Avvisami»
diventano «Scarica su App Store» e su iPhone compare la barra di Safari «Apri in App Store».
Prima del lancio: scrivere in `TITOLARE` il nome legale di chi pubblica e far rileggere privacy e termini.

## Pubblicazione (GitHub Pages + dominio su Hostinger)

1. GitHub › repository › Settings › Pages › Source: «Deploy from a branch», ramo `main`, cartella `/docs`.
2. Custom domain: `ulivina.com` › Save. Dopo che il DNS funziona: spuntare **Enforce HTTPS**.
3. Hostinger › Domini › ulivina.com › DNS: togliere i record A/CNAME di parcheggio di Hostinger per `@` e `www`, poi aggiungere:

```
A      @     185.199.108.153
A      @     185.199.109.153
A      @     185.199.110.153
A      @     185.199.111.153
CNAME  www   jobesoaimitumafocus.github.io
```

4. Email: Hostinger › Email › ulivina.com › crea `support@ulivina.com` (Hostinger aggiunge da solo i record MX, SPF e DKIM;
   aggiungere anche DMARC: TXT `_dmarc` = `v=DMARC1; p=quarantine; rua=mailto:support@ulivina.com`).
   **Non toccare i record MX/TXT quando si aggiungono quelli di GitHub.**

Anteprima sul Mac: nella cartella `docs`, `python3 -m http.server 8000`, poi `http://localhost:8000`.
