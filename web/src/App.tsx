import * as React from "react"
import { GALLERY_ITEMS, PALETTES, type GalleryItem, type PaletteName } from "./data/projectData"
import { useReducedMotion } from "./components/BubbleCanvas"
import { PosterHeader, PosterHero } from "./components/PosterHero"
import { DemoTheater } from "./components/DemoTheater"

const EngineeringDeepDive = React.lazy(() =>
  import("./components/EngineeringDeepDive").then((m) => ({ default: m.EngineeringDeepDive })),
)
const MissionHardwareGallery = React.lazy(() =>
  import("./components/MissionHardwareGallery").then((m) => ({ default: m.MissionHardwareGallery })),
)
const TelemetryAndSpecs = React.lazy(() =>
  import("./components/TelemetryAndSpecs").then((m) => ({ default: m.TelemetryAndSpecs })),
)
const DeployAndFooter = React.lazy(() =>
  import("./components/DeployAndFooter").then((m) => ({ default: m.DeployAndFooter })),
)

function LazySection({
  anchorId,
  minHeight,
  forceMount,
  children,
}: {
  anchorId: string
  minHeight: number
  forceMount?: boolean
  children: React.ReactNode
}) {
  const ref = React.useRef<HTMLDivElement | null>(null)
  const [mounted, setMounted] = React.useState(Boolean(forceMount))

  React.useEffect(() => {
    if (forceMount && !mounted) {
      setMounted(true)
    }
  }, [forceMount, mounted])

  React.useEffect(() => {
    if (mounted) return
    const checkHash = () => {
      if (window.location.hash === `#${anchorId}`) {
        setMounted(true)
      }
    }
    checkHash()
    window.addEventListener("hashchange", checkHash)

    const el = ref.current
    let io: IntersectionObserver | null = null
    if (el && typeof IntersectionObserver === "function") {
      io = new IntersectionObserver(
        (entries) => {
          if (entries.some((entry) => entry.isIntersecting)) {
            setMounted(true)
            io?.disconnect()
          }
        },
        { rootMargin: "550px 0px" },
      )
      io.observe(el)
    } else {
      setMounted(true)
    }

    return () => {
      window.removeEventListener("hashchange", checkHash)
      io?.disconnect()
    }
  }, [anchorId, mounted])

  if (mounted) {
    return <React.Suspense fallback={<div id={anchorId} style={{ minHeight }} />}>{children}</React.Suspense>
  }

  return <div ref={ref} id={anchorId} className="aa-sec" style={{ minHeight }} aria-hidden="true" />
}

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

          <LazySection anchorId="architecture" minHeight={900}>
            <EngineeringDeepDive />
          </LazySection>

          <LazySection anchorId="gallery" minHeight={1200} forceMount={lightboxItem !== null}>
            <MissionHardwareGallery
              externalLightboxItem={lightboxItem}
              onClearExternal={() => setLightboxItem(null)}
            />
          </LazySection>

          <LazySection anchorId="telemetry" minHeight={1100}>
            <TelemetryAndSpecs />
          </LazySection>

          <LazySection anchorId="deploy" minHeight={720}>
            <DeployAndFooter pal={pal} reduced={reduced} />
          </LazySection>
        </main>
      </div>
    </div>
  )
}
