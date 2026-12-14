import * as React from "react"
import { GALLERY_ITEMS, PALETTES, type GalleryItem, type PaletteName } from "./data/projectData"
import { useReducedMotion } from "./components/BubbleCanvas"
import { PosterHeader, PosterHero } from "./components/PosterHero"
import { DemoTheater } from "./components/DemoTheater"
import { EngineeringDeepDive } from "./components/EngineeringDeepDive"
import { MissionHardwareGallery } from "./components/MissionHardwareGallery"
import { TelemetryAndSpecs } from "./components/TelemetryAndSpecs"
import { DeployAndFooter } from "./components/DeployAndFooter"

export default function App() {
  const [paletteId, setPaletteId] = React.useState<PaletteName>("cobalt")
  const [theme, setTheme] = React.useState<"light" | "dark">("dark")
  const [lightboxItem, setLightboxItem] = React.useState<GalleryItem | null>(null)
  const reduced = useReducedMotion()

  const pal = PALETTES[paletteId]
  const rootStyle = React.useMemo(
    () =>
      ({
        "--aa-accent": pal.accent,
        "--aa-frame": pal.frame,
      }) as React.CSSProperties,
    [pal],
  )

  return (
    <div className="aa-root" data-theme={theme} style={rootStyle}>
      <div className="aa-shell">
        <PosterHeader
          palette={paletteId}
          onSelectPalette={setPaletteId}
          theme={theme}
          onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
          reduced={reduced}
        />

        <main>
          <PosterHero
            pal={pal}
            reduced={reduced}
            onOpenHeroPhoto={() => setLightboxItem(GALLERY_ITEMS.find((i) => i.code === "#06") ?? GALLERY_ITEMS[0])}
          />
          <DemoTheater />
          <EngineeringDeepDive />
          <MissionHardwareGallery
            externalLightboxItem={lightboxItem}
            onClearExternal={() => setLightboxItem(null)}
          />
          <TelemetryAndSpecs />
          <DeployAndFooter pal={pal} reduced={reduced} />
        </main>
      </div>
    </div>
  )
}
