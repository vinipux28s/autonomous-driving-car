import * as React from "react"
import { ChevronLeft, ChevronRight, X } from "lucide-react"
import { GALLERY_ITEMS, type GalleryCategory, type GalleryItem } from "../data/projectData"

const FILTERS: { id: GalleryCategory; label: string }[] = [
  { id: "all", label: "All Issues (12)" },
  { id: "missions", label: "IROC Missions (5)" },
  { id: "hardware", label: "v009 Hardware (4)" },
  { id: "cad", label: "CAD & Vision (3)" },
]

export function MissionHardwareGallery({
  externalLightboxItem,
  onClearExternal,
}: {
  externalLightboxItem: GalleryItem | null
  onClearExternal: () => void
}) {
  const [filter, setFilter] = React.useState<GalleryCategory>("all")
  const [activeIndex, setActiveIndex] = React.useState<number | null>(null)

  const items = React.useMemo(
    () => (filter === "all" ? GALLERY_ITEMS : GALLERY_ITEMS.filter((it) => it.category === filter)),
    [filter],
  )

  React.useEffect(() => {
    if (!externalLightboxItem) return
    const idx = GALLERY_ITEMS.findIndex((i) => i.src === externalLightboxItem.src)
    setFilter("all")
    setActiveIndex(idx >= 0 ? idx : 0)
  }, [externalLightboxItem])

  const closeModal = React.useCallback(() => {
    setActiveIndex(null)
    onClearExternal()
  }, [onClearExternal])

  React.useEffect(() => {
    if (activeIndex === null) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeModal()
      if (e.key === "ArrowRight") setActiveIndex((i) => (i === null ? null : (i + 1) % items.length))
      if (e.key === "ArrowLeft") setActiveIndex((i) => (i === null ? null : (i - 1 + items.length) % items.length))
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [activeIndex, items.length, closeModal])

  const modalItem = activeIndex !== null ? items[activeIndex] ?? null : null

  return (
    <section id="gallery" className="aa-sec aa-pad" style={{ borderTop: "1px solid var(--aa-line)" }}>
      <div className="aa-in">
        <div className="aa-meta aa-mono">
          <span>04 / ISSUE-NUMBERED ARCHIVE</span>
          <span>MISSIONS · HARDWARE · OPENSCAD v009</span>
          <span>CLICK ANY FRAME TO INSPECT</span>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-end", gap: 20 }}>
          <div>
            <h2 className="aa-h2">Built for the track.</h2>
            <p className="aa-lede">
              Every IROC obstacle mission paired with studio hardware angles of the practical-prototype-2
              chassis and validated printable geometry.
            </p>
          </div>

          <div className="aa-tabs" role="tablist" aria-label="Filter gallery items">
            {FILTERS.map((f) => (
              <button
                key={f.id}
                type="button"
                role="tab"
                aria-selected={filter === f.id}
                className="aa-tab"
                data-active={filter === f.id}
                onClick={() => {
                  setFilter(f.id)
                  setActiveIndex(null)
                }}
              >
                {f.label}
              </button>
            ))}
          </div>
        </div>

        <div className="aa-cards-grid">
          {items.map((item, idx) => (
            <article key={item.code} className="aa-card">
              <div className="aa-card-media-wrap">
                <button
                  type="button"
                  className="aa-card-media"
                  aria-label={`Inspect ${item.title}`}
                  onClick={() => setActiveIndex(idx)}
                >
                  <img
                    src={item.thumb}
                    width={item.width}
                    height={item.height}
                    alt={item.title}
                    className={item.contain ? "contain" : undefined}
                    loading="lazy"
                    decoding="async"
                  />
                </button>
                <span className="aa-card-num" aria-hidden="true">{item.code}</span>
              </div>

              <div className="aa-card-body">
                <div className="aa-card-head">
                  <span className="aa-label">{item.tag}</span>
                </div>
                <h3 className="aa-card-title">{item.title}</h3>
                <p className="aa-card-desc">{item.description}</p>
                <div className="aa-card-foot aa-mono">
                  <span>{item.metric}</span>
                  <button type="button" className="aa-label" onClick={() => setActiveIndex(idx)}>
                    Zoom →
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      </div>

      {modalItem && (
        <div className="aa-lightbox" role="dialog" aria-modal="true" aria-label={modalItem.title} onClick={closeModal}>
          <div className="aa-lightbox-inner" onClick={(e) => e.stopPropagation()}>
            <div className="aa-lightbox-bar">
              <div>
                <span className="aa-mono" style={{ color: "#93c5fd" }}>
                  {modalItem.code} · {modalItem.tag}
                </span>
                <div style={{ fontWeight: 800, fontSize: 18 }}>{modalItem.title}</div>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <button
                  type="button"
                  className="aa-icon-btn"
                  style={{ background: "rgba(255,255,255,0.12)", color: "#fff", borderColor: "rgba(255,255,255,0.25)" }}
                  onClick={() => setActiveIndex((i) => (i === null ? null : (i - 1 + items.length) % items.length))}
                  aria-label="Previous image"
                >
                  <ChevronLeft size={18} />
                </button>
                <button
                  type="button"
                  className="aa-icon-btn"
                  style={{ background: "rgba(255,255,255,0.12)", color: "#fff", borderColor: "rgba(255,255,255,0.25)" }}
                  onClick={() => setActiveIndex((i) => (i === null ? null : (i + 1) % items.length))}
                  aria-label="Next image"
                >
                  <ChevronRight size={18} />
                </button>
                <button
                  type="button"
                  className="aa-icon-btn"
                  style={{ background: "rgba(255,255,255,0.12)", color: "#fff", borderColor: "rgba(255,255,255,0.25)" }}
                  onClick={closeModal}
                  aria-label="Close lightbox"
                >
                  <X size={18} />
                </button>
              </div>
            </div>
            <img
              src={modalItem.src}
              width={modalItem.width}
              height={modalItem.height}
              alt={modalItem.title}
              decoding="async"
            />
            <div style={{ color: "#cbd5e1", fontSize: 13.5 }}>{modalItem.description}</div>
          </div>
        </div>
      )}
    </section>
  )
}
