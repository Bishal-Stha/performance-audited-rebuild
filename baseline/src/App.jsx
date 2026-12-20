import React, { useState } from 'react';
import TastingPlanner from './components/TastingPlanner.jsx';
import { initLegacyAnalytics } from './legacyAnalytics.js';

initLegacyAnalytics('cedar-steam-landing-baseline');

const GALLERY_ITEMS = [
  {
    src: '/images/gallery-pourover.png',
    title: 'Single-Origin Pour-Over',
    caption: 'Dialed in daily at 93°C with filtered Pacific Northwest water.',
  },
  {
    src: '/images/gallery-beans.png',
    title: 'Small-Batch Roastery',
    caption: 'Roasted every Tuesday and Thursday in 15 kg drum batches.',
  },
  {
    src: '/images/gallery-interior.png',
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
      <div className="topbar">
        <div className="container nav-inner">
          <a href="#top" className="brand">Cedar &amp; Steam</a>
          <div className="nav-links">
            <a href="#menu">Menu</a>
            <a href="#space">Space</a>
            <a href="#reserve">Reserve</a>
          </div>
        </div>
      </div>

      <div id="top" className="content-area">
        <div className="hero-section">
          <div className="container hero-grid">
            <div className="hero-copy">
              <div className="eyebrow">Sample Local Business Landing Page</div>
              <h1>Small-batch coffee roasted for slow mornings.</h1>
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
              <img src="/images/hero-roastery.png" alt="coffee" />
            </div>
          </div>
        </div>

        <div id="space" className="section gallery-section">
          <div className="container">
            <div className="section-head">
              <div className="eyebrow">Inside the Bar</div>
              <h2>Crafted from green bean to ceramic cup</h2>
              <p className="muted-copy">Three moments from our weekly roasting and brewing routine.</p>
            </div>
            <div className="gallery-grid">
              {GALLERY_ITEMS.map((item) => (
                <div key={item.title} className="gallery-card">
                  <img src={item.src} />
                  <div className="gallery-body">
                    <h3>{item.title}</h3>
                    <p className="muted-copy">{item.caption}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <TastingPlanner />

        <div id="reserve" className="section reserve-section">
          <div className="container reserve-grid">
            <div>
              <div className="eyebrow">Friday Cupping Table</div>
              <h2>Reserve a seat at the tasting bar</h2>
              <p className="muted-copy">
                Open every Friday at 10:00 AM for a guided 45-minute seasonal cupping. This form is a
                front-end demo and does not transmit data.
              </p>
            </div>

            <form className="reserve-form" onSubmit={handleSubmit}>
              <input type="text" name="name" placeholder="Full name" required />
              <input type="email" name="email" placeholder="Email address" required />
              <input type="number" name="guests" min="1" max="8" placeholder="Number of guests" defaultValue="2" required />
              <button type="submit" className="primary-btn submit-btn">Request Seat</button>
              {submitted && (
                <p className="form-note">Thanks! Demo request recorded locally (no data sent).</p>
              )}
            </form>
          </div>
        </div>
      </div>

      <div className="site-footer">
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
      </div>
    </div>
  );
}
