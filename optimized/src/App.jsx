import React, { Suspense, lazy, useState } from 'react';

const TastingPlanner = lazy(() => import('./components/TastingPlanner.jsx'));

const GALLERY_ITEMS = [
  {
    src: '/images/gallery-pourover-800w.webp',
    srcSet: '/images/gallery-pourover-480w.webp 480w, /images/gallery-pourover-800w.webp 800w',
    alt: 'Ceramic pour-over dripper brewing single-origin coffee into a glass carafe on a wooden table',
    title: 'Single-Origin Pour-Over',
    caption: 'Dialed in daily at 93°C with filtered Pacific Northwest water.',
  },
  {
    src: '/images/gallery-beans-800w.webp',
    srcSet: '/images/gallery-beans-480w.webp 480w, /images/gallery-beans-800w.webp 800w',
    alt: 'Freshly roasted whole coffee beans scattered across a warm dark surface',
    title: 'Small-Batch Roastery',
    caption: 'Roasted every Tuesday and Thursday in 15 kg drum batches.',
  },
  {
    src: '/images/gallery-interior-800w.webp',
    srcSet: '/images/gallery-interior-480w.webp 480w, /images/gallery-interior-800w.webp 800w',
    alt: 'Sunlit coffee bar interior with tall windows, pendant lamps, oak counter, and stools',
    title: 'Warm Neighborhood Bar',
    caption: 'Sunlit oak tables, quiet corners, and power outlets at every bench.',
  },
];

export default function App() {
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (event) => {
    event.preventDefault();
    setSubmitted(true);
  };

  return (
    <div className="page-shell">
      <a className="skip-link" href="#main-content">Skip to main content</a>

      <header className="topbar">
        <div className="container nav-inner">
          <a href="#top" className="brand">Cedar &amp; Steam</a>
          <nav className="nav-links" aria-label="Primary navigation">
            <a href="#menu">Menu</a>
            <a href="#space">Space</a>
            <a href="#reserve">Reserve</a>
          </nav>
        </div>
      </header>

      <main id="main-content" className="content-area">
        <section id="top" className="hero-section" aria-labelledby="hero-heading">
          <div className="container hero-grid">
            <div className="hero-copy">
              <p className="eyebrow">Sample Local Business Landing Page</p>
              <h1 id="hero-heading">Small-batch coffee roasted for slow mornings.</h1>
              <p className="hero-subtitle">
                Cedar &amp; Steam is a fictional neighborhood roastery built for this before/after
                performance and accessibility audit case study.
              </p>
              <div className="hero-actions">
                <a href="#reserve" className="primary-btn">Book a Tasting</a>
                <a href="#menu" className="secondary-btn">Explore Flight</a>
              </div>
            </div>
            <div className="hero-media">
              <img
                src="/images/hero-roastery-1200w.webp"
                srcSet="/images/hero-roastery-640w.webp 640w, /images/hero-roastery-1200w.webp 1200w"
                sizes="(max-width: 820px) 92vw, 540px"
                width={1200}
                height={750}
                loading="eager"
                fetchPriority="high"
                decoding="sync"
                alt="Steaming ceramic latte cup with latte art resting on a warm wooden cafe counter"
              />
            </div>
          </div>
        </section>

        <section id="space" className="section gallery-section" aria-labelledby="space-heading">
          <div className="container">
            <div className="section-head">
              <p className="eyebrow">Inside the Bar</p>
              <h2 id="space-heading">Crafted from green bean to ceramic cup</h2>
              <p className="muted-copy">Three moments from our weekly roasting and brewing routine.</p>
            </div>
            <div className="gallery-grid">
              {GALLERY_ITEMS.map((item) => (
                <article key={item.title} className="gallery-card">
                  <img
                    src={item.src}
                    srcSet={item.srcSet}
                    sizes="(max-width: 820px) 92vw, 352px"
                    width={800}
                    height={533}
                    loading="lazy"
                    decoding="async"
                    alt={item.alt}
                  />
                  <div className="gallery-body">
                    <h3>{item.title}</h3>
                    <p className="muted-copy">{item.caption}</p>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        <Suspense
          fallback={
            <section id="menu" className="section planner-section" aria-live="polite">
              <div className="container">
                <p className="muted-copy">Loading interactive tasting flight planner…</p>
              </div>
            </section>
          }
        >
          <TastingPlanner />
        </Suspense>

        <section id="reserve" className="section reserve-section" aria-labelledby="reserve-heading">
          <div className="container reserve-grid">
            <div>
              <p className="eyebrow">Friday Cupping Table</p>
              <h2 id="reserve-heading">Reserve a seat at the tasting bar</h2>
              <p className="muted-copy">
                Open every Friday at 10:00 AM for a guided 45-minute seasonal cupping. This form is a
                front-end demo and does not transmit data.
              </p>
            </div>

            <form className="reserve-form" onSubmit={handleSubmit}>
              <div className="field-group">
                <label htmlFor="guest-name">Full name</label>
                <input
                  id="guest-name"
                  type="text"
                  name="name"
                  autoComplete="name"
                  placeholder="Alex Rivera"
                  required
                />
              </div>
              <div className="field-group">
                <label htmlFor="guest-email">Email address</label>
                <input
                  id="guest-email"
                  type="email"
                  name="email"
                  autoComplete="email"
                  placeholder="alex@example.com"
                  required
                />
              </div>
              <div className="field-group">
                <label htmlFor="guest-count">Number of guests</label>
                <input
                  id="guest-count"
                  type="number"
                  name="guests"
                  min="1"
                  max="8"
                  defaultValue="2"
                  required
                />
              </div>
              <button type="submit" className="primary-btn submit-btn">Request Seat</button>
              {submitted && (
                <p className="form-note" role="status" aria-live="polite">
                  Thanks! Demo request recorded locally (no data sent).
                </p>
              )}
            </form>
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <div className="container footer-inner">
          <div>
            <strong>Cedar &amp; Steam Roasters</strong>
            <p className="footer-copy">412 Alder Street · Tue–Sun, 7:00 AM – 4:00 PM (Sample Demo)</p>
          </div>
          <div className="footer-links">
            <a href="#top">Back to top</a>
            <a href="#menu">Menu</a>
            <a href="#reserve">Reserve</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
