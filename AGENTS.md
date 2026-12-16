# Peter Vroon Standaard Richtlijnen & Architectuur voor Nieuwe Apps
# ====================================================================
# Dit document is altijd actief voor alle projecten en nieuw te bouwen apps.

## 1. GitHub Pages CI/CD Standaard: 2-Stage Deployment Workflow
Elke applicatie die voor Peter Vroon wordt gebouwd, MOET ALTIJD direct worden uitgerust met een werkende GitHub Actions deployment workflow in `.github/workflows/deploy.yml`.

### Verplichte 2-Stage Workflow Structuur:
Gebruik NOOIT alle stappen in één enkele job. GitHub vereist dat de artifact-upload en de publicatie gesplitst zijn:
```yaml
name: Deploy naar GitHub Pages

on:
  push:
    branches: ["main", "master"]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: 📥 Repository ophalen
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: ⚙️ Python instellen
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: 🔨 Bouw release & update version.json
        run: |
          python3 build.py --ci --sha "${{ github.sha }}" --build "${{ github.run_number }}"

      - name: 🌐 GitHub Pages configureren
        uses: actions/configure-pages@v5

      - name: 📦 Upload site artefact
        uses: actions/upload-pages-artifact@v3
        with:
          path: '.'

  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    needs: build
    steps:
      - name: 🚀 Publiceren naar GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

## 2. Release & Integriteit Standaard (`build.py` & `version.json`)
Elk project bevat standaard een `build.py` compiler en een `version.json` metadata-bestand:
- `build.py` valideert of alle vereiste bestanden (zoals `index.html`, `app.js`, `style.css`, documentatie) bestaan en niet leeg zijn.
- `version.json` houdt versienummer (`version`), buildnummer (`build`), git commit hash (`git_hash`), tijdstempel (`timestamp`) en feature changelog (`features`) actueel.
- De Help/Info-modal in de app toont altijd de actuele versie en build met een `✓ Altijd Actueel` badge.

## 3. Alleen Online via GitHub Standaard
- **Nooit lokaal achterblijven:** Alle aanpassingen worden direct vastgelegd in Git en gepusht naar `origin main` op GitHub (`https://github.com/petervroon-tech/<repo>`).
- **Direct Live:** GitHub Actions bouwt en publiceert de update automatisch naar GitHub Pages (`https://petervroon-tech.github.io/<repo>/`).
- **Verificatie:** Na een push wordt altijd geverifieerd dat de GitHub Actions workflow met `conclusion: success` is afgerond.

## 4. UI & Design Standaard: "Smooth, Donker & Nooit Lomp of Wit Vierkant"
- **Geen grote witte of vierkante blokken:** Gebruik nooit standaard witte vierkante tooltips, popups of lompe kaders.
- **Altijd "smooth" en afgerond:**
  - Badges, labels en knoppen hebben altijd afgeronde pil-vormen (`border-radius: 999px` of afgeronde hoeken `12px - 16px`).
  - Donkere glas-esthetiek (glassmorphism met `rgba(9, 14, 26, 0.88)` tot `0.94`, `backdrop-filter: blur(16px)`, subtiele neon borders `rgba(0, 242, 254, 0.35)`).

## 5. Mobile-First & Tablet Randvoorwaarden (KISS: Single-Focus Intent)
- **Single-focus intent:** Eén duidelijke primaire focus per view. Geen overvolle schermen met tientallen gelijktijdige controles op mobiel.
- **Voorkant Eerst:** De app start bij het openen altijd direct met het overzicht (de primaire ervaring). De gebruiker ziet nooit direct een technische achterkant of een leeg scherm.
- **Tactiele Tap Respons:** Knoppen en interactieve kaarten reageren direct op touch met `touch-action: manipulation`, `-webkit-tap-highlight-color: transparent` en `active: scale(0.96)`.
- **Safe-Area Insets:** Zwevende balken en bodem-panelen houden rekening met de iPhone/Android home indicator (`env(safe-area-inset-bottom)` en `env(safe-area-inset-top)`).
- **Vloeiende Touch Scroll:** Containers scrollen natuurlijk via `-webkit-overflow-scrolling: touch; overscroll-behavior: contain`.

## 6. Audio Standaard: 100% Echte Stemmen, 0% Computerstemmen & Geen Bandjes
- **Geen computerstemmen:** Gebruik NOOIT synthetische computerstemmen (geen Web Speech API / SpeechSynthesis).
- **Geen voorgeprogrammeerde bandjes:** Nooit statische audiofragmenten of repetitieve mp3/ogg-lussen afspelen.
- **Uitsluitend realtime live audio van het moment:** Alle audiostreaming verbindt direct met actuele live streams met `?nocache=${Date.now()}` parameter zodat de gebruiker uitsluitend hoort wat er op dít exacte moment live wordt uitgezonden.
- **CORS-veilige audio:** Direct streamen via `HTMLAudioElement` en vermijd CORS-blokkades in de Web Audio API.

## 7. Workspace Zichtbaarheid & Symlinks
Nieuwe projecten worden aangemaakt in `/Users/petervroon/.gemini/antigravity/scratch/<app>` en direct voorzien van een symlink in `/Users/petervroon/<app>`. Daarnaast wordt de app geregistreerd in het projectenoverzicht zodat de gebruiker altijd direct weet waar het project staat.

## 8. Volledigheid & Einde-tot-Einde Kwaliteit (Harde Randvoorwaarde)
Het is een **harde randvoorwaarde** dat elk project en elke wijziging **altijd in één keer volledig** wordt uitgevoerd — nooit per beetje of halfslachtig:
- **Altijd volledige data, nooit een deelverzameling:** Gebruik nooit een handmatige of beperkte lijst (zoals slechts een paar haltes of voorbeelddata) wanneer het volledige officiële register beschikbaar is. Haal altijd 100% van de relevante data op (zoals alle haltes/lijnen/ritten).
- **Alle randgevallen en richtingen meenemen:** Werk elke functie einde-tot-einde uit inclusief beide rijrichtingen, overgangen (zoals lijnwissels), fout-/vervallen-statussen en directe GPS-koppeling.
- **Eerst volledig testen, dan pas opleveren:** Verifieer tegen echte live data en controleer de volledige gebruikersflow voordat een taak als afgerond wordt gemeld.
