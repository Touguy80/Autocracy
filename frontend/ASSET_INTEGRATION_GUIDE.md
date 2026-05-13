# Asset Integration Guide

## Frontend Structure Ready for Assets

Your React frontend is now fully scaffolded with:
- **LobbyPage.tsx** - Game creation/joining interface
- **GamePage.tsx** - Main game board display
- **App.tsx** - Router and Socket.io setup
- **CSS files** - Base styling with theming via CSS variables

## Asset Directory Structure

Create this folder structure in your project:

```
frontend/
├── src/
│   ├── assets/
│   │   ├── cards/
│   │   │   ├── influence/
│   │   │   │   ├── industrie.png
│   │   │   │   ├── media.png
│   │   │   │   ├── justice.png
│   │   │   │   ├── armee.png
│   │   │   │   └── politique.png
│   │   │   └── coup-bas/
│   │   │       ├── nationalisation.png
│   │   │       ├── revolte.png
│   │   │       ├── espionnage.png
│   │   │       ├── chantage.png
│   │   │       ├── opinion-publique.png
│   │   │       ├── fake-news.png
│   │   │       ├── detournement.png
│   │   │       ├── droits-douane.png
│   │   │       ├── blocus.png
│   │   │       ├── corruption.png
│   │   │       ├── repression.png
│   │   │       └── destitution.png
│   │   ├── mentors/
│   │   │   ├── gigi-bing.png
│   │   │   ├── melon-lust.png
│   │   │   ├── casimir-spoutnik.png
│   │   │   ├── ronald-dumb.png
│   │   │   ├── jim-kong-un.png
│   │   │   ├── borgia-muloni.png
│   │   │   ├── maryse-le-ben.png
│   │   │   ├── momo-ben-salami.png
│   │   │   ├── bashir-al-hassid.png
│   │   │   ├── rest-herdogun.png
│   │   │   ├── xavier-mayday.png
│   │   │   └── aliocha-kalachenko.png
│   │   ├── ui/
│   │   │   ├── dice.png
│   │   │   ├── background.png
│   │   │   ├── logo.png
│   │   │   └── icons/
│   │   │       ├── game-icon.svg
│   │   │       ├── player-icon.svg
│   │   │       ├── trade-icon.svg
│   │   │       └── turn-icon.svg
│   │   └── boards/
│   │       └── game-board.png
```

## How to Provide Assets

You can provide them in any of these ways:

### Option 1: Figma Design File (Recommended)
- Share a Figma link with:
  - LobbyPage mockup
  - GamePage mockup
  - Component assets (buttons, cards, player cards, mentors)
  - Color scheme and typography
- I'll extract assets and implement the designs

### Option 2: Design Files + Asset Images
- Provide mockup images/PDFs showing desired layout
- Provide individual asset images (PNG/SVG)
- I'll integrate them into the React components

### Option 3: Assets Only
- Provide card images, logos, mentor images, etc.
- I'll style the existing React components to match your design

## Integration Points in Current Code

### LobbyPage.tsx
- Logo/title image can replace the `<h1>` text
- Background image in `.lobby-page` CSS
- Card/button styling customizable via CSS variables

### GamePage.tsx
- Player card images (mentors) at line 112: `{player.mentor}`
- Influence card icons in `.influence-item` (lines 119-124)
- Dice/roll animation can replace button text
- Game board background in `.game-page` CSS
- Player card backgrounds can use card images

## CSS Variables for Easy Theming

All colors use CSS variables in `frontend/src/index.css`:

```css
--color-primary: #667eea;          /* Primary UI color */
--color-secondary: #764ba2;        /* Secondary UI color */
--color-bg-light: #f9f9f9;        /* Light backgrounds */
--color-text-dark: #333;          /* Dark text */
/* ... more variables */
```

You can override these in LobbyPage.css or GamePage.css, or I can create a custom theme file.

## Next Steps

1. **Provide your designs** via Figma link OR design mockups
2. **Provide asset images** (cards, mentors, logos, backgrounds)
3. I'll update the CSS and integrate images into components
4. We'll customize colors, fonts, and layout to match your vision

## Image Optimization Tips

When providing images, use:
- **PNG** for graphics with transparency (cards, icons)
- **SVG** for scalable icons (UI elements)
- **WebP** for background images (better compression)
- Recommended sizes:
  - Card images: 200x300px or 400x600px
  - Mentor portraits: 100x100px to 200x200px
  - Logos: 200x200px or SVG
  - Background: 1920x1080px or higher

## Responsive Design

The frontend is fully responsive and works on:
- Desktop (1024px+)
- Tablet (768-1024px)
- Mobile (320-768px)

CSS is already set up for all breakpoints. Images will scale appropriately.
